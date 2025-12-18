import os
import secrets
from datetime import timedelta
from typing import Literal
from pathlib import Path

from functools import lru_cache
from pydantic_settings import BaseSettings
import pathlib

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ROOT_PATH: Path = pathlib.Path(os.path.abspath(__file__))
    # 60 minutes * 24 hours * 8 days = 8 days
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8
    FRONTEND_HOST: str = "http://localhost:5173"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"

    JWT_TOKEN_LOCATION: list = ["headers", "cookies"]
    JWT_ACCESS_TOKEN_EXPIRES: timedelta = timedelta(days=7)
    JWT_ALGORITHM: str = "HS256"

    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379

    LOG_LEVEL: str = "DEBUG"
    LOGFILE: str = "logs/log.log"

    # SQLALCHEMY_ECHO = True
    SQLALCHEMY_DATABASE_URI: str = (
        "sqlite:///simple_admin_fastapi.cache.db"
        # "mysql+pymysql://root:123456@127.0.0.1:3306/simple_admin_fastapi"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False

    OSS_URL: str = "/"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    return settings