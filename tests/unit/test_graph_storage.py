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


def test_search_similar_chunks():
    storage, session = setup_storage()

    expected_results = [
        {
            "chunk_urn": "urn:chunk:test:1",
            "text": "This is a test document.",
            "score": 0.95,
        },
        {
            "chunk_urn": "urn:chunk:test:2",
            "text": " Another test document.",
            "score": 0.85,

        },
    ]

    session.run.return_value.data.return_value = expected_results

    results = storage.search_similar_chunks(
        embedding=[0.1, 0.2, 0.3],
        top_k=2,
    )

    assert results == expected_results
    session.run.assert_called_once()

    query = session.run.call_args.args[0]
    assert "db.index.vector.queryNodes" in query

    assert session.run.call_args.kwargs["top_k"] == 2
    assert session.run.call_args.kwargs["embedding"] == [0.1, 0.2, 0.3]


def expand_graph_context(
    self,
    chunk_urn: str,
) -> list[dict[str, object]]:
    """Retrieve related actors within two graph hops."""

    query = """MATCH (c:DocumentChunk {urn:$chunk_urn})
    -[:REFERENCES]->(entity)
    OPTIONAL MATCH path = (entity)-[*1...2]-(actor:Actor)
    WITH entity , collect (DISTINCT actor.urn) AS related_actors,
    collect(DISTINCT [r IN relationships (path) | type (r)])
    AS connection_types RETURN 
    entity.urm AS entity_urn ,
    related_actors ,
    connection_type AS connection_type
    """

    with self.driver.session() as session:
        result = session.run(
            query,
            chunk_urn=chunk_urn,
        )
        return result.data()


def test_expand_graph_context():
    storage, session = setup_storage()

    expected_results = [{
        "entity_urn": "urn:resource:system:database",
        "related_actors": ["urn:actor:admin"],
        "connection_type": [["REFERENCES", "HAS_ROLE"]],
    }]

    session.run.return_value.data.return_value = expected_results

    results = storage.expand_graph_context(
        chunk_urn="urn:chunk:test:1",
    )

    assert results == expected_results
    session.run.assert_called_once()

    query = session.run.call_args.args[0]
    assert "OPTIONAL MATCH" in query
    assert "Actor" in query

    assert (
        session.run.call_args.kwargs["chunk_urn"] == "urn:chunk:test:1"
    )
