from neo4j import Driver, GraphDatabase

from src.config import settings

SCHEMA_QUERIES: tuple[str, ...] = (
    ("CREATE CONSTRAINT system_urn_unique IF NOT EXISTS "
     "FOR (n:System) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT resource_urn_unique IF NOT EXISTS "
        "FOR (n:Resource) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT actor_urn_unique IF NOT EXISTS "
        "FOR (n:Actor) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT role_urn_unique IF NOT EXISTS "
        "FOR (n:Role) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT process_step_urn_unique IF NOT EXISTS "
        "FOR (n:ProcessStep) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT document_urn_unique IF NOT EXISTS "
        "FOR (n:Document) REQUIRE n.urn IS UNIQUE"),

    ("CREATE CONSTRAINT document_chunk_urn_unique IF NOT EXISTS "
     "FOR (n:DocumentChunk) REQUIRE n.urn IS UNIQUE"),

    ("CREATE INDEX resource_type_index IF NOT EXISTS "
     "FOR (r:Resource) ON (r.type)"),

    ("CREATE INDEX process_step_timestamp_index IF NOT EXISTS "
        "FOR (p:ProcessStep) ON (p.timestamp)"),

    (
        "CREATE VECTOR INDEX document_chunk_embedding_index IF NOT EXISTS "
        "FOR (c:DocumentChunk) ON (c.embedding) "
        "OPTIONS{indexConfig: {"
        "`vector.dimensions`: 384, "
        "`vector.similarity_function`:'cosine'"
        "}}"
    ),    

)


def get_driver() -> Driver:
    """Create a Neo4j database driver."""
    return GraphDatabase.driver(
        settings.neo4j_uri, auth=(
            settings.neo4j_username,
            settings.neo4j_password,
        ),
    )


def initialize_schema(driver: Driver) -> None:
    """Create the required graph constraints and indexes"""
    with driver.session() as session:
        for query in SCHEMA_QUERIES:
            session.run(query)
