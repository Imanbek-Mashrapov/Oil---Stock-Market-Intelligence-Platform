"""Saving prices without duplicates."""

from collections.abc import Sequence
from dataclasses import asdict

import psycopg

from ingestion.models import Observation, SaveResult

# A row whose price is unchanged is left alone and returns nothing.
# xmax is 0 only for a row that this statement inserted.
_UPSERT = """
    INSERT INTO raw.market_prices AS stored
        (symbol, observation_date, price, currency, unit, source, collected_at)
    VALUES
        (%(symbol)s, %(observation_date)s, %(price)s, %(currency)s, %(unit)s, %(source)s,
         %(collected_at)s)
    ON CONFLICT ON CONSTRAINT uq_market_prices_symbol_date_source DO UPDATE
        SET price = EXCLUDED.price, collected_at = EXCLUDED.collected_at
        WHERE stored.price <> EXCLUDED.price
    RETURNING (xmax = 0)
"""


def save_observations(
    conn: psycopg.Connection, observations: Sequence[Observation]
) -> SaveResult:
    """Insert new prices and update changed ones. The caller commits."""
    if not observations:
        return SaveResult(inserted=0, updated=0)
    with conn.cursor() as cur:
        cur.executemany(_UPSERT, [asdict(item) for item in observations], returning=True)
        was_inserted = [row[0] for result in cur.results() for row in result]
    inserted = sum(was_inserted)
    return SaveResult(inserted=inserted, updated=len(was_inserted) - inserted)
