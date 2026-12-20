from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str =
    "postgresql+psycopg://recipe_user:recipe_password@db:5432/recipe_db"
    cors_origins: list[str] = ["http://localhost:4200"]
    enable_dev_endpoints: bool = True
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    
@lru_cache
def get_settings() -> Settings:
    return Settings()