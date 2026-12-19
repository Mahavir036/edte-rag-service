from unittest.mock import Mock

from src.services.rag_pipeline import RAGPipeline


def test_rag_pipeline_query():
    """Test retrieval and answer generation together."""

    storage = Mock()
    embedding_service = Mock()
    llm_service = Mock()

    pipeline = RAGPipeline(
        storage=storage,
        embedding_service=embedding_service,
        llm_service=llm_service,
    )

    retrieved_context = [{
        "chunk_urn": "urn:chunk:1",
        "text": "A knowledge graph connects related information.",
        "score": 0.95,
        "graph_context": [],
    }]

    pipeline.retrieval_service.retrieve = Mock(
        return_value=retrieved_context
    )

    llm_service.generate_answer.return_value = (
        "A knowledge graph connects related information."
    )

    result = pipeline.query(
        question="What is a knowledge graph?",
        top_k=3,
        expand_graph_hops=1,
    )

    assert result["answer"] == (
        "A knowledge graph connects related information."
    )
    assert result["sources"] == retrieved_context

    pipeline.retrieval_service.retrieve.assert_called_once_with(
        question="What is a knowledge graph?",
        top_k=3,
        expand_graph_hops=1,
    )

    llm_service.generate_answer.assert_called_once_with(
        question="What is a knowledge graph?",
        retrieved_context=retrieved_context,
    )
