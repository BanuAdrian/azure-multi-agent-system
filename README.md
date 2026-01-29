# Azure Multi-Agent System

This project implements a multi-agent system using Azure OpenAI and Streamlit, featuring persistent memory and user profiles.

## Prerequisites

- Python 3.8+
- An Azure OpenAI API Key and Endpoint

## Setup

1.  **Clone or Download the Repository**
    Navigate to the project folder.

2.  **Create a Virtual Environment (Optional but Recommended)**
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Linux/Mac
    source .venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configuration**
    Ensure you have a `.env` file in the root directory with the necessary credentials:
    ```env
    AZURE_OPENAI_ENDPOINT="your_endpoint_here"
    AZURE_OPENAI_API_KEY="your_key_here"
    AZURE_OPENAI_DEPLOYMENT_NAME="your_deployment_name"
    AZURE_TABLE_CONNECTION_STRING="your_storage_connection_string"
    ```
    *(Note: Check `config.py` for exact variable names if strictly needed, but these are standard)*

## Running the Application

To start the dashboard, run:

```bash
streamlit run app.py
```

The application will open in your default browser (usually at `http://localhost:8501`).
