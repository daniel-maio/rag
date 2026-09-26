# =============================================== #

from elasticsearch import Elasticsearch
import os

ELASTIC_HOST_NAME = os.getenv("ELASTIC_HOST_NAME")

ELASTIC_INDEX_NAME = os.getenv("ELASTIC_INDEX_NAME")

# ====================================================================

import logging

while logging.root.handlers:
    logging.root.removeHandler(logging.root.handlers[-1])

logger = logging.getLogger(__name__)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

log_format = logging.Formatter('%(asctime)s - %(levelname)s - %(name)s - %(message)s')
console_handler.setFormatter(log_format)

logger.addHandler(console_handler)

# ====================================================================

def get_es_client():

    logger.info(f"Connecting to Elastic Search...")
        
    es_client = Elasticsearch(hosts=f"http://{ELASTIC_HOST_NAME}:9200")
   
    return es_client


def es_search(ELASTIC_INDEX_NAME, QUERY, k) -> list:

    client = get_es_client()

    search_query = {
        "bool": {
            "must": {
                "multi_match": {
                    "query": QUERY,
                    "fields": ["question", "answer"],
                    "type": "best_fields"
                }
            }
        }
    }

    logger.info(f"Searching...")

    response = client.search(index=ELASTIC_INDEX_NAME, query=search_query)

    print(f"Response: {response}")

    retrieved_docs = []

    for hit in response["hits"]["hits"]:
            retrieved_docs.append(
                {
                "id": hit["_id"],
                "score":hit["_score"],
                "doc_id":hit["_source"]["doc_id"],
                "question": hit["_source"]["question"],
                "text": hit["_source"]["text"]
                }
            )
    
    return retrieved_docs

def get_context(retrieved_docs, rank):

    context = retrieved_docs[int(rank)]['text']

    return context