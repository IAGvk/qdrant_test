# Qdrant Vector Search — Security Controls & Threat Mapping

## What This Project Does

This project uses **Qdrant** (an open-source vector database) together with **Sentence Transformers** to perform **semantic similarity search** over cybersecurity datasets. The primary use case is mapping security-related queries (attack scenarios, recommendations, attack trees) to the most relevant items in two knowledge bases:

| Collection                            | Source CSV                    | What it contains                                                                                                   |
| ------------------------------------- | ----------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `control_description_collection`      | `data/ControlLib_Table.csv`   | Organisation's internal security controls (49 controls with IDs, names, descriptions, toolsets, CIS/NIST mappings) |
| `threat_event_description_collection` | `data/Threat_Model_Table.csv` | Threat events from a threat model (adversarial threats like phishing, DoS, credential dumping, etc.)               |

Three different query sets are run against **each** collection:

| Query file                  | Purpose                                                                     |
| --------------------------- | --------------------------------------------------------------------------- |
| `data/attack_queries.json`  | Short attack scenario descriptions (e.g. "Phishing and Social Engineering") |
| `data/attack_trees.json`    | Detailed attack trees with step-by-step attacker goals                      |
| `data/recommendations.json` | Security recommendations (e.g. "Implement Strong Authentication")           |

This produces **6 result CSVs** (3 query types × 2 collections) in the `results/` folder, each containing the top-5 semantically similar matches per query.

---

## How Qdrant Is Used (End-to-End Flow)

```
CSV/Excel data
      │
      ▼
┌─────────────────────┐
│  Load with pandas    │
└──────────┬──────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Encode a chosen text column     │
│  using SentenceTransformer       │
│  (paraphrase-MiniLM-L6-v2)      │
│  → 384-dim vectors               │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Create / recreate a Qdrant      │
│  collection with Cosine distance │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Upsert all rows as PointStructs │
│  (vector + full row as payload)  │
└──────────┬───────────────────────┘
           │
           ▼
┌──────────────────────────────────┐
│  Encode each query, search       │
│  collection, return top-5        │
└──────────┬───────────────────────┘
           │
           ▼
      results/*.csv
```

### Key Qdrant concepts exercised

| Concept                   | Where it happens                                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **Docker deployment**     | `src/qd_utils.py` — pulls and runs `qdrant/qdrant` image with a mapped storage volume                         |
| **Client initialisation** | `src/main.py` — `QdrantClient(host='localhost', port=6333)`                                                   |
| **Collection creation**   | `client.recreate_collection(...)` with `VectorParams(size=384, distance="Cosine")`                            |
| **Point ingestion**       | Build `PointStruct(id=uuid, vector=[...], payload={...})` per row, then `client.upsert(...)`                  |
| **Semantic search**       | Encode query → `client.search(collection_name, query_vector, limit=5)`                                        |
| **Persistent storage**    | Storage folder mounted at `qdrant_storage/` (or custom path via `--storage_folder`) so data survives restarts |

---

## How Qdrant Was Tested

Testing was done by running `src/main.py` against two real-world datasets with three different query sets each. The test matrix:

```
                     ┌──────────────────────┐   ┌──────────────────────┐
                     │  Control Library      │   │  Threat Model        │
                     │  (ControlLib_Table)   │   │  (Threat_Model_Table)│
                     └──────┬───────────────┘   └──────┬───────────────┘
                            │                          │
  attack_queries.json  ─────┼──────────────────────────┤
  attack_trees.json    ─────┼──────────────────────────┤
  recommendations.json ─────┼──────────────────────────┤
                            │                          │
                            ▼                          ▼
                    results/control_lib/       results/threat_model/
                      query_results_*.csv        query_results_*.csv
```

### Example commands used

```bash
# Index the controls library on the Control_Description column and query with attack queries
python src/main.py \
  --csv_file data/ControlLib_Table.csv \
  --column_to_vectorize Control_Description \
  --query_file data/attack_queries.json

# Index the threat model on the Threat_Event_Description column
python src/main.py \
  --csv_file data/Threat_Model_Table.csv \
  --column_to_vectorize Threat_Event_Description \
  --query_file data/attack_queries.json
```

