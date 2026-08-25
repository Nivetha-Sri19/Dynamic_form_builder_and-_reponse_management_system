import json
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Dynamic Form Builder & Response Management System"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./formbuilder.db"
    SECRET_KEY: str = "local-development-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    BACKEND_CORS_ORIGINS: str = '["http://localhost:5173","http://127.0.0.1:5173"]'
    UPLOAD_DIR: str = "./uploads"
    FIRST_ADMIN_EMAIL: str = "admin@formbuilder.com"
    FIRST_ADMIN_PASSWORD: str = "Admin@12345"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

    @property
    def cors_origins(self) -> List[str]:
        try:
            return json.loads(self.BACKEND_CORS_ORIGINS)
        except Exception:
            return ["http://localhost:5173"]


settings = Settings()
