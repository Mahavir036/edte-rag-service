from pathlib import Path

from src.graph.storage import GraphStorage
from src.services.chunking import chunk_text
from src.services.document_parser import parse_document
from src.services.embedding import EmbeddingService
from src.services.entity_extraction import extract_entities


def ingest_document(
    file_path: Path,
    storage: GraphStorage,
) -> int:
    """Parse , chunk, embed and store a document."""

    text = parse_document(file_path)
    chunks = chunk_text(text)

    embedding_service = EmbeddingService()
    embeddings = embedding_service.embed_texts(chunks)

    document_urn = f"urn:document:{file_path.stem}"

    storage.create_document(
        urn=document_urn,
        title=file_path.stem,
        uri=str(file_path),
    )

    for index, chunk in enumerate(chunks):
        chunk_urn = f"urn:chunk:{file_path.stem}:{index}"

        storage.create_chunk(
            urn=chunk_urn,
            text=chunk,
            chunk_index=index,
            document_urn=document_urn,
            embedding=embeddings[index],
        )

        entities = extract_entities(chunk)

        for entity_type, entity_urns in entities.items():
            for entity_urn in entity_urns:

                storage.create_entity_reference(
                    chunk_urn=chunk_urn,
                    entity_urn=entity_urn,
                    entity_type=entity_type,
                )

    return len(chunks)
