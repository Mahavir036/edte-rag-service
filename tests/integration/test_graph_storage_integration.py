import pytest
from testcontainers.neo4j import Neo4jContainer

from src.graph.storage import GraphStorage


@pytest.fixture(scope="module")
def neo4j_storage():
    with Neo4jContainer("neo4j:5.26.35-community", username="neo4j", password="testPassword",)as neo4j:
        driver = neo4j.get_driver()

        try:
            yield GraphStorage(driver)
        finally:
            driver.close()


def test_document_chunk_and_entity_storage(neo4j_storage):
    storage = neo4j_storage

    storage.create_document(
        urn="urn:document:integration",
        title="integration Test",
        uri="integration.md",
    )

    storage.create_chunk(
        urn="urn:chunk:integration:0",
        text="The billing system stores invoice records.",
        chunk_index=0,
        document_urn="urn:document:integration",
    )

    storage.create_entity_reference(
        chunk_urn="urn:chunk:integration:0",
        entity_urn="urn:system:billing",
        entity_type="systems",
    )

    with storage.driver.session() as session:
        result = session.run(
            """
            MATCH (d:Document)-[contains:CONTAINS]->(c:DocumentChunk)
            -[references:REFERENCES]->(s:System)
            WHERE d.urn = $document_urn
            RETURN d.urn AS document,
            c.urn AS chunk,
            s.urn AS system,
            type(contains) AS contains_relationship,
            type(references) as reference_relationship 
""",
            document_urn="urn:document:integration",
        ).single()

    assert result is not None
    assert result["document"] == "urn:document:integration"
    assert result["chunk"] == "urn:chunk:integration:0"
    assert result["system"] == "urn:system:billing"
    assert result["contains_relationship"] == "CONTAINS"
    assert result["reference_relationship"] == "REFERENCES"
