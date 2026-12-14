from pydantic_settings import BaseSettings, SettingsConfigDict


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
    llm_model: str = "REPLACE_WITH_MODEL_NAME"

    # Secrets (loaded from environment or .env)
    llm_api_key: str = ""
    github_token: str = ""


settings = Settings()