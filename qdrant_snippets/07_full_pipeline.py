"""
Snippet 7: Full End-to-End Pipeline
=====================================
Load a CSV → embed a column → create collection → insert → query → save results.

This is a self-contained mini-version of the project's main.py,
useful as a starting template for any "CSV to vector search" task.
"""

import uuid
import json
import pandas as pd
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct


def csv_to_vector_search(
    csv_path: str,
    column_to_vectorize: str,
    queries: list[str],
    collection_name: str = "auto",
    top_k: int = 5,
):
    """
    Complete pipeline: CSV → embeddings → Qdrant collection → semantic search.

    Args:
        csv_path:            Path to the CSV file
        column_to_vectorize: Which column's text to embed
        queries:             List of natural-language queries
        collection_name:     Qdrant collection name (auto-generated if "auto")
        top_k:               Number of results per query
    """
    # --- 1. Load data ---
    df = pd.read_csv(csv_path)
    print(f"Loaded {len(df)} rows from {csv_path}")

    # --- 2. Generate embeddings ---
    model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
    vectors = model.encode(df[column_to_vectorize].tolist())
    print(f"Generated {vectors.shape[0]} vectors of dimension {vectors.shape[1]}")

    # --- 3. Connect & create collection ---
    client = QdrantClient(host="localhost", port=6333)
    if collection_name == "auto":
        collection_name = f"{column_to_vectorize.lower()}_collection"

    client.recreate_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=vectors.shape[1], distance="Cosine"),
    )
    print(f"Created collection: {collection_name}")

    # --- 4. Insert points ---
    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vectors[i].tolist(),
            payload={col: row[col] for col in df.columns},  # Store full row
        )
        for i, (_, row) in enumerate(df.iterrows())
    ]
    client.upsert(collection_name=collection_name, points=points)
    print(f"Inserted {len(points)} points")

    # --- 5. Query ---
    all_results = []
    for query in queries:
        query_vec = model.encode([query])[0]
        results = client.search(
            collection_name=collection_name,
            query_vector=query_vec,
            limit=top_k,
        )
        print(f"\nQuery: {query[:80]}...")
        for j, r in enumerate(results, 1):
            print(f"  {j}. [{r.score:.4f}] {r.payload.get(column_to_vectorize, '')[:60]}")
        all_results.append({"query": query, "results": [r.payload for r in results]})

    return all_results


if __name__ == "__main__":
    # Example: search controls library with a few queries
    results = csv_to_vector_search(
        csv_path="data/controls_library.csv",
        column_to_vectorize="Control_Description",
        queries=[
            "Protect against ransomware and malware attacks",
            "Ensure secure authentication and access control",
            "Monitor and detect suspicious network activity",
        ],
    )
