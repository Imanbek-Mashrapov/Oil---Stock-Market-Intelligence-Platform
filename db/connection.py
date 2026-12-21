"""Settings from the environment, and PostgreSQL connections built from them."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"
_DEFAULT_PORT = "5434"  # never 5432: another PostgreSQL server may be running there

_PASSWORD_VARIABLES = {
    "postgres": "DB_ADMIN_PASSWORD",
    "oil_loader": "DB_LOADER_PASSWORD",
    "oil_app": "DB_APP_PASSWORD",
}


class SettingsError(Exception):
    """A setting is missing or not allowed."""


def load_env() -> None:
    """Load .env. Variables that are already set keep their value."""
    load_dotenv(_ENV_FILE, override=False)


def require(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SettingsError(f"{name} is not set. See .env.example.")
    return value


def connect(role: str, dbname: str, *, autocommit: bool = False) -> psycopg.Connection:
    return psycopg.connect(
        host=require("DB_HOST"),
        port=os.environ.get("DB_PORT") or _DEFAULT_PORT,
        dbname=dbname,
        user=role,
        password=require(_PASSWORD_VARIABLES[role]),
        connect_timeout=5,
        autocommit=autocommit,
    )
