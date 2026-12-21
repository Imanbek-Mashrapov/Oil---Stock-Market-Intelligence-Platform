"""TC-13: the Analytics Service with PostgreSQL. The steps are in docs/testing/TEST_CASES.md."""

import csv
from datetime import date
from pathlib import Path

import pytest

from analytics import service

DATASET = Path(__file__).resolve().parents[2] / "db" / "test_data" / "market_prices.csv"


def test_tc13_service_returns_aligned_rows(test_database, monkeypatch):
    monkeypatch.setenv("DB_NAME", test_database)

    # Step 1: the latest observation of each instrument.
    latest = service.get_latest_prices(date(2025, 7, 1))
    assert [(item.symbol, item.observation_date, item.price) for item in latest] == [
        ("BRENT", date(2025, 6, 24), 72.08),
        ("WTI", date(2025, 6, 10), 68.66),
        ("SP500", date(2025, 6, 30), 3750.59),
        ("NASDAQ", date(2025, 6, 30), 11494.70),
        ("VIX", date(2025, 6, 30), 42.43),
    ]

    # Step 2: Part A. Both end dates are included.
    part_a = service.compare_prices(["BRENT", "SP500"], date(2024, 1, 2), date(2024, 2, 15))
    rows = rows_of(part_a.prices)
    assert len(rows) == 33
    assert rows[0] == (date(2024, 1, 2), 100, 1000)
    assert rows[-1] == (
        date(2024, 2, 15),
        pytest.approx(396.76, abs=0.01),
        pytest.approx(433.92, abs=0.01),
    )

    # Step 3: every date of Part A has both prices.
    assert part_a.unmatched_dates == 0

    # Step 4: Part B has dates with only one of the two prices.
    part_b = service.compare_prices(["BRENT", "SP500"], date(2025, 1, 2), date(2025, 7, 1))
    rows = rows_of(part_b.prices)
    assert len(rows) == 121

    # Step 5: the same rows as in the test data file, and no others.
    assert rows == shared_rows_in_file(date(2025, 1, 2), date(2025, 7, 1))
    returned_dates = {row[0] for row in rows}
    assert date(2025, 2, 17) not in returned_dates  # no S&P 500 price
    assert date(2025, 5, 5) not in returned_dates  # no Brent price

    # Step 6: the dates that were left out are counted.
    assert part_b.unmatched_dates == 7


def rows_of(prices):
    return [(day.date(), *values) for day, *values in prices.itertuples()]


def shared_rows_in_file(start, end):
    """(date, Brent, S&P 500) for each date in the file that has both prices."""
    prices = {"BRENT": {}, "SP500": {}}
    with DATASET.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            day = date.fromisoformat(row["observation_date"])
            if row["symbol"] in prices and start <= day <= end:
                prices[row["symbol"]][day] = float(row["price"])
    shared = sorted(prices["BRENT"].keys() & prices["SP500"].keys())
    return [(day, prices["BRENT"][day], prices["SP500"][day]) for day in shared]