### What the results show

Each result CSV has columns: `query, result_1, result_2, result_3, result_4, result_5`.

For example, querying **"Phishing and Social Engineering"** against the **control library** returns:
1. Endpoint Intrusion Detection
2. Encryption of data at rest
3. Endpoint firewall
4. Denial of Service Protection
5. Web Application Firewall

The same query against the **threat model** returns:
1. ADV002: Unauthorised access to legitimate authentication credentials
2. ADV011: Misuse of information systems
3. ADV004: Unauthorised monitoring/modification of communications
4. ADV012: Unauthorised physical access
5. ADV018: Phishing

This validates that Qdrant's cosine-similarity search surfaces contextually relevant results from both structured security datasets.

---

## The Notebook: Data Preparation & LLM-Assisted Mapping

`data_prep_mitre_control_lib.ipynb` is a separate data-preparation pipeline that does **not** use Qdrant. It uses **Azure OpenAI (GPT-4o)** via LangChain to:

1. **Forward mapping** — For each internal control, ask the LLM which MITRE ATT&CK mitigations apply, producing `individual_mappings.json`
2. **Reverse mapping** — For each MITRE mitigation, ask the LLM which internal controls align, producing `rev_mapping_manual_mit_to_controls_final.json`
3. **Combined mapping** — Join attack techniques → mitigations → controls into a flat CSV (`nexus_controls_mapped.csv`)
4. **Prompt engineering helpers** — `map_inputs_to_prompt_statements()` converts threat-model questionnaire answers into structured prompt context

This notebook generates the enriched data files that could then be indexed into Qdrant for richer semantic search.

---

## Project Structure

```
├── src/
│   ├── main.py              # CLI tool: load data → vectorize → create collection → query → save results
│   └── qd_utils.py          # Helper to pull & run Qdrant Docker container
├── data/
│   ├── ControlLib_Table.csv          # Controls library (49 controls)
│   ├── Threat_Model_Table.csv        # Threat events table
│   ├── attack_queries.json           # Query set: attack scenarios
│   ├── attack_trees.json             # Query set: detailed attack trees
│   ├── recommendations.json          # Query set: security recommendations
│   ├── controls_library.csv          # Simplified controls (ID, name, description)
│   ├── ControlLib_Mapped_Mitigations_v3.csv  # Control-to-mitigation mapping
│   ├── nexus_controls_mapped.csv     # Final merged mapping table
│   ├── context_vector_data/          # Qdrant on-disk storage snapshots
│   └── *.json / *.txt                # Intermediate LLM mapping outputs
├── results/
│   ├── control_lib/                  # Top-5 results from control library collection
│   │   ├── query_results_attack_queries.csv
│   │   ├── query_results_attack_trees.csv
│   │   └── query_results_recommendations.csv
│   └── threat_model/                 # Top-5 results from threat model collection
│       ├── query_results_attack_queries.csv
│       ├── query_results_attack_trees.csv
│       └── query_results_recommendations.csv
├── data_prep_mitre_control_lib.ipynb  # LLM-assisted mapping notebook
├── requirements.txt
└── Readme.md
```

---

## Setup

### Prerequisites

- **Docker** (to run Qdrant)
- **Python 3.9+**

### Install

```bash
git clone <repo-url>
cd qdrant_tests
pip install -r requirements.txt
```

### Start Qdrant

```bash
docker run -p 6333:6333 -v $(pwd)/qdrant_storage:/qdrant/storage:z qdrant/qdrant
```

### Run

```bash
# Single query
python src/main.py \
  --csv_file data/ControlLib_Table.csv \
  --column_to_vectorize Control_Description \
  --query "Phishing attacks targeting user credentials"

# Batch queries from a JSON file
python src/main.py \
  --csv_file data/ControlLib_Table.csv \
  --column_to_vectorize Control_Description \
  --query_file data/attack_queries.json
```

### CLI Arguments

