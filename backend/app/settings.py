from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./app.db"
    DEEPSEEK_API_KEY: str = ""
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_DIR: str = "./uploads"
    HF_ENDPOINT: str = "https://hf-mirror.com"
    HF_HUB_DISABLE_XET: bool = True
    RETRIEVAL_STRATEGY: Literal["dense", "hybrid"] = "hybrid"
    RETRIEVAL_CANDIDATE_K: int = 20
    RRF_K: int = 60
    QUERY_REWRITE_ENABLED: bool = False
    CHUNK_SIZE_TOKENS: int = 400
    CHUNK_OVERLAP_TOKENS: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
