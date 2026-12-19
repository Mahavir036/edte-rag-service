from unittest.mock import Mock

from src.graph.storage import GraphStorage
from src.services.embedding import EmbeddingService
from src.services.retrieval import HybridRetrievalService


def test_hybrid_retrieval():
    storage = Mock(spec=GraphStorage)
    embedding_service = Mock(spec=EmbeddingService)

    embedding_service.embed_text = Mock(return_value=[0.1, 0.2, 0.3])
    storage.search_similar_chunks.return_value = [
        {
            "chunk_urn": "urn:chunk:test:1",
            "text": "The database is managed by an administrator.",
            "score": 0.95,
        }
    ]

    storage.expand_graph_context.return_value = [
        {
            "entity_urn": "urn:resource:system:database",
            "related_actors": ["urn:actor:admin"],
            "connection_type": [["REFERENCES", "HAS_ROLE"]],
        }
    ]

    service = HybridRetrievalService(
        storage=storage,
        embedding_service=embedding_service,
    )

    results = service.retrieve(
        question="Who manages the database?",
        top_k=3,
    )

    embedding_service.embed_text.assert_called_once_with(
        "Who manages the database?"
    )

    storage.search_similar_chunks.assert_called_once_with(
        embedding=[0.1, 0.2, 0.3],
        top_k=3,
    )

    storage.expand_graph_context.assert_called_once_with(
        chunk_urn="urn:chunk:test:1",
        max_hops=1,
    )

    assert len(results) == 1
    assert results[0]["chunk_urn"] == "urn:chunk:test:1"
    assert results[0]["text"] == (
        "The database is managed by an administrator.")
    assert results[0]["graph_context"] == (
        storage.expand_graph_context.return_value)
