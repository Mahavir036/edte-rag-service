from typing import cast

from src.graph.storage import GraphStorage
from src.services.embedding import EmbeddingService
from src.services.llm import LLMService
from src.services.retrieval import HybridRetrievalService


class RAGPipeline:
    """Connect retrieval and LLM services to generate answers."""

    def __init__(
            self,
            storage: GraphStorage,
            embedding_service: EmbeddingService,
            llm_service: LLMService,
    ) -> None:
        self.retrieval_service = HybridRetrievalService(
            storage=storage,
            embedding_service=embedding_service,
        )
        self.llm_service = llm_service

    def query(
        self,
        question: str,
        top_k: int = 3,
        expand_graph_hops: int = 1,
    ) -> dict[str, object]:
        """Retrieve relevant context and generate an answer."""

        retrieved_context = self.retrieval_service.retrieve(
            question=question,
            top_k=top_k,
            expand_graph_hops=expand_graph_hops,
        )

        answer = self.llm_service.generate_answer(
            question=question,
            retrieved_context=retrieved_context,
        )
        graph_context: list[dict[str, object]] = []
        seen_entities: set[str] = set()

        for item in retrieved_context:
            entities = cast(
                list[dict[str, object]],
                item.get("graph_context", []),
            )

            for entity in entities:
                entity_urn = entity.get("entity_urn")

                if isinstance(entity_urn, str) and entity_urn not in seen_entities:
                    graph_context.append(entity)
                    seen_entities.add(entity_urn)
        return {
            "answer": answer,
            "sources": retrieved_context,
            "graph_context": graph_context,
        }
