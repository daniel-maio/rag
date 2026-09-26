# =============== Imports ===============

from pathlib import Path
import orjsonl
import hashlib
import pandas as pd

from elasticsearch import Elasticsearch

import logging

# =============================================== #

import os

ELASTIC_HOST_NAME = os.getenv("ELASTIC_HOST_NAME")

ELASTIC_INDEX_NAME = os.getenv("ELASTIC_INDEX_NAME")

# =============================================== #

import sys

base_dir = base_dir = Path(__file__).parent.parent

sys.path.insert(0, base_dir)

from tasks.connection import get_connection

json_path = base_dir / "data/dataset1.jsonl"

csv_path = base_dir / "data/dataset2.csv"

# Number of "law cases"
n = 12

# =============== Tasks ===============

def create_table():

    conn, cursor = get_connection()

    truncate = f"""
                TRUNCATE TABLE documents
                """

    try:
        create = f"""
            CREATE TABLE IF NOT EXISTS documents (
                id SERIAL PRIMARY KEY,
                doc_id VARCHAR(50),
                question TEXT NOT NULL,
                text TEXT NOT NULL
            );
        """
        cursor.execute(f"DROP TABLE documents")
        cursor.execute(create)
        cursor.execute(truncate)
    
    except Exception as e:
        print(e)

        try: # empty table
            truncate = f"""
            TRUNCATE TABLE documents
            """
            cursor.execute(truncate)

        except Exception as e:
            print(e)
    
    
    conn.commit()
    cursor.close()
    conn.close()

def get_id(s:str):
    
    doc_id = hashlib.md5(s.encode()).hexdigest()
    
    return doc_id


def insert_json_data():

    conn, cursor = get_connection()

    logging.info(f"Json data path: {json_path}")

    json_data = orjsonl.load(json_path)

    json_list = []
    for doc in json_data[:n]:
        s = f"{doc['answer'][:10]}-{doc['question']}"
    
        json_list.append({
            "doc_id": hashlib.md5(s.encode()).hexdigest()[:8],
            "question": doc['question'],
            "text": doc['answer']
        })
    
    logging.info(f"Len json data: {len(json_list)}")

    json_query = f"""
    INSERT INTO documents (doc_id, question, text) VALUES (%(doc_id)s, %(question)s, %(text)s);
    """

    logging.info(f"Inserting Data...")
    cursor.executemany(query = json_query, vars_list = json_list)
    conn.commit()

    cursor.execute(f"SELECT * from documents")

    results = cursor.fetchall()

    logging.info(f"Results: {results}")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    logging.info(f"Operation completed successfully.")
    
    return None
    

def insert_csv():
    
    conn, cursor = get_connection()

    logging.info(f"CSV_path: {csv_path}")

    csv_data = pd.read_csv(csv_path, header=0, nrows=n).dropna(axis=0)

    csv_list = []

    for _, row in csv_data.iterrows():
        s = f"{row['case_text'][:10]}-{row['case_title']}"
        
        csv_list.append(
            {
                "doc_id": hashlib.md5(s.encode()).hexdigest()[:8],
                "question": row['case_title'],
                "text": row['case_text']
            }
        )
    
    logging.info(f"Lenght data: {len(csv_list)}")

    csv_query = f"""
    INSERT INTO documents (doc_id, question, text) VALUES (%(doc_id)s, %(question)s, %(text)s);
    """

    logging.info(f"Inserting Data...")
    
    cursor.executemany(query = csv_query, vars_list = csv_list)
    conn.commit()

    cursor.execute(f"SELECT * from documents")

    results = cursor.fetchall()

    logging.info(f"Results: {results}")

    conn.commit()
    cursor.close()
    conn.close()

    logging.info(f"Operation completed successfully.")
    
    return None
    

def retrieve_data():

    conn, cursor = get_connection()

    logging.info(f"Retrieving Data from Database...")

    cursor.execute(f"SELECT * from documents")

    results = cursor.fetchall()

    logging.info(f"Results: {results}")

    documents = []

    for result in results:
        documents.append(result)
    
    logging.info(f"Len docs: {len(documents)}")

    cursor.close()
    conn.close()

    return documents

def create_index(documents):

    conn, cursor = get_connection()

    es_client = Elasticsearch(f"http://{ELASTIC_HOST_NAME}:9200") # "http://<elasticsearch-container-id>:9200"

    index_settings = {
        "settings": {
            "number_of_shards":1,
            "number_of_replicas":0
        },
        "mappings": {
            "dynamic": False,
            "properties": {
                "doc_id": { "type": "text" },
                "question": { "type": "text" },
                "text": { "type": "text" }
            }
        }
    }

    logging.info(f"Elasticsearch Index: {ELASTIC_INDEX_NAME}")

    if es_client.indices.exists(index=ELASTIC_INDEX_NAME):
        es_client.indices.delete(index=ELASTIC_INDEX_NAME)

    logging.info(f"Creating Index...")
    es_client.indices.create(index=ELASTIC_INDEX_NAME, body=index_settings)

    for doc in documents:
        es_client.index(index=ELASTIC_INDEX_NAME, document=doc)

    cursor.close()
    conn.close()

    return f"Operation succeeded!"