| Argument                | Required                | Description                                       |
| ----------------------- | ----------------------- | ------------------------------------------------- |
| `--csv_file`            | One of csv/excel        | Path to CSV input                                 |
| `--excel_file`          | One of csv/excel        | Path to Excel input                               |
| `--column_to_vectorize` | Yes                     | Column name whose text will be embedded           |
| `--query`               | One of query/query_file | Single query string                               |
| `--query_file`          | One of query/query_file | JSON file with `{"queries": [...]}`               |
| `--storage_folder`      | No                      | Qdrant storage path (default: `./qdrant_storage`) |

---

## Reusable Qdrant Code Snippets

Below are small, self-contained code snippets extracted from this project that can be used to learn Qdrant step by step. See the full snippets in [qdrant_snippets/](qdrant_snippets/).

### 1. Start Qdrant via Docker (Python)

```python
import subprocess

def start_qdrant(storage_path="./qdrant_storage"):
    """Pull and run Qdrant in Docker with persistent storage."""
    subprocess.run(["docker", "pull", "qdrant/qdrant"], check=True)
    subprocess.run([
        "docker", "run", "-d", "-p", "6333:6333",
        "-v", f"{storage_path}:/qdrant/storage:z",
        "qdrant/qdrant"
    ], check=True)
```

### 2. Connect to Qdrant

```python
from qdrant_client import QdrantClient

client = QdrantClient(host="localhost", port=6333)
# Verify connection
print(client.get_collections())
```

### 3. Create a Collection

```python
from qdrant_client.models import VectorParams

client.recreate_collection(
    collection_name="my_collection",
    vectors_config=VectorParams(
        size=384,           # Must match your embedding model's output dimension
        distance="Cosine"   # Options: "Cosine", "Euclid", "Dot"
    )
)
```

### 4. Generate Embeddings with Sentence Transformers

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("paraphrase-MiniLM-L6-v2")  # 384-dim output

texts = ["Endpoint firewall protection", "Phishing attack prevention"]
vectors = model.encode(texts)  # shape: (2, 384)
```

### 5. Insert Points (Vectors + Metadata)

```python
import uuid
from qdrant_client.models import PointStruct

points = [
    PointStruct(
        id=str(uuid.uuid4()),
        vector=vectors[i].tolist(),
        payload={"text": texts[i], "index": i}
    )
    for i in range(len(texts))
]

client.upsert(collection_name="my_collection", points=points)
```

### 6. Semantic Search

```python
query = "How to protect against phishing?"
query_vector = model.encode([query])[0]

results = client.search(
    collection_name="my_collection",
    query_vector=query_vector,
    limit=5  # Return top-5 most similar
)

for r in results:
    print(f"Score: {r.score:.4f} | {r.payload}")
```

### 7. Full Mini-Pipeline (End-to-End)

```python
import uuid
import pandas as pd
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, PointStruct

# 1. Load data
df = pd.read_csv("data/controls_library.csv")

# 2. Embed
model = SentenceTransformer("paraphrase-MiniLM-L6-v2")
vectors = model.encode(df["Control_Description"].tolist())

# 3. Connect & create collection
client = QdrantClient(host="localhost", port=6333)
client.recreate_collection(
    collection_name="controls",
    vectors_config=VectorParams(size=384, distance="Cosine")
)

# 4. Insert
points = [
    PointStruct(
        id=str(uuid.uuid4()),
        vector=vectors[i].tolist(),
        payload=row.to_dict()
    )
    for i, (_, row) in enumerate(df.iterrows())
]
client.upsert(collection_name="controls", points=points)

# 5. Query
query_vec = model.encode(["Protect against ransomware"])[0]
results = client.search(
    collection_name="controls",
    query_vector=query_vec,
    limit=3
)
for r in results:
    print(f"{r.score:.3f} — {r.payload['Control_Name']}")
```

---

## Dependencies

```
qdrant-client    # Python client for Qdrant vector DB
pandas           # Data loading and manipulation
sentence-transformers  # Text embedding (paraphrase-MiniLM-L6-v2, 384-dim)
openpyxl         # Excel file support
```