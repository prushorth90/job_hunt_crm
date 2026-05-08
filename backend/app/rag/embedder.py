from __future__ import annotations

from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from app.settings import settings


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model_name)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    vectors = _model().encode(texts, normalize_embeddings=True)
    if isinstance(vectors, list):
        vectors = np.array(vectors)

    return [v.astype(float).tolist() for v in vectors]


def embed_query(query: str) -> list[float]:
    vectors = embed_texts([query])
    return vectors[0]
