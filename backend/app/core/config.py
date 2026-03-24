"""
NAS Movie Agent - Application Configuration
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "NAS Movie Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, env="DEBUG")

    # Server
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8080, env="PORT")

    # Security
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = Field(
        default="postgresql://postgres:postgres@db:5432/movieagent",
        env="DATABASE_URL"
    )

    # Redis
    REDIS_URL: str = Field(default="redis://redis:6379/0", env="REDIS_URL")

    # AI Models
    AI_DEPLOYMENT_MODE: str = Field(default="hybrid", env="AI_DEPLOYMENT_MODE")  # local/cloud/hybrid
    LOCAL_MODEL_PATH: Optional[str] = Field(default=None, env="LOCAL_MODEL_PATH")

    # Cloud AI Providers
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    OPENROUTER_API_KEY: Optional[str] = Field(default=None, env="OPENROUTER_API_KEY")

    # Media Library
    MOVIE_PATHS: List[str] = Field(default=["/movies"], env="MOVIE_PATHS")
    TV_PATHS: List[str] = Field(default=["/tv"], env="TV_PATHS")

    # Media Servers
    JELLYFIN_URL: Optional[str] = Field(default=None, env="JELLYFIN_URL")
    JELLYFIN_API_KEY: Optional[str] = Field(default=None, env="JELLYFIN_API_KEY")

    PLEX_URL: Optional[str] = Field(default=None, env="PLEX_URL")
    PLEX_TOKEN: Optional[str] = Field(default=None, env="PLEX_TOKEN")

    # Download Clients
    QBITTORRENT_URL: Optional[str] = Field(default=None, env="QBITTORRENT_URL")
    QBITTORRENT_USERNAME: Optional[str] = Field(default=None, env="QBITTORRENT_USERNAME")
    QBITTORRENT_PASSWORD: Optional[str] = Field(default=None, env="QBITTORRENT_PASSWORD")

    TRANSMISSION_URL: Optional[str] = Field(default=None, env="TRANSMISSION_URL")
    TRANSMISSION_USERNAME: Optional[str] = Field(default=None, env="TRANSMISSION_USERNAME")
    TRANSMISSION_PASSWORD: Optional[str] = Field(default=None, env="TRANSMISSION_PASSWORD")

    # Indexers
    JACKETT_URL: Optional[str] = Field(default=None, env="JACKETT_URL")
    JACKETT_API_KEY: Optional[str] = Field(default=None, env="JACKETT_API_KEY")

    PROWLARR_URL: Optional[str] = Field(default=None, env="PROWLARR_URL")
    PROWLARR_API_KEY: Optional[str] = Field(default=None, env="PROWLARR_API_KEY")

    # TMDB
    TMDB_API_KEY: Optional[str] = Field(default=None, env="TMDB_API_KEY")
    TMDB_LANGUAGE: str = Field(default="zh-CN", env="TMDB_LANGUAGE")

    # Notifications
    BARK_URL: Optional[str] = Field(default=None, env="BARK_URL")
    GOTIFY_URL: Optional[str] = Field(default=None, env="GOTIFY_URL")
    GOTIFY_TOKEN: Optional[str] = Field(default=None, env="GOTIFY_TOKEN")

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
