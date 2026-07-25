"""
Application configuration using Pydantic Settings.
Loads from .env file automatically.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # IBM Watsonx
    ibm_watsonx_api_key: str = ""
    ibm_watsonx_url: str = "https://us-south.ml.cloud.ibm.com"
    ibm_watsonx_project_id: str = ""

    # IBM Langflow
    ibm_langflow_endpoint: str = ""
    ibm_langflow_api_key: str = ""
    ibm_langflow_flow_id: str = ""

    # Application
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    secret_key: str = "dev-secret-key"
    debug: bool = True

    # Vector Store
    chroma_persist_dir: str = "./data/vectorstore"
    chroma_collection_name: str = "dip_diet_knowledge"

    # Embedding
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # LLM
    watsonx_model_id: str = "ibm/granite-13b-chat-v2"
    watsonx_max_tokens: int = 1024
    watsonx_temperature: float = 0.7
    watsonx_top_p: float = 0.9

    # Data Paths
    data_dir: str = "./data"
    knowledge_base_dir: str = "./data/knowledge_base"
    uploads_dir: str = "./data/uploads"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()
