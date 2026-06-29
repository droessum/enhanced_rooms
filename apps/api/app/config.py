# PURPOSE: Sentralisert konfigurasjon via environment variables og .env-fil.
# All konfigurasjon leses herfra – aldri hardkod URLer eller stier andre steder.
#
# PSEUDOCODE:
#
# class Settings(BaseSettings):
#   Les fra .env-fil og environment variables.
#   Pydantic BaseSettings håndterer dette automatisk.

from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    debug: bool = True

    # Fillagring
    storage_backend: str = "local"
    storage_local_path: Path = Path("./jobs")

    # Redis / jobbkø
    redis_url: str = "redis://localhost:6379/0"

    # Node.js glTF-tools
    gltf_tools_path: Path = Path("./packages/gltf-tools/dist")

    # Personvern
    image_ttl_hours: int = 24
    blur_people: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
