import json

import ollama

MODEL_NAME = "qwen2.5:3b"


class LLMService:
    """Generate answers using a local ollama model."""

    def generate_answer(
        self,
        question: str,
        retrieved_context: list[dict[str, object]],
    ) -> str:
        """Generate answers using  document
          and graph evidence."""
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
        instructions:
        1. Use only facts supported by the supplied context.
        2. Cite relevant entity URNs explicitly.
        3. Only claim graph relationships supported by connection_type or related
        entity data.
        4. Never infer a relationship just because two entities appear in the same document.
        5. empty connection_type or related entity arrays mean that no relationship was 
        found in the retrieved graph evidence.
        6. Missing graph evidence does NOT prove that a relationship does not exist.
        7. Clearly distinguish document mentions from confirmed graph relationships.
        8. Never invent entities, relationships or facts.
        9. If evidence is insufficient, clearly state what cannot be determined.
        10. Do not describe entities as disconnected or unrelated unless the supplied
        evidence explicitly proves this.

          Context:{context}

          Question:{question}

          Answer:
        """

        response = ollama.chat(
            model=MODEL_NAME,
            messages=[{
                "role": "user",
                "content": prompt,
            }
            ],
        )

        return response.message.content
