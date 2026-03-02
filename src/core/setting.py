import os
from dotenv import load_dotenv

load_dotenv()

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # directory
    base_dir: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../")
    )
    static_dir: str = os.path.join(base_dir, "static")

    # database
    neo4j_uri: str = os.getenv("NEO4J_URI")
    neo4j_user: str = os.getenv("NEO4J_USER")
    neo4j_password: str = os.getenv("NEO4J_PASSWORD")
    database_url: str = os.getenv("DATABASE_URL")
    
    # api key
    openrouter_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    
    model_config = SettingsConfigDict(env_file=".env")


config = Settings()
os.makedirs(config.static_dir, exist_ok=True)

if config.openrouter_api_key is None:
    config.openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

if config.openai_api_key is None:
    config.openai_api_key = os.getenv("OPENAI_API_KEY")