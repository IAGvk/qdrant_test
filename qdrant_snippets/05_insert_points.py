"""
Snippet 5: Insert Points (Vectors + Metadata Payload)
=======================================================
Build PointStruct objects and upsert them into a collection.

Key concepts:
  - `id`: unique identifier per point (UUID string or integer)
  - `vector`: the dense embedding as a list of floats
  - `payload`: arbitrary JSON metadata stored alongside the vector
  - `upsert`: insert-or-update — safe to call multiple times
"""

import uuid
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams
from sentence_transformers import SentenceTransformer


def insert_points(client: QdrantClient, collection_name: str, texts: list[str], metadata: list[dict]):
    """Embed texts and insert them as points with metadata payloads."""
    model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
    vectors = model.encode(texts)

    points = [
        PointStruct(
            id=str(uuid.uuid4()),       # Unique ID per point
            vector=vectors[i].tolist(),  # Must be a list of floats
            payload=metadata[i]          # Any dict — stored as searchable metadata
        )
        for i in range(len(texts))
    ]

    client.upsert(collection_name=collection_name, points=points)
    print(f"Inserted {len(points)} points into '{collection_name}'")


if __name__ == "__main__":
    client = QdrantClient(host="localhost", port=6333)

    # Ensure collection exists
    client.recreate_collection(
        collection_name="demo",
        vectors_config=VectorParams(size=384, distance="Cosine")
    )

    texts = [
        "Endpoint firewall protection",
        "Multi-factor authentication enforcement",
        "Regular vulnerability scanning",
    ]
    metadata = [
        {"control_id": 12, "name": "Endpoint Firewall"},
        {"control_id": 20, "name": "MFA for Standard Users"},
        {"control_id": 9,  "name": "Vulnerability Scanning"},
    ]

    insert_points(client, "demo", texts, metadata)
