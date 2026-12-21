"""Number, date and message texts. Formats: docs/METRICS.md, section 1."""

from collections.abc import Iterable
from datetime import UTC, date, datetime

import pandas as pd

from analytics.models import INSTRUMENTS, MIN_PAIRED_RETURNS, CorrelationStats, LatestPrice, PairCorrelation

NOT_AVAILABLE = "n/a"


def display_name(symbol: str) -> str:
    return INSTRUMENTS[symbol].display_name


def join_names(symbols: Iterable[str]) -> str:
    """"Brent and S&P 500", or "Brent, WTI and VIX"."""
    *first, last = [display_name(symbol) for symbol in symbols]
    return f"{', '.join(first)} and {last}" if first else last


def number(value: float) -> str:
    return f"{value:z,.2f}"


def signed_number(value: float) -> str:
    text = f"{value:+z,.2f}"
    return "0.00" if text == "+0.00" else text


def percent(value: float | None) -> str:
    return NOT_AVAILABLE if value is None else f"{signed_number(value)}%"


def coefficient(value: float | None) -> str:
    return NOT_AVAILABLE if value is None or pd.isna(value) else number(value)


def unit_text(currency: str | None, unit: str) -> str:
    name = unit.replace("_", " ")
    return f"{currency} per {name}" if currency else name


def change_text(change: float | None, change_pct: float | None) -> str:
    return NOT_AVAILABLE if change is None else f"{signed_number(change)} ({percent(change_pct)})"


def date_text(day: date) -> str:
    return f"{day:%Y-%m-%d}"


def time_text(moment: datetime) -> str:
    return f"{moment.astimezone(UTC):%Y-%m-%d %H:%M} UTC"


def status_text(latest: LatestPrice) -> str:
    if latest.status == "no_data":
        return "No data available"
    if latest.status == "outdated":
        limit = INSTRUMENTS[latest.symbol].outdated_limit_days
        return f"Outdated: {latest.age_days} days old, limit {limit} days"
    return "Current"


def details_line(stats: CorrelationStats) -> str:
    return (
        f"Period: {period(stats)}. Paired returns: {stats.paired_returns}. "
        f"Excluded pairs: {stats.excluded_pairs}. Unmatched dates: {stats.unmatched_dates}."
    )


def period(stats: CorrelationStats) -> str:
    if stats.period_start is None or stats.period_end is None:
        return "none"
    return f"{date_text(stats.period_start)} to {date_text(stats.period_end)}"


def insufficient_text(pair: PairCorrelation) -> str:
    names = f"{display_name(pair.symbol_a)} and {display_name(pair.symbol_b)}"
    if pair.stats.insufficient_reason == "no_variation":
        return f"Insufficient data for {names}: the returns do not vary."
    return (
        f"Insufficient data for {names}: {pair.stats.paired_returns} paired returns, "
        f"at least {MIN_PAIRED_RETURNS} needed."
    )
