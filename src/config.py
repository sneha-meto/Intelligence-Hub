from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv


load_dotenv()


class Settings(BaseSettings):
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Data source
    fastapi_repo: str = "fastapi/fastapi"
    fastapi_version: str = "0.168.0"  # e.g. "0.x.y"

    # Qdrant
    qdrant_url: str = "http://localhost:6333"
    collection_name: str = "fastapi_docs"

    # Models
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    llm_model: str = "openai/gpt-oss-20b"

    # Secrets (loaded from environment or .env)
    llm_api_key: str = ""
    github_token: str = ""
    
    # Data paths and limits
    data_dir: str = "data/raw"
    max_discussions: int = 1500   # answered discussions to keep
    max_issues: int = 500         # closed issues to keep
    holdout_size: int = 40
    random_seed: int = 42
    
    # Paths
    docs_path: str = "data/raw/en/docs" 
    processed_dir: str = "data/processed"

    # Chunking and retrieval
    chunk_max_chars: int = 2000      # roughly 500 tokens
    top_k: int = 5
    min_score: float = 0.0           # raise later, once evaluation shows what works
    query_prefix: str = "Represent this sentence for searching relevant passages: "

    # Generation
    max_tokens: int = 800


settings = Settings()