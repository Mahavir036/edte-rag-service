from neo4j import GraphDatabase
from neo4j import Driver

from src.config import settings


def get_driver() -> Driver:
    """Create a Neo4j database driver."""
    return GraphDatabase.driver(
        settings.neo4j_uri, auth=(
            settings.neo4j_username,
            settings.neo4j_password,
        ),
    )
