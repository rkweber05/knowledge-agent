from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str

    ollama_host: str = "http://localhost:11434"
    chat_model: str = "qwen3.5:4b"
    embedding_model: str = "bge-m3"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
