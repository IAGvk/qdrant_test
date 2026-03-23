import argparse
import pandas as pd
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct
import uuid
import logging
import os
import json


from qd_utils import run_docker_container

from datetime import datetime


# Ensure the log directory exists
os.makedirs('log', exist_ok=True)
# Ensure the results directory exists
os.makedirs('results', exist_ok=True)

# Argument parser for command-line options
parser = argparse.ArgumentParser(description='Process some files.')
parser.add_argument('--csv_file', type=str, help='Path to the CSV file')
parser.add_argument('--excel_file', type=str, help='Path to the Excel file')
parser.add_argument('--column_to_vectorize', type=str, required=True, help='Column name to vectorize')
parser.add_argument('--query', type=str, help='Query text')
parser.add_argument('--query_file', type=str, help='Path to the query JSON file')
parser.add_argument('--storage_folder', type=str, default="$(pwd)/qdrant_storage", help='Path to the storage folder')
args = parser.parse_args()

#setup name variables and timestamp
collection_name = f"{args.column_to_vectorize.lower()}_collection"
query_filename = os.path.splitext(os.path.basename(args.query_file))[0] if args.query_file else "single_query"
timestamp = datetime.now().strftime("%Y%m%d_%H%M")

# Set up logging with dynamic log file name including timestamp
log_filename = f"log_{collection_name}_{query_filename}_{timestamp}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"log/{log_filename}"),
        logging.StreamHandler()
    ]
)


# Run the Docker container for Qdrant with the specified storage folder
# logging.info("Starting Qdrant Docker container...")
# run_docker_container(args.storage_folder)

# Ensure either query or query_file is provided
if not args.query and not args.query_file:
    logging.error("Either --query or --query_file must be provided.")
    raise ValueError("Either --query or --query_file must be provided.")

# Load the model for embeddings
logging.info("Loading SentenceTransformer model...")
model = SentenceTransformer('paraphrase-MiniLM-L6-v2')

# Initialize Qdrant Client
logging.info("Initializing Qdrant client...")
client = QdrantClient(host='localhost', port=6333)

# Load data
if args.csv_file:
    logging.info(f"Loading CSV file from {args.csv_file}...")
    df = pd.read_csv(args.csv_file)
elif args.excel_file:
    logging.info(f"Loading Excel file from {args.excel_file}...")
    df = pd.read_excel(args.excel_file, sheet_name="Sheet_name", engine="openpyxl")
else:
    logging.error("Either --csv_file or --excel_file must be provided.")
    raise ValueError("Either --csv_file or --excel_file must be provided.")

logging.info("Data loaded successfully.")
logging.info(df.head())

# Create the Collection with a name based on the column to vectorize
logging.info(f"Creating collection: {collection_name}...")
client.recreate_collection(
    collection_name=collection_name,
    vectors_config=VectorParams(
        size=384,  # Size of the vector
        distance="Cosine"  # Or "Euclidean", based on your preference
    )
)
logging.info(f"Collection created: {collection_name}")

# Generate vectors of the specified column
logging.info(f"Generating vectors for column: {args.column_to_vectorize}...")
name_vectors = model.encode(df[args.column_to_vectorize].tolist())
logging.info(f"Vectors generated for : {args.column_to_vectorize}")

# Prepare the points to insert with vectors and metadata
logging.info("Preparing points for insertion...")
points = []
for idx, row in df.iterrows():
    payload = {col: row[col] for col in df.columns}
    point = PointStruct(
        id=str(uuid.uuid4()),  # Unique ID for each point
        vector=name_vectors[idx].tolist(),  # Vector for the specified column
        payload=payload  # Metadata storing
    )
    points.append(point)
logging.info(f"PointStruct data structure created.")

# Insert the points into Qdrant
logging.info("Inserting points into Qdrant...")
client.upsert(collection_name=collection_name, points=points)
logging.info("Qdrant vector db ready to query.")

# Querying the vectordb
queries = []
if args.query:
    queries.append(args.query)
elif args.query_file:
    logging.info(f"Loading queries from JSON file: {args.query_file}...")
    with open(args.query_file, 'r') as f:
        query_data = json.load(f)
    queries = query_data['queries']

logging.info("Running queries...")
results_list = []
for query in queries:
    logging.info(f"Processing query: {query}")
    query_vector = model.encode([query])[0]
    results = client.search(
        collection_name=collection_name,
        query_vector=query_vector,
        limit=5
    )
    result_row = [query] + [result.payload for result in results]
    results_list.append(result_row)

# Convert results_list to a DataFrame
output_df = pd.DataFrame(results_list, columns=['query'] + [f'result_{i+1}' for i in range(5)])

# Save results to CSV
output_file = f'results/query_results_{query_filename}.csv'
logging.info(f"Saving query results to {output_file}...")
output_df.to_csv(output_file, index=False)
logging.info("Query results saved successfully.")