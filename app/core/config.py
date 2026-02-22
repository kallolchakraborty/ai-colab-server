"""Configuration module for the AI Collab Server.

This module uses Pydantic Settings to load configuration variables
dynamically from the environment or a .env file.
"""

from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """Application settings, mapping to environment variables."""
    app_name: str = "AI Collab Server"
    description: str = "Collaboration server for resolving local-first semantic DAGs."
    version: str = "1.0.0"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8002
    
    # Storage Configuration
    storage_base_dir: str = "storage"
    database_url: Optional[str] = None
    
    @property
    def get_database_url(self) -> str:
        """Returns the dynamic database connection URL."""
        if self.database_url:
            return self.database_url
        return f"sqlite:///./{self.storage_base_dir}/metadata/collab.db"

    class Config:
        """Pydantic config behavior."""
        env_file = ".env"

settings = Settings()
