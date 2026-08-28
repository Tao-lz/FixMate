from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./app.db"
    DEEPSEEK_API_KEY: str = ""
    JWT_SECRET_KEY: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    UPLOAD_DIR: str = "./uploads"
    HF_ENDPOINT: str = "https://hf-mirror.com"
    HF_HUB_DISABLE_XET: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
