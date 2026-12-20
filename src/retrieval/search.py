import sys

from qdrant_client import QdrantClient

from src.config import settings
from src.ingest.embedding import embed_query


def search(question: str, k: int | None = None) -> list[dict]:
    client = QdrantClient(url=settings.qdrant_url)
    result = client.query_points(
        collection_name=settings.collection_name,
        query=embed_query(question),
        limit=k or settings.top_k,
        with_payload=True,
    )
    return [{"score": p.score, **p.payload} for p in result.points]


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "How do I declare a query parameter?"
    for i, h in enumerate(search(q), 1):
        print(f"[{i}] {h['score']:.3f} ({h['source_type']}) {h['title']}\n    {h['url']}")