import json

import ollama

MODEL_NAME = "qwen2.5:3b"


class LLMService:
    """Generate answers using a local Ollama model."""

    def generate_answer(
        self,
        question: str,
        retrieved_context: list[dict[str, object]],
    ) -> str:
        """Generate answers using document and graph evidence."""

        context_parts = []

        for item in retrieved_context:
            text = item.get("text", "")
            graph_context = item.get("graph_context", [])

            context_parts.append(
                f"Document information:\n{text}\n"
                f"Graph information:\n"
                f"{json.dumps(graph_context, indent=2, default=str)}"
            )

        context = "\n\n".join(context_parts)

        prompt = f"""You are a knowledge graph question-answering assistant.
Answer the question using ONLY the provided document and graph information.

Instructions:
1. Use only facts supported by the supplied document and graph information.
2. Whenever you mention a System, Resource, Role, Actor, or ProcessStep, include its exact entity URN.
3. Explicity cite the relevant entity URNs in your answer.
4. Only claim graph relationships supported by connection_type or related entity data.
5. Never infer a relationship just because two entities appear in the same document.
6. Empty connection_type or related entity arrays mean no relationship was found.
7. Missing graph evidence does NOT prove that a relationship does not exists.
8. Clearly distinguish document mentions from confirmed graph relationships.
9. Never invent entities, relationships or facts.
10. If evidence is insufficient, clearly state what cannot be determined.
11. Do not describe entities as disconnected unless the evidence proves this.

Context:
{context}

Question:
{question}

Answer:
"""

        response = ollama.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )

        content = response.message.content

        if content is None:
            raise RuntimeError("Ollama returned an empty response.")

        return content
