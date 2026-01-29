import os
from dotenv import load_dotenv
from azure.data.tables import TableServiceClient
from openai import AzureOpenAI
import streamlit as st

# Load variables from .env
load_dotenv()

# Initialize Clients
# Use st.cache_resource to avoid reconnecting to Azure on every page refresh
@st.cache_resource
def get_table_client():
    try:
        service = TableServiceClient.from_connection_string(conn_str=os.getenv("COSMOS_CONNECTION_STRING"))
        return service.create_table_if_not_exists(table_name=os.getenv("COSMOS_TABLE_NAME"))
    except Exception as e:
        st.error(f"Eroare Cosmos DB: {e}")
        st.stop()

@st.cache_resource
def get_ai_client():
    try:
        return AzureOpenAI(
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION")
        )
    except Exception as e:
        st.error(f"Eroare OpenAI: {e}")
        st.stop()

# Ready-to-use instances
table_client = get_table_client()
ai_client = get_ai_client()

# Constants
DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT")
HISTORY_DIM = 12