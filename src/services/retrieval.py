from src.graph.storage import GraphStorage
from src.services.embedding import EmbeddingService


class HybridRetrievalService:
    """Retrieve relevant chunks using vector search and graph expand."""

    def __init__(
        self,
        storage: GraphStorage,
        embedding_service: EmbeddingService,
    ) -> None:
        self.storage = storage
        self.embedding_service = embedding_service

    def retrieve(
        self,
        question: str,
        top_k: int = 3,
        expand_graph_hops: int = 1,
    ) -> list[dict[str, object]]:
        """Retrieve relevant chunks and their graph context."""

        if expand_graph_hops not in (1, 2):
            raise ValueError("expand_graph_hops must be 1 or 2")

        question_embedding = self.embedding_service.embed_text(question)

        chunks = self.storage.search_similar_chunks(
            embedding=question_embedding,
            top_k=top_k,
        )

        results = []

        for chunk in chunks:
            chunk_urn = chunk["chunk_urn"]

            if not isinstance(chunk_urn, str):
                continue

            graph_context = self.storage.expand_graph_context(
                chunk_urn=chunk_urn,
                max_hops=expand_graph_hops,
            )

            results.append({
                "chunk_urn": chunk_urn,
                "text": chunk["text"],
                "score": chunk["score"],
                "graph_context": graph_context,
            })

        return results
