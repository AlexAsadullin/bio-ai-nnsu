from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg2://bio_user:bio_secret_password@postgres:5432/bio_unn"

    gigachat_credentials: str = ""
    gigachat_scope: str = "GIGACHAT_API_PERS"
    gigachat_model_fast: str = "GigaChat-2"
    gigachat_model_thinking: str = "GigaChat-3-Ultra"
    gigachat_oauth_url: str = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
    gigachat_api_url: str = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
    gigachat_verify_ssl: bool = False

    rag_max_context_chars: int = 3800
    rag_top_k_paragraphs: int = 4

    materials_dir: str = "/app/materials/unn_official"
    app_env: str = "production"
    allowed_origins: str = "https://bioapp.duckdns.org,http://localhost:8080,http://localhost:5173"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
