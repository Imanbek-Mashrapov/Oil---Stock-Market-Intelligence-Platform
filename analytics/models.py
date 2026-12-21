"""Types, errors and constants shared by the Analytics Service and the app."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

import pandas as pd


@dataclass(frozen=True)
class Instrument:
    display_name: str
    outdated_limit_days: int


# Keys are symbols, in the standard order used for lists, columns and pairs.
INSTRUMENTS: dict[str, Instrument] = {
    "BRENT": Instrument("Brent", 12),
    "WTI": Instrument("WTI", 12),
    "SP500": Instrument("S&P 500", 5),
    "NASDAQ": Instrument("NASDAQ Composite", 5),
    "VIX": Instrument("VIX", 5),
}
MIN_PAIRED_RETURNS = 30
ROLLING_WINDOWS = (30, 60, 90)


@dataclass(frozen=True)
class LatestPrice:
    """Latest observation. Every value is None when status is "no_data"."""

    symbol: str
    status: Literal["current", "outdated", "no_data"]
    price: float | None
    change: float | None  # also None with only one observation
    change_pct: float | None  # also None when either price is zero or negative
    currency: str | None  # also None for indices
    unit: str | None
    observation_date: date | None
    age_days: int | None
    collected_at: datetime | None  # UTC


@dataclass(frozen=True)
class CorrelationStats:
    coefficient: float | None  # None when there is insufficient data
    insufficient_reason: Literal["too_few_pairs", "no_variation"] | None
    period_start: date | None  # first price used; None when paired_returns is 0
    period_end: date | None  # last price used; None when paired_returns is 0
    paired_returns: int
    excluded_pairs: int
    unmatched_dates: int


@dataclass(frozen=True)
class PairCorrelation:
    symbol_a: str
    symbol_b: str
    stats: CorrelationStats


@dataclass(frozen=True)
class Comparison:
    base_date: date  # rebased prices are 100 here
    end_date: date  # last shared date
    unmatched_dates: int  # across all selected instruments
    prices: pd.DataFrame  # shared dates from base_date on
    rebased: pd.DataFrame
    change_pct: dict[str, float | None]
    correlations: list[PairCorrelation]


@dataclass(frozen=True)
class RollingCorrelation:
    window: int
    values: pd.Series  # one value per window, NaN for a gap
    stats: CorrelationStats  # for the whole range


class AnalyticsError(Exception):
    """Base class for errors raised by the Analytics Service."""


class DatabaseUnavailableError(AnalyticsError):
    """The database cannot be reached or queried."""


class InsufficientDataError(AnalyticsError):
    """There are fewer usable observations than the calculation needs."""

    def __init__(self, found: int, required: int) -> None:
        super().__init__(f"Insufficient data: found {found}, required {required}")
        self.found = found
        self.required = required
