from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from apps.core.config import get_settings


def configure_logging() -> None:
    settings = get_settings()
    logger.remove()

    log_path = Path(settings.LOGFILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    logger.add(
        sink=sys.stderr,
        level=settings.LOG_LEVEL.upper(),
        colorize=True,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    )
    logger.add(
        str(log_path),
        level=settings.LOG_LEVEL.upper(),
        encoding="utf-8",
        enqueue=False,
        rotation="10 MB",
        retention=5,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
    )


def get_logger(name: str | None = None):
    return logger.bind(module=name) if name else logger
