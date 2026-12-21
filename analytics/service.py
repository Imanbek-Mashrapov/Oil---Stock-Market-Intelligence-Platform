"""The functions the app calls. Interface: docs/CONTRACTS.md, section 5."""

import logging
import os
from collections.abc import Iterable, Sequence
from datetime import UTC, date, datetime
from itertools import combinations, combinations_with_replacement
from typing import Any

import pandas as pd
import psycopg

from analytics.metrics import correlate, daily_returns, is_outdated, rebase, rolling_correlation
from analytics.models import (
    INSTRUMENTS,
    ROLLING_WINDOWS,
    Comparison,
    DatabaseUnavailableError,
    LatestPrice,
    PairCorrelation,
    RollingCorrelation,
)
from db.connection import SettingsError, load_env, require

logger = logging.getLogger(__name__)

_DEFAULT_PORT = "5434"  # never 5432: another PostgreSQL server may be running there
_CONNECT_TIMEOUT_SECONDS = 3

_LATEST_TWO_SQL = """
    SELECT symbol, observation_date, price, currency, unit, collected_at
    FROM (
        SELECT symbol, observation_date, price, currency, unit, collected_at,
               row_number() OVER (PARTITION BY symbol ORDER BY observation_date DESC) AS position
        FROM mart.fact_market_prices
        WHERE symbol = ANY(%(symbols)s)
    ) AS recent
    WHERE position <= 2
    ORDER BY symbol, observation_date
"""
_PRICES_SQL = """
    SELECT symbol, observation_date, price
    FROM mart.fact_market_prices
    WHERE symbol = ANY(%(symbols)s)
      AND observation_date BETWEEN %(start)s AND %(end)s
    ORDER BY symbol, observation_date
"""


def get_today() -> date:
    """APP_TODAY if it is set, otherwise the current date in UTC."""
    load_env()
    value = os.environ.get("APP_TODAY")
    if not value:
        return datetime.now(UTC).date()
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"APP_TODAY must be a date such as 2025-07-01, not {value!r}") from None


def get_latest_prices(today: date) -> list[LatestPrice]:
    """The latest observation of every instrument and its change, in standard order."""
    rows = _query(_LATEST_TWO_SQL, {"symbols": list(INSTRUMENTS)})
    return [
        _latest_price(symbol, [row[1:] for row in rows if row[0] == symbol], today)
        for symbol in INSTRUMENTS
    ]


def compare_prices(symbols: Sequence[str], start: date, end: date) -> Comparison:
    """Rebased prices on the shared dates, and the correlation of every selected pair."""
    ordered = _standard_order(symbols)
    _check_dates(start, end)
    series = _fetch_prices(ordered, start, end)

    # First, because it rejects two prices for one date with a clear error.
    correlations = _correlate_pairs(series, combinations(ordered, 2))
    prices = pd.concat(series, axis=1, join="inner")
    rebased = rebase(prices)
    all_dates = pd.concat(series, axis=1, join="outer", sort=True).index
    last_prices = prices.iloc[-1]
    return Comparison(
        base_date=rebased.index[0].date(),
        end_date=rebased.index[-1].date(),
        unmatched_dates=len(all_dates) - len(prices),
        prices=prices.loc[rebased.index],
        rebased=rebased,
        change_pct={
            symbol: float(rebased[symbol].iloc[-1]) - 100 if last_prices[symbol] > 0 else None
            for symbol in ordered
        },
        correlations=correlations,
    )


def get_correlations(start: date, end: date) -> list[PairCorrelation]:
    """The 10 pairs, plus each instrument with itself for the matrix diagonal."""
    _check_dates(start, end)
    series = _fetch_prices(list(INSTRUMENTS), start, end)
    return _correlate_pairs(series, combinations_with_replacement(INSTRUMENTS, 2))


def get_rolling_correlation(
    symbol_a: str, symbol_b: str, start: date, end: date, window: int
) -> RollingCorrelation:
    """The rolling correlation of one pair, and the details for the whole range."""
    ordered = _standard_order([symbol_a, symbol_b])
    _check_dates(start, end)
    if window not in ROLLING_WINDOWS:
        raise ValueError(f"window must be one of {ROLLING_WINDOWS}")
    series = _fetch_prices(ordered, start, end)
    pair = [series[symbol] for symbol in ordered]
    return RollingCorrelation(
        window=window,
        values=rolling_correlation(*pair, window),
        stats=correlate(*pair),
    )


def _latest_price(symbol: str, rows: list[tuple], today: date) -> LatestPrice:
    """Build the result from the last one or two observations, oldest first."""
    if not rows:
        return LatestPrice(symbol, "no_data", *[None] * 8)

    observation_date, price, currency, unit, collected_at = rows[-1]
    change = change_pct = None
    if len(rows) > 1:
        change = float(price - rows[-2][1])
        latest_return = daily_returns(_price_series(rows)).iloc[-1]
        change_pct = None if pd.isna(latest_return) else float(latest_return)

    limit = INSTRUMENTS[symbol].outdated_limit_days
    return LatestPrice(
        symbol=symbol,
        status="outdated" if is_outdated(observation_date, today, limit) else "current",
        price=float(price),
        change=change,
        change_pct=change_pct,
        currency=currency,
        unit=unit,
        observation_date=observation_date,
        age_days=(today - observation_date).days,
        collected_at=collected_at.astimezone(UTC),
    )


def _correlate_pairs(
    series: dict[str, pd.Series], pairs: Iterable[tuple[str, str]]
) -> list[PairCorrelation]:
    return [PairCorrelation(a, b, correlate(series[a], series[b])) for a, b in pairs]


def _standard_order(symbols: Sequence[str]) -> list[str]:
    unknown = set(symbols) - set(INSTRUMENTS)
    if unknown:
        raise ValueError(f"unknown symbols: {sorted(unknown)}")
    if len(set(symbols)) != len(symbols):
        raise ValueError("a symbol is repeated")
    if len(symbols) < 2:
        raise ValueError("at least two symbols are needed")
    return [symbol for symbol in INSTRUMENTS if symbol in symbols]


def _check_dates(start: date, end: date) -> None:
    if start > end:
        raise ValueError("start must be on or before end")


def _fetch_prices(symbols: list[str], start: date, end: date) -> dict[str, pd.Series]:
    """The stored prices of each symbol between two dates, both included."""
    rows = _query(_PRICES_SQL, {"symbols": symbols, "start": start, "end": end})
    return {
        symbol: _price_series([row[1:] for row in rows if row[0] == symbol]) for symbol in symbols
    }


def _price_series(rows: list[tuple]) -> pd.Series:
    """A price series from rows that start with the observation date and the price."""
    index = pd.DatetimeIndex([row[0] for row in rows], name="observation_date")
    return pd.Series([float(row[1]) for row in rows], index=index, dtype="float64")


def _query(sql: str, params: dict[str, Any]) -> list[tuple]:
    """Run one read-only query as the application role."""
    load_env()
    try:
        with psycopg.connect(
            host=require("DB_HOST"),
            port=os.environ.get("DB_PORT") or _DEFAULT_PORT,
            dbname=require("DB_NAME"),
            user="oil_app",
            password=require("DB_APP_PASSWORD"),
            connect_timeout=_CONNECT_TIMEOUT_SECONDS,
        ) as conn:
            return conn.execute(sql, params).fetchall()
    except (psycopg.Error, SettingsError) as exc:
        logger.error("Database query failed: %s: %s", type(exc).__name__, exc)
    # Raised outside the except block, so the technical error is not attached to it.
    raise DatabaseUnavailableError("Market data is temporarily unavailable")
