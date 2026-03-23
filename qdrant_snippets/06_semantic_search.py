"""
Snippet 6: Semantic Search (Query the Vector DB)
==================================================
Encode a natural-language query and find the most similar points.

Key concepts:
  - Encode the query with the SAME model used for indexing
  - `limit` controls how many results to return
  - Results include `score` (similarity) and `payload` (metadata)
"""

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


def search(client: QdrantClient, collection_name: str, query: str, model, top_k: int = 5):
    """Search a collection for the most similar vectors to a query."""
    query_vector = model.encode([query])[0]

    results = client.search(
        collection_name=collection_name,
        query_vector=query_vector,
        limit=top_k
    )

    print(f"\nQuery: {query}")
    print(f"Top-{top_k} results:")
    for i, r in enumerate(results, 1):
        print(f"  {i}. [score={r.score:.4f}] {r.payload}")

    return results


if __name__ == "__main__":
    client = QdrantClient(host="localhost", port=6333)
    model = SentenceTransformer("paraphrase-MiniLM-L6-v2")

    # Assumes "demo" collection was populated by snippet 05
    search(client, "demo", "How to prevent phishing attacks?", model)
    search(client, "demo", "Protect endpoints from malware", model)
