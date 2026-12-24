import pytest
from fastapi.testclient import TestClient

from src import main


@pytest.fixture
def client(monkeypatch):
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def no_lifespan(app):
        yield

    monkeypatch.setattr(
        main.app.router,
        "lifespan_context",
        no_lifespan,
    )

    main.app.state.storage = object()
    main.app.state.embedding_service = object()
    main.app.state.llm_service = object()

    with TestClient(main.app) as test_client:
        yield test_client


def test_home(client):

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_ingest_invalid_file_type(client):
    response = client.post(
        "/api/v1/rag/ingest",

        files={"file": ("sample.txt", b"Hello", "text/plain")},
    )

    assert response.status_code == 400


def test_ingest_empty_file(client):
    response = client.post(
        "/api/v1/rag/ingest",
        files={"file": ("sample.md", b"", "text/markdown")},
    )

    assert response.status_code == 400


def test_ingest_success(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "ingest_document",
        lambda file_path, storage: 2,
    )

    response = client.post(
        "/api/v1/rag/ingest",
        files={"file": ("sample.md", b"# Test document", "text/markdown")},
    )

    assert response.status_code == 200
    assert response.json()["chunks_created"] == 2
    assert response.json()["filename"] == "sample.md"


def test_ingest_failure(client, monkeypatch):
    def raise_error(file_path, storage):
        raise RuntimeError("Ingestion failed")

    monkeypatch.setattr(main, "ingest_document", raise_error)

    response = client.post(
        "/api/v1/rag/ingest",
        files={"file": ("sample.md", b"# Test document", "text/markdown")},
    )

    assert response.status_code == 500


def test_query_success(client, monkeypatch):
    class FakePipeline:
        def __init__(self, **kwargs):
            pass

        def query(self, **kwargs):
            return {
                "answer": "Test answer",
                "sources": [
                    {
                        "text": "This is a test source.",
                        "graph_context": [
                            {"entity_urn": "urn:system:test"}
                        ],
                    },
                    {
                        "text": None,
                        "graph_context": [],
                    },
                ],
                "graph_context": [],
            }

    monkeypatch.setattr(main, "RAGPipeline", FakePipeline)

    response = client.post(
        "/api/v1/rag/query",
        json={"question": "Test question"},
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Test answer"
    assert response.json()["sources"][0]["text_snippet"] == (
        "This is a test source."
    )
    assert response.json()["sources"][1]["text_snippet"] == ""
    assert response.json()["graph_context"] == [
        {"entity_urn": "urn:system:test"}
    ]


def test_query_failure(client, monkeypatch):
    class FakePipeline:
        def __init__(self, **kwargs):
            pass

        def query(self, **kwargs):
            raise RuntimeError("Query failed")

    monkeypatch.setattr(main, "RAGPipeline", FakePipeline)

    response = client.post(
        "/api/v1/rag/query",
        json={"question": "Test question"},
    )

    assert response.status_code == 500
