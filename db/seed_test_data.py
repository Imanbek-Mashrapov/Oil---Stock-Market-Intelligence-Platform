"""Empty the test database and load the fixed dataset.

Usage: python -m db.seed_test_data
"""

import csv
import sys
from datetime import UTC, datetime
from pathlib import Path

import psycopg

from db.connection import SettingsError, connect, load_env, require
from ingestion.models import SERIES

_DATASET = Path(__file__).resolve().parent / "test_data" / "market_prices.csv"
_COLLECTED_AT = datetime(2025, 7, 1, 6, 0, tzinfo=UTC)


def seed() -> int:
    """Replace everything in TEST_DB_NAME with the fixed dataset. Returns the row count."""
    dbname = require("TEST_DB_NAME")
    if not dbname.endswith("_test"):
        raise SettingsError(f"TEST_DB_NAME must end in _test, but it is {dbname!r}")

    with _DATASET.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    with connect("postgres", dbname) as conn:
        conn.execute("TRUNCATE raw.market_prices, meta.pipeline_runs RESTART IDENTITY")
        with conn.cursor().copy(
            "COPY raw.market_prices"
            " (symbol, observation_date, price, currency, unit, source, collected_at) FROM STDIN"
        ) as copy:
            for row in rows:
                series = SERIES[row["symbol"]]
                copy.write_row(
                    (
                        row["symbol"],
                        row["observation_date"],
                        row["price"],
                        series.currency,
                        series.unit,
                        series.source,
                        _COLLECTED_AT,
                    )
                )
    return len(rows)


def main() -> int:
    load_env()
    try:
        count = seed()
    except (SettingsError, psycopg.Error) as exc:
        print(f"Seeding failed: {exc}", file=sys.stderr)
        return 1
    print(f"Loaded {count} rows into the test database")
    return 0


if __name__ == "__main__":
    sys.exit(main())
