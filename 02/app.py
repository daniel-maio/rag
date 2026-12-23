# ==== Imports === #

import sqlite3
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from pydantic import BaseModel

from fastapi import FastAPI, HTTPException

from ollama import Client

# ==== Variables === #

llm_model = "gemma4:12b"

database_name = "database.db"

# ==== Logging === #

import logging

logging.getLogger().handlers.clear()

# create logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

logger.propagate = False

# Loop through a shallow copy of the handlers list and remove them safely
for handler in logger.handlers[:]:
    logger.removeHandler(handler)
    handler.close()

# create console handler and set level to debug
handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)

# create formatter
formatter = logging.Formatter(
    fmt='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y/%m/%d %H:%M:%S')

# add formatter to handler
handler.setFormatter(formatter)

# add handler to logger
logger.addHandler(handler)

# 'application' code
logger.debug('debug message')
logger.info('info message')
logger.warning('warn message')
logger.error('error message')
logger.critical('critical message')

# ===

def get_time(duration):

   min, sec = divmod(duration / 1e9, 60)
   sec = round(sec)

   return str(timedelta(minutes=min, seconds=sec))

# ===

def sqlite_connection(database_name):
    
    conn = sqlite3.connect(database_name)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    return conn, cursor

# ====

def create_table(database_name):

    conn, cursor = sqlite_connection(database_name)

    create_table_query = f"""
        CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        unique_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        gender TEXT NOT NULL,
        symptoms TEXT NOT NULL
    );
    """
    
    logger.info(f"Creating Table...")
    
    cursor.execute(create_table_query)

    conn.commit()

    logger.info(f"Table created.")

    cursor.close()
    conn.close()

    return None

# ==== Fast API === #

@asynccontextmanager
async def lifespan(app: FastAPI):
    
    create_table(database_name)
    
    yield

app = FastAPI(lifespan=lifespan)

class Patient(BaseModel):
    unique_id: int
    name: str
    age: int
    gender: str
    symptoms: list[str]

@app.post("/patients")
async def register_patient(data: Patient):

    conn, cursor = sqlite_connection(database_name)

    unique_id, name, age, gender, symptoms = (
        data.unique_id,
        data.name,
        data.age,
        data.gender,
        data.symptoms,
    )
    
    symptoms_str = ", ".join(symptoms)

    cursor.execute(f"SELECT * from patients WHERE unique_id = ?", (unique_id,))

    patient = cursor.fetchone()

    if patient:
        logger.info(dict(patient))
        cursor.execute(f"UPDATE patients SET symptoms = ? WHERE unique_id = ?;", (symptoms_str, unique_id))

    else:
        cursor.execute(f"INSERT INTO patients (unique_id, name, age, gender, symptoms) VALUES (?, ?, ?, ?, ?) RETURNING *;",
                        (unique_id, name, age, gender, symptoms_str))
    
    register = cursor.fetchone()
    logger.info(dict(register))

    conn.commit()

    cursor.execute(f"SELECT * from patients WHERE unique_id = ?", (unique_id,))

    patient = cursor.fetchone()

    cursor.close()
    conn.close()

    if patient:
        
        user_prompt = f"""
            Patient name - {patient['name']}
            Patient Age - {patient['age']}
            Patient Gender - {patient['gender']}
            Patient Symptoms - {patient['symptoms']}
        """

        logger.info(user_prompt)

        system_prompt = f"""
        This is purely for educational purposes.
        You are a medical expert capable of recommending personalized treatments.
        Provide treatment recommendations for the patient.
        """

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        client = Client()

        response = client.chat(model=llm_model, messages=messages)

        return {
            "patient_name": patient["name"],
            "recommendation": response.message.content}