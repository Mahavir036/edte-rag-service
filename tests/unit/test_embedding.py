from unittest.mock import MagicMock, patch

from src.services.embedding import EmbeddingService


@patch("src.services.embedding.TextEmbedding")
def test_embed_text(mock_model_class):
    mock_model = MagicMock()
    mock_model_class.return_value = mock_model

    mock_embedding = MagicMock()
    mock_embedding.tolist.return_value = [0.1, 0.2, 0.3]
    mock_model.embed.return_value = iter([mock_embedding])

    service = EmbeddingService()
    result = service.embed_text("Hello World")

    assert result == [0.1, 0.2, 0.3]
    mock_model.embed.assert_called_once_with(["Hello World"])


@patch("src.services.embedding.TextEmbedding")
def test_embed_texts(mock_model_class):
    mock_model = MagicMock()
    mock_model_class.return_value = mock_model

    first = MagicMock()
    first.tolist.return_value = [0.1, 0.2]

    second = MagicMock()
    second.tolist.return_value = [0.3, 0.4]

    mock_model.embed.return_value = iter([first, second])
    service = EmbeddingService()
    result = service.embed_texts(["First text", "Second text"])

    assert result == [[0.1, 0.2], [0.3, 0.4]]


@patch("src.services.embedding.TextEmbedding")
def test_embed_texts_empty_list(mock_model_class):
    mock_model = MagicMock()
    mock_model_class.return_value = mock_model

    service = EmbeddingService()
    result = service.embed_texts([])

    assert result == []
    mock_model.embed.assert_not_called()
