from unittest.mock import Mock, patch

from src.services.llm import LLMService


def test_generate_answer():
    """Test answer generation using a mocked ollama response."""

    service = LLMService()

    mock_response = Mock()
    mock_response.message.content = "A knowledge graph connects related information."

    retrieved_context = [{
        "chunk_urn": "urn:chunk:1",
        "text": "A knowledge graph stores information as nodes and relationships.",
        "score": 0.95,
        "graph_context": [],
    }]

    with patch(
        "src.services.llm.ollama.chat",
        return_value=mock_response,
    ) as mock_chat:

        answer = service.generate_answer(
            question="What is a knowledge graph?",
            retrieved_context=retrieved_context,
        )

        assert answer == "A knowledge graph connects related information."
        mock_chat.assert_called_once()
