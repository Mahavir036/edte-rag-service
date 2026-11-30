from unittest.mock import MagicMock

from src.graph.storage import GraphStorage


def setup_storage():
    driver = MagicMock()
    session = MagicMock()

    driver.session.return_value.__enter__.return_value = session

    storage = GraphStorage(driver)
    return storage, session


def test_create_document():
    storage, session = setup_storage()

    storage.create_document(
        urn="urn:document:test",
        title="Test Document",
        uri="test.md",
    )

    session.run.assert_called_once()

    query = session.run.call_args.args[0]
    assert "MERGE (d:Document" in query


def test_create_chunk():
    storage, session = setup_storage()

    storage.create_chunk(
        urn="urn:chunk:test:1",
        text="This is a test chunk.",
        chunk_index=0,
        document_urn="urn:document:test",
    )

    session.run.assert_called_once()

    query = session.run.call_args.args[0]
    assert "MERGE (c:DocumentChunk" in query
    assert "CONTAINS" in query