import os
from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "SmartStudy AI"
    API_V1_STR: str = "/api/v1"
    
    SECRET_KEY: str = "super-secret-smartstudy-capstone-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    DATABASE_URL: str = "sqlite:///./smartstudy.db"
    BACKEND_CORS_ORIGINS: Union[str, List[str]] = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000"

    # AI & RAG Configuration
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.0-flash"
    EMBEDDING_PROVIDER: str = "local"  # "local", "openai", "gemini"
    LLM_PROVIDER: str = "mock"        # "mock", "openai", "gemini"
    
    CHROMA_PERSIST_DIR: str = os.path.join("data", "chroma_db")
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 25
    
    CHUNK_SIZE: int = 600
    CHUNK_OVERLAP: int = 100
    EMBEDDING_BATCH_SIZE: int = 32
    TOP_K: int = 4
    SIMILARITY_THRESHOLD: float = 0.50

    @property
    def cors_origins(self) -> List[str]:
        if isinstance(self.BACKEND_CORS_ORIGINS, str):
            return [i.strip() for i in self.BACKEND_CORS_ORIGINS.split(",") if i.strip()]
        return self.BACKEND_CORS_ORIGINS

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
