
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):

    PROJECT_NAME: str = "RAG Chatbot API"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"

    ENVIRONMENT: str = "development"
    DEBUG: bool = False

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    # Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS: set[str] = {".pdf", ".docx", ".txt"}
    DOCUMENT_UPLOAD_DIR: str = "app/data"
    DATABASE_URL: str 
    RABBITMQ_URL : str
    QDRANT_URL : str
   
    
    # Embeddings
    EMBEDDING_MODEL: str = "BAAI/bge-m3"

    # Vector database
    CHROMA_PERSIST_DIR: str = str(BASE_DIR / "data" / "chroma")

    # LLM
    GEMINI_API_KEY : str
    LLM_MODEL: str = "gemini-3.8-flash"
    LLM_TEMPERATURE: float = 0.0

    # Retrieval
    RERANKING_MODEL: str = "BAAI/bge-reranker-v2-m3"

    # Security
    #SECRET_KEY: str = Field(min_length=32)

    model_config = SettingsConfigDict(
        env_file=BASE_DIR/".venv/.env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
