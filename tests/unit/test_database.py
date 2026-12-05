from unittest.mock import MagicMock

from src.graph.database import SCHEMA_QUERIES, initialize_schema


def test_initialize_schema():
    driver = MagicMock()
    session = MagicMock()

    driver.session.return_value.__enter__.return_value = session

    initialize_schema(driver)

    assert session.run.call_count == len(SCHEMA_QUERIES)

    executed_queries = [call.args[0] for call in session.run.call_args_list]

    assert any("DocumentChunk" in query for query in executed_queries)
    assert any("Resource" in query for query in executed_queries)
    assert any("ProcessStep" in query for query in executed_queries)
