"""Create both databases, the roles and the tables. Safe to repeat.

Usage: python -m db.setup
"""

import sys
from pathlib import Path

import psycopg
from psycopg import sql

from db.connection import SettingsError, connect, load_env, require

_MIGRATIONS = Path(__file__).resolve().parent / "migrations"
_ROLE_PASSWORDS = {"oil_loader": "DB_LOADER_PASSWORD", "oil_app": "DB_APP_PASSWORD"}


def main() -> int:
    load_env()
    try:
        databases = [require("DB_NAME"), require("TEST_DB_NAME")]
        with connect("postgres", "postgres", autocommit=True) as conn:
            for role, variable in _ROLE_PASSWORDS.items():
                _ensure_role(conn, role, require(variable))
            for name in databases:
                _ensure_database(conn, name)
        for name in databases:
            with connect("postgres", name) as conn:
                applied = _migrate(conn)
            print(f"{name}: {', '.join(applied) if applied else 'already up to date'}")
    except (SettingsError, psycopg.Error) as exc:
        print(f"Setup failed: {exc}", file=sys.stderr)
        return 1
    return 0


def _ensure_role(conn: psycopg.Connection, role: str, password: str) -> None:
    name = sql.Identifier(role)
    if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", [role]).fetchone():
        conn.execute(sql.SQL("CREATE ROLE {}").format(name))
    # Hashed here, so the password itself never reaches the server's log.
    hashed = conn.pgconn.encrypt_password(password.encode(), role.encode(), b"scram-sha-256")
    conn.execute(
        sql.SQL("ALTER ROLE {} LOGIN PASSWORD {}").format(name, sql.Literal(hashed.decode()))
    )


def _ensure_database(conn: psycopg.Connection, dbname: str) -> None:
    name = sql.Identifier(dbname)
    if not conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", [dbname]).fetchone():
        conn.execute(sql.SQL("CREATE DATABASE {}").format(name))
    # By default every role may connect and create temporary tables.
    conn.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(name))
    conn.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO oil_loader, oil_app").format(name))


def _migrate(conn: psycopg.Connection) -> list[str]:
    """Apply the migrations that are not applied yet, all in one transaction."""
    conn.execute("CREATE SCHEMA IF NOT EXISTS meta")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS meta.schema_migrations ("
        " name TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
    )
    done = {name for (name,) in conn.execute("SELECT name FROM meta.schema_migrations")}
    pending = [path for path in sorted(_MIGRATIONS.glob("*.sql")) if path.name not in done]
    for path in pending:
        conn.execute(path.read_text(encoding="utf-8"))
        conn.execute("INSERT INTO meta.schema_migrations (name) VALUES (%s)", [path.name])
    return [path.name for path in pending]


if __name__ == "__main__":
    sys.exit(main())
