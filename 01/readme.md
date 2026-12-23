
# Project Workflow:

1. Obtain raw data from source documents (CSV and JSON)
2. Insert data into the SQL database
3. Retrieve data from the SQL database
4. Insert retrieved data into the Elasticsearch index
5. Execute DAG (the airflow part is complete)
6. Semantic search will be performed in ELASTIC!


# Technologies

- HuggingFace: provides an LLM model in the cloud
- Elastic Search: document search system (text search) (elastic.co)
- Airflow: schedule and monitor the load process of the RAG system (airflow.apache.org)
- Grafana: dashboard for displaying metrics and logs (grafana.com)

# <u>Setup</u>


### 1. Create a HuggingFace API key (token) and Fernet Key

- a) https://huggingface.co/settings/tokens

- b) 
pip install cryptography\
from cryptography.fernet import Fernet\
key = Fernet.generate_key()

---

### 2. Edit .env file

---

### 3. Open the terminal or command prompt, navigate to the root folder with the files and run the command below to create the containers (Docker engine must be running)

```bash
docker-compose -p airflow up --build -d
```
---

### 4. Run DAG (airflow dashboard)

- In your browser: http://localhost:8080
- user: airflow
- pass: airflow

Run DAG (play button)

---

### 5. Interact with the LLM (via streamtlit)

- In your browser: http://localhost:8501

Example questions:

Can the landlord avoid liability for breaching this obligation if the state of disrepair is caused by the tenant's actions?\
Why did the plaintiff wait seven months to file an appeal?\
Can you provide more details on the clarification provided in Note 1?

---

### 6. Open your browser and access Grafana to load the dashboard

- In your browser: http://localhost:3000
- username: admin
- password: admin

Add Data Source: postgres sql
Edit the fields according to your psycopg2 connection. Grafana will connect to the postgres database that is running in the postgres container.

---

### 7. Send questions in the Generative AI app and monitor them through the Grafana Dashboard

---

### 8. End


# <u>Troubleshooting</u>

### 1. Elasticsearch incompatible versions

- Make sure the elasticsearch python library version of the airflow containers is the same as the Elastisearch container.
- Upgrade the lib if needed with pip.