# =============================================== #

import logging
import psycopg2
from psycopg2.extras import RealDictCursor

import os

PG_HOST_NAME = os.getenv("PG_HOST_NAME")

# =============================================== #

def get_connection():

    logging.info("Connecting to Postgres Database.")

    try:
        conn = psycopg2.connect(
                host=PG_HOST_NAME,
                user="airflow",
                password="airflow",
                database="airflow",
                port="5432"
            )
    
        cur = conn.cursor(cursor_factory=RealDictCursor)
        logging.info(f"Connection info: {conn.info}")

        return conn, cur
        
    except Exception as e:
        logging.exception("Could not connect to Postgres Database.")