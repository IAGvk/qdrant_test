"""
Snippet 4: Generate Text Embeddings
=====================================
Use SentenceTransformers to convert text into dense vectors that Qdrant can index.

The model `paraphrase-MiniLM-L6-v2`:
  - Output dimension: 384
  - Good balance of speed and quality for semantic similarity
  - Works well for short-to-medium text passages
"""

from sentence_transformers import SentenceTransformer


def embed_texts(texts: list[str], model_name: str = "paraphrase-MiniLM-L6-v2"):
    """Encode a list of strings into dense vectors."""
    model = SentenceTransformer(model_name)
    vectors = model.encode(texts)
    print(f"Embedded {len(texts)} texts → shape {vectors.shape}")
    return model, vectors


if __name__ == "__main__":
    sample_texts = [
        "Endpoint firewall controls incoming and outgoing traffic",
        "Multi-factor authentication adds a second verification step",
        "Network segmentation limits lateral movement of attackers",
    ]
    model, vectors = embed_texts(sample_texts)
    print(f"First vector (truncated): {vectors[0][:5]}...")
