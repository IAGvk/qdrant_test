"""
Snippet 1: Start Qdrant via Docker from Python
================================================
Pulls the latest Qdrant image and runs it with persistent storage.
Qdrant will be available at http://localhost:6333
"""

import subprocess


def start_qdrant(storage_path: str = "./qdrant_storage"):
    """Pull and run Qdrant in Docker with persistent storage."""
    # Pull latest image
    subprocess.run(["docker", "pull", "qdrant/qdrant"], check=True)

    # Run in detached mode with port mapping and volume mount
    subprocess.run([
        "docker", "run", "-d",
        "-p", "6333:6333",                          # REST API port
        "-v", f"{storage_path}:/qdrant/storage:z",   # Persist data
        "--name", "qdrant-local",
        "qdrant/qdrant"
    ], check=True)

    print(f"Qdrant running at http://localhost:6333 (storage: {storage_path})")


if __name__ == "__main__":
    start_qdrant()
