"""
Snippet 8: Batch Queries from a JSON File
===========================================
Load queries from a JSON file and run them all against a Qdrant collection.
Saves results as a CSV — mirrors how main.py processes query files.

Expected JSON format:
{
    "queries": [
        "How to prevent phishing?",
        "Protect against DDoS attacks"
    ]
}
"""

import json
import pandas as pd
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


def batch_query_from_json(
    client: QdrantClient,
    collection_name: str,
    query_file: str,
    output_csv: str,
    top_k: int = 5,
):
    """Run all queries from a JSON file and save results to CSV."""
    model = SentenceTransformer("paraphrase-MiniLM-L6-v2")

    # Load queries
    with open(query_file) as f:
        queries = json.load(f)["queries"]
    print(f"Loaded {len(queries)} queries from {query_file}")

    # Run each query
    results_list = []
    for query in queries:
        query_vector = model.encode([query])[0]
        results = client.search(
            collection_name=collection_name,
            query_vector=query_vector,
            limit=top_k,
        )
        row = [query] + [r.payload for r in results]
        results_list.append(row)

    # Save to CSV
    columns = ["query"] + [f"result_{i+1}" for i in range(top_k)]
    df = pd.DataFrame(results_list, columns=columns)
    df.to_csv(output_csv, index=False)
    print(f"Saved {len(queries)} query results to {output_csv}")


if __name__ == "__main__":
    client = QdrantClient(host="localhost", port=6333)
    batch_query_from_json(
        client=client,
        collection_name="control_description_collection",
        query_file="data/attack_queries.json",
        output_csv="results/demo_batch_results.csv",
    )
