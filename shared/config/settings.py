from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_ENV_FILE = _PROJECT_ROOT / ".env"


@dataclass(frozen=True)
class AppSettings:
    """Deployment configuration loaded from environment / .env file."""

    db_host: str
    db_port: int
    db_service: str
    log_level: str
    log_dir: Path
    reconnect_interval_seconds: int

    @property
    def dsn(self) -> str:
        return f"{self.db_host}:{self.db_port}/{self.db_service}"


def _load_env() -> None:
    if _ENV_FILE.is_file():
        load_dotenv(_ENV_FILE)
    else:
        load_dotenv()


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    _load_env()
    log_dir = Path(os.getenv("LOG_DIR", "logs"))
    if not log_dir.is_absolute():
        log_dir = _PROJECT_ROOT / log_dir

    return AppSettings(
        db_host=os.getenv("DB_HOST", "localhost"),
        db_port=int(os.getenv("DB_PORT", "1521")),
        db_service=os.getenv("DB_SERVICE", "ORCLPDB1"),
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
        log_dir=log_dir,
        reconnect_interval_seconds=int(os.getenv("RECONNECT_INTERVAL_SECONDS", "5")),
    )
