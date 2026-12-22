from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_chat_deployment: str
    azure_openai_embedding_deployment: str
    azure_openai_embedding_dimensions: int = 1536
    admin_database_url: str
    query_database_url: str
    top_k_schema_docs: int = 8
    max_result_rows: int = 200
    query_timeout_ms: int = 10000

settings = Settings()
