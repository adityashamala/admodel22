"""Application configuration."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    try:
        for raw in path.read_text(encoding="utf-8-sig").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and not os.environ.get(key):
                os.environ[key] = value
    except Exception:
        pass


try:
    from dotenv import load_dotenv
except Exception:  # python-dotenv may not be installed in some environments
    load_dotenv = None


def _load_dotenv() -> None:
    env_path = BASE_DIR / ".env"
    if load_dotenv:
        load_dotenv(env_path)
    _load_env_file(env_path)


_load_dotenv()


def _get_secret(name: str, default: str = "") -> str:
    # Prefer environment, then .env reload (handles edits after startup), then Streamlit secrets, then default.
    val = os.getenv(name)
    if val:
        return val
    _load_dotenv()
    val = os.getenv(name)
    if val:
        return val
    try:
        import streamlit as st  # type: ignore

        if hasattr(st, "secrets") and name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    return default


class Settings:
    @property
    def nvidia_api_key(self) -> str:
        return _get_secret("NVIDIA_API_KEY", "").strip().strip('"').strip("'")

    @property
    def nvidia_base_url(self) -> str:
        return _get_secret("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").strip().rstrip("/")

    @property
    def nvidia_model(self) -> str:
        return _get_secret("NVIDIA_MODEL", "nvidia/nemotron-3.5-bolt-e4b").strip()

    @property
    def db_path(self) -> Path:
        raw = _get_secret("NEXBANK_DB_PATH", "database/nexbank.db").strip().strip('"').strip("'")
        p = Path(raw)
        return p if p.is_absolute() else BASE_DIR / p

    @property
    def app_name(self) -> str:
        return "NEXBANK AI"

    @property
    def demo_user(self) -> str:
        return "Alex Morgan"

    @property
    def demo_account(self) -> str:
        return "NEXBANK Checking •••• 4821"

    @property
    def starting_balance(self) -> float:
        return 18450.75

    @property
    def currency(self) -> str:
        return "USD"

    @property
    def request_timeout(self) -> int:
        return 30


settings = Settings()
