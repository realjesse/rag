from typing import Any

import numpy as np
from sentence_transformers import SentenceTransformer


def search_passages(
    records: list[dict[str, Any]],
    vectors: np.ndarray,
    model: SentenceTransformer,
    query: str,
    top_k: int,
) -> list[dict[str, Any]]:
    query_vector = model.encode_query(query, normalize_embeddings=True)
    scores = np.clip(vectors @ query_vector, -1.0, 1.0)
    matches = np.argsort(-scores, kind="stable")[:top_k]
    return [{**records[i], "score": float(scores[i])} for i in matches]
