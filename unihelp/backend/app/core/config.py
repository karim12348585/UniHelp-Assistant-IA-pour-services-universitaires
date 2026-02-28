"""
Configuration settings for UniHelp application.
Loads from environment variables with sensible defaults.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings loaded from environment."""
    
    # NVIDIA NIM API
    nvidia_api_key: str = Field(default="", env="NVIDIA_API_KEY")
    nvidia_api_base_url: str = Field(
        default="https://integrate.api.nvidia.com/v1",
        env="NVIDIA_API_BASE_URL"
    )
    
    # Model Configuration
    llm_model: str = Field(
        default="meta/llama-3.1-70b-instruct",
        env="LLM_MODEL"
    )
    embedding_model: str = Field(
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        env="EMBEDDING_MODEL"
    )
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent.parent
    chroma_persist_dir: Path = Field(default=None, env="CHROMA_PERSIST_DIR")
    documents_dir: Path = Field(default=None, env="DOCUMENTS_DIR")
    
    # Server
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    debug: bool = Field(default=True, env="DEBUG")
    
    # RAG Settings
    chunk_size: int = 600
    chunk_overlap: int = 100
    retrieval_k: int = 5
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Set default paths relative to base_dir
        if self.chroma_persist_dir is None:
            self.chroma_persist_dir = self.base_dir / "data" / "chromadb"
        if self.documents_dir is None:
            self.documents_dir = self.base_dir.parent / "documents"
        
        # Ensure directories exist
        self.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
        self.documents_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
