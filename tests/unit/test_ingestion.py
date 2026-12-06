from pathlib import Path
from unittest.mock import MagicMock, patch

from src.services.ingestion import ingest_document


@patch("src.services.ingestion.parse_document")
@patch("src.services.ingestion.chunk_text")
@patch("src.services.ingestion.extract_entities")
def test_ingest_document(mock_extract, mock_chunk, mock_parse,):
    mock_parse.return_value = "Test document text"
    mock_chunk.return_value = ["First chunk", "Second chunk"]
    mock_extract.return_value = {"systems": ["urn:system:neo4j"],
                                 "resources": ["urn:resource:system:database"],
                                 "roles": ["urn:role:admin"],
                                 }

    storage = MagicMock()
    result = ingest_document(
        file_path=Path("test.md"),
        storage=storage,
    )

    assert result == 2

    mock_parse.assert_called_once_with(Path("test.md"))
    mock_chunk.assert_called_once_with("Test document text")

    assert storage.create_document.call_count == 1
    assert storage.create_chunk.call_count == 2
    assert storage.create_entity_reference.call_count == 6
