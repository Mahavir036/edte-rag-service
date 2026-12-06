from unittest.mock import MagicMock

import pytest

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


def test_create_reference():
    storage, session = setup_storage()

    storage.create_entity_reference(
        chunk_urn="urn:chunk:test:1",
        entity_urn="urn:resource:system:database",
        entity_type="resources",
    )

    session.run.assert_called_once()
    query = session.run.call_args.args[0]

    assert "MERGE (e:Resource" in query
    assert "REFERENCES" in query


def test_create_system_reference():
    storage, session = setup_storage()

    storage.create_entity_reference(
        chunk_urn="urn:chunk:test:1",
        entity_urn="urn:system:neo4j",
        entity_type="systems",
    )

    query = session.run.call_args.args[0]
    assert "MERGE (e:System" in query


def test_create_role_reference():
    storage, session = setup_storage()

    storage.create_entity_reference(
        chunk_urn="urn:chunk:test:1",
        entity_urn="urn:role:admin",
        entity_type="roles",
    )

    query = session.run.call_args.args[0]
    assert "MERGE (e:Role" in query


def test_create_entity_reference_invalid_type():
    storage, session = setup_storage()

    with pytest.raises(ValueError):
        storage.create_entity_reference(
            chunk_urn="urn:chunk:test:1",
            entity_urn="urn:unknown:test",
            entity_type="unknown",
        )

    session.run.assert_not_called()
