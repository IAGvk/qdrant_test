"""
Snippet 2: Connect to Qdrant and Verify
=========================================
Initialize the Qdrant client and list existing collections.
"""

from qdrant_client import QdrantClient


def connect_and_verify():
    # Connect to a running Qdrant instance
    client = QdrantClient(host="localhost", port=6333)

    # List all collections to verify the connection works
    collections = client.get_collections()
    print("Connected! Existing collections:")
    for c in collections.collections:
        print(f"  - {c.name}")

    return client


if __name__ == "__main__":
    connect_and_verify()
