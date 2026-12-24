import argparse
import json
from pathlib import Path

from src.graph.database import get_driver, initialize_schema
from src.graph.storage import GraphStorage
from src.services.embedding import EmbeddingService
from src.services.ingestion import ingest_document
from src.services.llm import LLMService
from src.services.rag_pipeline import RAGPipeline


def index_docs(directory: Path) -> None:
    """index all ssupported documents in a directory."""

    if not directory.is_dir():
        raise NotADirectoryError(
            f"Directory does not exist: {directory}"

        )

    supported_files = sorted(
        file
        for file in directory.iterdir()
        if file.is_file() and file.suffix.lower() in {".md", ".pdf"}
    )
    if not supported_files:
        print("No Markdown or PDF documents found.")
        return

    driver = get_driver()

    try:
        initialize_schema(driver)
        storage = GraphStorage(driver)

        for file_path in supported_files:
            chunk_count = ingest_document(file_path, storage)

            print(
                f"indexed {file_path.name}: "
                f"{chunk_count} chunks created."
            )

    finally:
        driver.close()


def ask_question(question: str) -> None:
    """Execute a hybrid GraphRAG query."""

    driver = get_driver()

    try:
        initialize_schema(driver)
        storage = GraphStorage(driver)

        pipeline = RAGPipeline(
            storage=storage,
            embedding_service=EmbeddingService(),
            llm_service=LLMService(),
        )

        result = pipeline.query(
            question=question,
            top_k=3,
            expand_graph_hops=1,
        )

        print("\nANSWER")
        print(result["answer"])

        print("\nSOURCES")
        print(json.dumps(result["sources"], indent=2, default=str))

        print("\nGRAPH CONTEXT")
        print(
            json.dumps(
                result["graph_context"],
                indent=2,
                default=str,
            )
        )
    finally:
        driver.close()


def main() -> None:
    """Run the command-line interface."""

    parser = argparse.ArgumentParser(
        description="Semantic GraphRAG Engine CLI"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
    )

    index_parser = subparsers.add_parser(
        "index-docs",
        help="index Markdown and PDF documents.",
    )

    index_parser.add_argument(
        "--dir",
        type=Path,
        required=True,
        help="Directory containing documents.",
    )

    ask_parser = subparsers.add_parser(
        "ask",
        help="Ask a question using hybrid GraphRAG retrieval.",
    )

    ask_parser.add_argument(
        "--query",
        type=str,
        required=True,
        help="Question to ask.",
    )

    args = parser.parse_args()

    if args.command == "index-docs":
        index_docs(args.dir)

    elif args.command == "ask":
        ask_question(args.query)


if __name__ == "__main__":
    main()
