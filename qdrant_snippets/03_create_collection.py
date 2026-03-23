"""
Snippet 3: Create a Collection
================================
Create a new Qdrant collection with a specific vector size and distance metric.

Key concepts:
  - `size`: must match the dimensionality of your embedding model
  - `distance`: similarity metric — "Cosine", "Euclid", or "Dot"
  - `recreate_collection`: drops and recreates if it already exists (safe for dev)
"""

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams


def create_collection(client: QdrantClient, name: str, vector_size: int = 384):
    """Create or recreate a Qdrant collection."""
    client.recreate_collection(
        collection_name=name,
        vectors_config=VectorParams(
            size=vector_size,    # paraphrase-MiniLM-L6-v2 produces 384-dim vectors
            distance="Cosine"    # Cosine similarity — good default for text embeddings
        )
    )
    print(f"Collection '{name}' created (size={vector_size}, distance=Cosine)")


if __name__ == "__main__":
    client = QdrantClient(host="localhost", port=6333)
    create_collection(client, "demo_collection")
