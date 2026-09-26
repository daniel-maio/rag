# SQL, LLM, and RAG for an AI-Powered Personalized Recommendation System via API

The application exposes an endpoint that receives patient information, processes an input prompt for the LLM, and provides a treatment recommendation based on factors such as age and clinical condition. We use SQL to retrieve data stored in the RAG database, apply prompt engineering techniques to optimize interaction with the LLM, and generate personalized treatment suggestions through the AI-based recommendation system via API.

---

# Quickstart

### 1. Activate Env
```bash
conda activate <env>
```

### 2. Navigate to root folder
```bash
cd <root_folder>
```

### 3. Run:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

### 4. Open browser

http://localhost:8000/docs

## 5. Try it out, edit fields and Execute