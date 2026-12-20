from unittest.mock import Mock

from src.services.rag_pipeline import RAGPipeline


def test_rag_pipeline_integration_with_mock_embeddings(
):
    """Test embedding, graph retrieval and answer generation together."""

    storage = Mock()
    embedding_service = Mock()
    llm_service = Mock()

    embedding_service.embed_text.return_value = [0.1, 0.2, 0.3]

    storage.search_similar_chunks.return_value = [{
        "chunk_urn": "urn:chunk:policy:0",
        "text": "interns must never modify invoice tables.",
        "score": 0.95,
    }]

    storage.expand_graph_context.return_value = [{
        "entity_urn":
        "urn:resource:billing_db:table:invoices",
        "related_actors": [],
        "related_process_steps": [],
        "connection_type": [],
    }]

    llm_service.generate_answer.return_value = (
        "The policy prohibits interns from modifying invoice tables."
        "Evidence: urn:resource:billing_db:table:invoices."
    )

    pipeline = RAGPipeline(
        storage=storage,
        embedding_service=embedding_service,
        llm_service=llm_service,
    )

    result = pipeline.query(
        question="Can interns modify invoice tables?",
        top_k=3,
        expand_graph_hops=2,
    )

    assert "prohibits interns" in result["answer"]
    assert len(result["sources"]) == 1

    assert result["sources"][0]["chunk_urn"] == (
        "urn:chunk:policy:0"
    )

    assert result["graph_context"][0]["entity_urn"] == (
        "urn:resource:billing_db:table:invoices"
    )

    embedding_service.embed_text.assert_called_once_with(
        "Can interns modify invoice tables?"
    )

    storage.search_similar_chunks.assert_called_once()
    storage.expand_graph_context.assert_called_once()

    llm_service.generate_answer.assert_called_once()
