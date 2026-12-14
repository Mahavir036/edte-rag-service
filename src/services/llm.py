import ollama

MODEL_NAME = "qwen2.5:3b"


class LLMService:
    """Generate answers using a local ollama model."""

    def generate_answer(
        self,
        question: str,
        retrieved_context: list[dict[str, object]],
    ) -> str:
        """Generate an answer using retrieved document
          and graph context."""
        context_parts = []

        for item in retrieved_context:
            text = item.get("text", "")
            graph_context = item.get("graph_context", [])

            context_parts.append(
                f"Document information:\n{text}\n"
                f"Graph information:\n{graph_context}\n"
            )

        context = "\n\n".join(context_parts)

        prompt = f"""Answer the question using the context provided below.
          if the context does not contain enough information, clearly say that the information
          is not available.

          Context:{context}
          Question:{question}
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
