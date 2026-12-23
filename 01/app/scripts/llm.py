# =============================================== #

import hashlib
from huggingface_hub import InferenceClient

# =============================================== #

import os

HUGGINGFACE_KEY = os.getenv("HUGGINGFACE_KEY")

API_URL = os.getenv("API_URL")

# =============================================== #

from scripts.connection import get_connection

# =============================================== #

def generate_response(query, context):

    client = InferenceClient(
        provider="hf-inference",
        api_key=HUGGINGFACE_KEY,
    )


    answer = client.question_answering(
        question=query,
        context=context,
        model=API_URL,
    )

    response = answer.answer
    
    return response


def insert_llm_response(query, mrr, context, response):

    conn, cur = get_connection()

    sql_create_llm_response = f"""
                CREATE TABLE IF NOT EXISTS llm_response (
                    id SERIAL PRIMARY KEY,
                    created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    response_id VARCHAR(50),
                    metric_mrr INT,
                    question TEXT NOT NULL,
                    context TEXT NOT NULL,
                    response TEXT NOT NULL
                );
    """

    cur.execute(sql_create_llm_response)

    insert_query = """
    INSERT INTO llm_response
    (response_id, metric_mrr, question, context, response)
    VALUES
    (%(response_id)s, %(metric_mrr)s, %(question)s, %(context)s, %(response)s);
    """

    es_llm_doc = {
    "response_id": hashlib.md5(query.encode()).hexdigest()[:10],
    "metric_mrr": mrr,
    "question": query,
    "context": context,
    "response": response
}

    cur.execute(query=insert_query, vars=es_llm_doc)
    conn.commit()

    cur.close()
    conn.close()