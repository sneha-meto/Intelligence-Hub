from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.config import settings


@lru_cache
def get_model() -> SentenceTransformer:
    return SentenceTransformer(settings.embedding_model)


def embed_passages(texts: list[str]) -> list[list[float]]:
    return get_model().encode(
        texts, normalize_embeddings=True, batch_size=32, show_progress_bar=len(texts) > 64
    ).tolist()


def embed_query(question: str) -> list[float]:
    return get_model().encode(
        settings.query_prefix + question, normalize_embeddings=True
    ).tolist()