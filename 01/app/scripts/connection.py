import psycopg2
from psycopg2.extras import RealDictCursor

# =============================================== #
import os
PG_HOST_NAME = os.getenv("PG_HOST_NAME")

# =============================================== #

def get_connection():

    conn = psycopg2.connect(
            host=PG_HOST_NAME,
            user="airflow",
            password="airflow",
            database="airflow",
            port="5432"
        )
    
    cur = conn.cursor(cursor_factory=RealDictCursor)

    print(conn.info)

    return conn, cur