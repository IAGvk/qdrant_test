import subprocess

def run_docker_container(storage_folder):
    try:
        # Pull the Qdrant Docker image
        subprocess.run(["docker", "pull", "qdrant/qdrant"], check=True)
        # Run the Qdrant Docker container with the specified storage folder
        subprocess.run([
            "docker", "run", "-p", "6333:6333",
            "-v", f"{storage_folder}:/qdrant/storage:z",
            "qdrant/qdrant"
        ], check=True)
        print("Qdrant Docker container is running.")
    except subprocess.CalledProcessError as e:
        print(f"An error occurred while running the Docker container: {e}")
