from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Annotated, cast

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from src.graph.database import get_driver, initialize_schema
from src.graph.storage import GraphStorage
from src.services.embedding import EmbeddingService
from src.services.ingestion import ingest_document
from src.services.llm import LLMService
from src.services.rag_pipeline import RAGPipeline


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    driver = get_driver()

    app.state.driver = driver
    initialize_schema(driver)
    app.state.storage = GraphStorage(driver)
    app.state.embedding_service = EmbeddingService()
    app.state.llm_service = LLMService()

    yield

    driver.close()


app = FastAPI(
    title="Semantic GraphRAG Engine",
    description="Knowledge Graph and Retrieval Augmented Generation API",
    version="0.1.0",
    lifespan=lifespan,
)


class QueryRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=3, ge=1, le=20)
    expand_graph_hops: int = Field(default=1, ge=1, le=2)


@app.get("/")
def home() -> FileResponse:
    html_path = Path(__file__).resolve().parent.parent / "ui" / "index.html"
    return FileResponse(html_path)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/api/v1/rag/ingest")
async def ingest(
    file: Annotated[UploadFile, File()],
) -> dict[str, object]:
    filename = file.filename or ""

    if Path(filename).suffix.lower() not in {".pdf", ".md"}:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and Markdown files are supported.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    try:
        with NamedTemporaryFile(
            suffix=Path(filename).suffix.lower(),
            delete=False,
        ) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)

        try:
            chunks_created = ingest_document(
                file_path=temp_path,
                storage=app.state.storage,
            )
        finally:
            temp_path.unlink(missing_ok=True)

        return {
            "message": "Document ingested successfully.",
            "filename": filename,
            "chunks_created": chunks_created,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        ) from exc


@app.post("/api/v1/rag/query")
def query(request: QueryRequest) -> dict[str, object]:
    try:
        pipeline = RAGPipeline(
            storage=app.state.storage,
            embedding_service=app.state.embedding_service,
            llm_service=app.state.llm_service,
        )

        result = pipeline.query(
            question=request.question,
            top_k=request.top_k,
            expand_graph_hops=request.expand_graph_hops,
        )

        sources = cast(
            list[dict[str, object]],
            result["sources"],
        )

        formatted_sources = []

        for source in sources:
            text = source.get("text", "")
            text_snippet = text[:300] if isinstance(text, str) else ""

            formatted_sources.append(
                {
                    **source,
                    "text_snippet": text_snippet,
                }
            )

        graph_context: list[dict[str, object]] = []

        for source in sources:
            items = cast(
                list[dict[str, object]],
                source.get("graph_context", []),
            )
            graph_context.extend(items)

        return {
            "answer": result["answer"],
            "sources": formatted_sources,
            "graph_context": graph_context,
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Question processing failed.",
        ) from exc
