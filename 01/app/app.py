# =============================================== #

import time
import streamlit as st

# =============================================== #

import os

ELASTIC_INDEX_NAME = os.getenv("ELASTIC_INDEX_NAME")

ELASTIC_HOST_NAME = os.getenv("ELASTIC_HOST_NAME")

# =============================================== #

from scripts.search import es_search, get_context
from scripts.evaluation import metric_mrr
from scripts.llm import generate_response, insert_llm_response

# =============================================== #

def main():

    # Page Config
    st.set_page_config(page_title="LLM Ops", page_icon=":100:", layout="wide")

    # Side Bar
    st.sidebar.title("RAG System")
    st.sidebar.subheader("Project")
    st.sidebar.write("Deploy and Operationalization of a Generative AI Application with LLM and RAG")
    st.sidebar.markdown("---")

    # Main Header
    st.title("AI Assistant")
    st.write("Ask questions and get accurate answers about legal documents.")
    st.write("The questions must be in English because the RAG was created using English data.")

    # # Session variables
    if 'response' not in st.session_state:
         st.session_state.response = None
    # if 'doc_id' not in st.session_state:
    #     st.session_state.doc_id = None
    # if 'query' not in st.session_state:
    #     st.session_state.query = ""

    # User query
    QUERY = st.text_input("Hello! How can I help you?:")

    # Button to send query
    if st.button("Send"):
        if QUERY:
            with st.spinner("Preparing the Response..."):
                try:
                    # Retrieve documents
                    retrieved_docs = es_search(ELASTIC_INDEX_NAME, QUERY, 10)

                    mrr, rank = metric_mrr(retrieved_docs, QUERY)

                    context = get_context(retrieved_docs, rank)

                    response = generate_response(QUERY, context)
                    
                    insert_llm_response(QUERY, mrr, context, response)

                    st.session_state.response = response

                except Exception as e:
                    print(e)
                    st.error("Error processing the query. Check Elasticsearch and try again.")
        else:
            st.warning("Enter your question to continue.")

    # Exibindo o resultado da consulta
    if st.session_state.response:
        st.subheader("Reponse:")
        st.write(st.session_state.response)

if __name__ == "__main__":
    main()