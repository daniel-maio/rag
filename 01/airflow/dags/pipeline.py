import pendulum

from datetime import timedelta

from tasks.data import create_table, insert_json_data, insert_csv, retrieve_data, create_index

from airflow.sdk import dag, task

@dag(
    dag_id="first_project",
    schedule="@hourly",
    start_date=pendulum.datetime(2026, 7, 11, tz="UTC"),
    catchup=False
)
def flow():
    
    @task()
    def dag_create_table():
        create_table()
    
    @task()
    def dag_insert_json():
        insert_json_data()

    @task()
    def dag_insert_csv():
        insert_csv()

    @task()
    def dag_retrieve_data():
        docs = retrieve_data()
        return docs

    @task()
    def dag_index(docs):
        create_index(docs)

    dag_create_table()
    dag_insert_json()
    dag_insert_csv()
    docs = dag_retrieve_data()
    dag_index(docs)

    
flow()