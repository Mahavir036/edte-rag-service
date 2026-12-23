from typing import cast

import numpy as np
from fastembed import TextEmbedding
from numpy.typing import NDArray

MODEL_NAME = "BAAI/bge-small-en-v1.5"


class EmbeddingService:
    """Generate semantic embeddings for text."""

    def __init__(self) -> None:
        self.model = TextEmbedding(model_name=MODEL_NAME)

    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""
        embeddings = self.model.embed([text])
        embedding = next(iter(embeddings))
        values = cast(NDArray[np.float32], embedding)
        return cast(list[float], values.tolist())

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []

        return [
            cast(list[float], cast(NDArray[np.float32],
                                   embedding).tolist(),
                 )
            for embedding in self.model.embed(texts)
        ]
