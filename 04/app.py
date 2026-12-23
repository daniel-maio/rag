## === Imports === ##

import os
from pathlib import Path

# Llama Parse
import asyncio
from pydantic import BaseModel, Field
from llama_cloud import AsyncLlamaCloud

# Ollama Embedding
from llama_index.embeddings.ollama import OllamaEmbedding

# LLM
from llama_index.llms.ollama import Ollama

# Llama Index (Vector Store)
from llama_index.core import Settings
from llama_index.core import VectorStoreIndex
from llama_index.core.schema import TextNode

# Chat Engine
from llama_index.core.memory import ChatMemoryBuffer

# Web App
import streamlit as st

from dotenv import load_dotenv
load_dotenv()

## === Variables === ##

LLAMA_CLOUD_API_KEY = os.getenv("LLAMA_CLOUD_API_KEY")

embedding_model_id = "embeddinggemma:300m"
llm_model_id = "tinyllama:latest"

# === Paths === #

root = Path.cwd()

financial_analyst_path = root / "documents/financial_analyst.docx"
logistics_analyst_path = root / "documents/logistics_analyst.docx"
quality_analyst_path = root / "documents/quality_analyst.docx"

# === Initializations and Configuration === #

class Resume(BaseModel):
    name: str = Field(description="Full name of candidate")
    email: str = Field(description="Email address")
    skills: list[str] = Field(description="Technical skills and technologies")
    experience: list[str] = Field(description="Professional Experience.")
    education: list[str] = Field(description="Education")
    additional: list[str] = Field(description="Additional Information")

EXTRACT_CONFIG = {
    "data_schema": Resume.model_json_schema(),
    "extraction_target": "per_doc",
    "tier": "agentic",
}

client = AsyncLlamaCloud(api_key=LLAMA_CLOUD_API_KEY)
semaphore = asyncio.Semaphore(1)  # Limit concurrency

embed_model = OllamaEmbedding(
    model_name=embedding_model_id
)

llm_model = Ollama(
    model=llm_model_id,
    request_timeout=60,
    context_window=5_000, # Manually set the context window to limit memory usage
    temperature=0
)

Settings.embed_model = embed_model
Settings.llm = llm_model

memory = ChatMemoryBuffer.from_defaults(token_limit=1_000)

# === Functions === #

async def process_path(file_path: str):
    async with semaphore:
        file_obj = await client.files.create(file=file_path, purpose="extract")

        job = await client.extract.create(
            file_input=file_obj.id,
            configuration=EXTRACT_CONFIG,
        )

        while job.status not in ("COMPLETED", "FAILED", "CANCELLED"):
            await asyncio.sleep(5)
            job = await client.extract.get(job.id)

    return job.extract_result


async def extract():

    file_paths = [financial_analyst_path, logistics_analyst_path, quality_analyst_path]

    results = await asyncio.gather(*(process_path(path) for path in file_paths))

    return results

def get_embeddings(texts):

    embeddings = embed_model.get_text_embedding_batch(
        texts,
        show_progress=True
    )

    return embeddings

def get_nodes(texts, embeddings):

    nodes = []

    for i, (text, emb) in enumerate(zip(texts, embeddings)):
        node = TextNode(
            text=text,
            embedding=emb,
            id_=f"doc_{i}",
        )
        nodes.append(node)

    return nodes

## === Streamlit Main Function === #

@st.cache_resource(show_spinner="Extracting documents and generating embeddings...")
def build_index():
    results = asyncio.run(extract())
    
    texts = [", ".join(f"{k}: {v}" for k, v in d.items()) for d in results]
    embeddings = get_embeddings(texts)
    nodes = get_nodes(texts, embeddings)
    index = VectorStoreIndex(nodes=nodes)
    return index

# === Streamlit Page Layout === #

st.set_page_config(page_title="AI HR Assistant", layout="wide") 

st.title(body="Human Resource Assistant", text_alignment="center")
st.subheader(body="Resume Analysis", text_alignment="center")

st.sidebar.title(body="Instructions", text_alignment="left")

st.sidebar.write("""
- Upload the resumes to the `./documents` directory.
- Type specific questions about the candidates to obtain detailed answers based on the analysis of the resumes.
- The assistant uses advanced Prompt Engineering and RAG techniques to ensure the accuracy of the answers.
- Initial document processing may take 1 to 2 minutes. Please be patient and wait.
""")

with st.sidebar:
    st.header(body="Chat Configurations", text_alignment="center")
    
    if st.button(label="Clear Conversation", use_container_width=True):

        st.session_state.messages = []

        if "chat_engine" in st.session_state:
            st.session_state.chat_engine.reset()

        st.rerun()

## === Streamlit Workflow === ##

index = build_index()

context_prompt = (
    "You are a chatbot that analyses resumes.\n\n"
    "Use ONLY the retrieved resume information below to answer the question.\n"
    "If a candidate does not satisfy the requirement, ignore.\n"
    "Do not invent information.\n\n"
    "Retrieved resume information:\n"
    "{context_str}\n\n"
    "Question: {query_str}\n\n"
    "Answer clearly and directly."
)

chat_engine = index.as_chat_engine(
        chat_mode="condense_plus_context",
        memory=memory,
        llm=llm_model,
        context_prompt=context_prompt,
        verbose=True,
        similarity_top_k=3
    )

if "chat_engine" not in st.session_state:

    st.session_state.chat_engine = chat_engine

if "messages" not in st.session_state:

    st.session_state.messages = [{"role": "assistant", "content": "Hello! I am your HR assistant. Please enter a question below."}]

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

if prompt := st.chat_input("Type your question..."):

    st.session_state.messages.append({"role": "human", "content": prompt})

    with st.chat_message("human"):

        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            response = st.session_state.chat_engine.chat(prompt)

            st.markdown(response.response)

            with st.expander("Consult Retrieved Docs"):

                for node in response.source_nodes:

                    st.write(f"**Score:** {node.score:.4f}")
                    st.caption(node.node.get_content())
                    st.divider()

    st.session_state.messages.append(
        {"role": "assistant", "content": response.response}
    )