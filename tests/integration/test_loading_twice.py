"""TC-14: saving the same prices twice. The steps are in docs/testing/TEST_CASES.md."""

from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from db.connection import connect
from db.seed_test_data import seed
from ingestion.models import Observation
from ingestion.store import save_observations

FIRST_TIME = datetime(2025, 7, 1, 7, 0, tzinfo=UTC)
LATER = datetime(2025, 7, 1, 8, 0, tzinfo=UTC)


@pytest.fixture
def restore_test_data(test_database):
    """Loads the fixed data again, even if the test fails halfway."""
    yield
    seed()


def test_tc14_loading_twice_creates_no_duplicates(test_database, restore_test_data):
    prices = [
        brent(date(2024, 6, 3), "80.00"),
        brent(date(2024, 6, 4), "82.00"),
        brent(date(2024, 6, 5), "77.90"),
    ]
    with connect("oil_loader", test_database) as connection:
        # Step 1: the rows before the test.
        before = stored_rows(connection)
        assert len(before) > 0

        # Step 2: save three new prices.
        result = save_observations(connection, prices)
        connection.commit()
        assert (result.inserted, result.updated) == (3, 0)
        after_first = stored_rows(connection)
        assert len(after_first) == len(before) + 3

        # Step 3: save the same prices again, collected later. Nothing changes.
        result = save_observations(connection, [replace(item, collected_at=LATER) for item in prices])
        connection.commit()
        assert (result.inserted, result.updated) == (0, 0)
        assert stored_rows(connection) == after_first

        # Step 4: one price has changed.
        prices[2] = brent(date(2024, 6, 5), "78.00", collected_at=LATER)
        result = save_observations(connection, prices)
        connection.commit()
        assert (result.inserted, result.updated) == (0, 1)
        after_change = stored_rows(connection)
        assert len(after_change) == len(before) + 3
        assert ("BRENT", date(2024, 6, 5), "EIA", Decimal("78.00"), LATER) in after_change

        # Step 5: no symbol, date and source occurs twice.
        identities = [row[:3] for row in after_change]
        assert len(identities) == len(set(identities))

    # Step 6: load the fixed data again.
    seed()
    with connect("oil_loader", test_database) as connection:
        assert stored_rows(connection) == before


def brent(day, price, collected_at=FIRST_TIME):
    return Observation("BRENT", day, Decimal(price), "USD", "barrel", "EIA", collected_at)


def stored_rows(connection):
    """(symbol, date, source, price, collection time) of every stored price."""
    return connection.execute(
        "SELECT symbol, observation_date, source, price, collected_at FROM raw.market_prices"
        " ORDER BY symbol, observation_date, source"
    ).fetchall()
