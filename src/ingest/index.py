import json
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from src.config import settings
from src.ingest.embedding import embed_passages, get_model

BATCH = 64
# we take our chunks and store in Qdrant store in batches of 64

def main() -> None:
    path = Path(settings.processed_dir) / "chunks.jsonl"
    chunks = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"Indexing {len(chunks)} chunks...")

    client = QdrantClient(url=settings.qdrant_url)
    name = settings.collection_name
    if client.collection_exists(name):
        client.delete_collection(name)  # rebuild from scratch each time
    client.create_collection(
        collection_name=name,
        vectors_config=VectorParams(
            size=get_model().get_embedding_dimension(),
            distance=Distance.COSINE,
        ),
    )

    for start in range(0, len(chunks), BATCH):
        batch = chunks[start:start + BATCH]
        vectors = embed_passages([c["text"] for c in batch])
        client.upsert(
            collection_name=name,
            points=[
                PointStruct(id=start + i, vector=v, payload=c)
                for i, (c, v) in enumerate(zip(batch, vectors))
            ],
        )
        print(f"  {min(start + BATCH, len(chunks))}/{len(chunks)}")

    print("Points in collection:", client.count(name).count)


if __name__ == "__main__":
    main()