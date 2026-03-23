# Your Project Name

## Setup

1. Clone the repository.
2. Navigate to the project directory.
3. Install the dependencies:
    ```bash
    pip install -r requirements.txt
    ```
4. Run the Python script with the CSV or Excel file path, the column to vectorize, and either a query or a query file:
    ```bash
    python src/main.py --csv_file ../data/your_csv_file.csv --column_to_vectorize your_column_name --query "Your query text" --storage_folder /path/to/your_storage_folder
    ```
    or
    ```bash
    python src/main.py --excel_file ../data/your_excel_file.xlsx --column_to_vectorize your_column_name --query_file ../data/your_query_file.csv --storage_folder ../data/your_storage_folder
    ```

## Description

This project demonstrates how to use Qdrant with Sentence Transformers to create and query a vector database from CSV and Excel files.