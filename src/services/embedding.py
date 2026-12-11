from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"


class EmbeddingService:
    """Generate semantic embeddings for text."""

    def __init__(self) -> None:
        self.model = TextEmbedding(model_name=MODEL_NAME)

    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""
        embeddings = self.model.embed([text])
        return next(embeddings).tolist()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []

        return [
            embedding.tolist()
            for embedding in self.model.embed(texts)
        ]
