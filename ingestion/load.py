"""Load prices from FRED and EIA into DB_NAME.

Usage: python -m ingestion.load
Exit code: 0 when every symbol succeeded, otherwise 1.
"""

import logging
import sys
import time
from datetime import date, timedelta

import psycopg
import requests

from db.connection import SettingsError, connect, load_env, require
from ingestion import eia, fred
from ingestion.client import max_retries, redact
from ingestion.models import SERIES, ProviderError
from ingestion.store import save_observations

log = logging.getLogger(__name__)

_FIRST_DATE = date(2017, 1, 1)
_LOOKBACK = timedelta(days=30)  # providers revise recent values
_FETCH = {"EIA": eia.fetch_prices, "FRED": fred.fetch_prices}


class _RedactingFormatter(logging.Formatter):
    """Second line of defense: also covers tracebacks and the logs of libraries."""

    converter = time.gmtime

    def format(self, record: logging.LogRecord) -> str:
        return redact(super().format(record))


def main() -> int:
    load_env()
    handler = logging.StreamHandler()
    handler.setFormatter(
        _RedactingFormatter("time=%(asctime)sZ level=%(levelname)s %(message)s", "%Y-%m-%dT%H:%M:%S")
    )
    logging.basicConfig(level=logging.INFO, handlers=[handler])
    try:
        max_retries()  # an invalid setting must stop the run before it starts
        with connect("oil_loader", require("DB_NAME")) as conn, requests.Session() as session:
            return 0 if run(conn, session) else 1
    except (SettingsError, psycopg.Error) as exc:
        log.error("event=run_aborted error=%r", str(exc))
        return 1


def run(conn: psycopg.Connection, session: requests.Session) -> bool:
    """Load every symbol and record the run. Returns True when all of them succeeded."""
    run_id = conn.execute(
        "INSERT INTO meta.pipeline_runs (started_at, status)"
        " VALUES (clock_timestamp(), 'running') RETURNING id"
    ).fetchone()[0]
    conn.commit()

    inserted = updated = 0
    failures = []
    for symbol, series in SERIES.items():
        try:
            start = _start_date(conn, symbol)
            conn.commit()  # no open transaction while waiting for the provider
            observations = _FETCH[series.source](symbol, start, session)
            result = save_observations(conn, observations)
            conn.commit()
        except Exception as exc:  # one symbol failing must not stop the others
            conn.rollback()
            if isinstance(exc, ProviderError):
                reason = str(exc)
                log.error("run=%s symbol=%s status=failed error=%r", run_id, symbol, reason)
            else:
                reason = type(exc).__name__
                log.exception("run=%s symbol=%s status=failed error=%r", run_id, symbol, reason)
            failures.append(f"{symbol}: {reason}")
            continue
        inserted += result.inserted
        updated += result.updated
        log.info(
            "run=%s symbol=%s status=success from=%s fetched=%s inserted=%s updated=%s",
            run_id, symbol, start, len(observations), result.inserted, result.updated,
        )

    status = "failed" if failures else "success"
    conn.execute(
        "UPDATE meta.pipeline_runs SET finished_at = clock_timestamp(), status = %s,"
        " rows_inserted = %s, rows_updated = %s, error_message = %s WHERE id = %s",
        [status, inserted, updated, redact("; ".join(failures)) or None, run_id],
    )
    conn.commit()
    log.info("run=%s status=%s inserted=%s updated=%s", run_id, status, inserted, updated)
    return not failures


def _start_date(conn: psycopg.Connection, symbol: str) -> date:
    last = conn.execute(
        "SELECT max(observation_date) FROM raw.market_prices WHERE symbol = %s", [symbol]
    ).fetchone()[0]
    return max(_FIRST_DATE, last - _LOOKBACK) if last else _FIRST_DATE


if __name__ == "__main__":
    sys.exit(main())
