"""Types and instrument facts used by the loader."""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(frozen=True)
class Series:
    """Where a symbol comes from and how its price is measured."""

    source: str
    series_id: str
    currency: str | None
    unit: str


# One provider per symbol. FRED's oil series are EIA data and would duplicate rows.
SERIES: dict[str, Series] = {
    "BRENT": Series("EIA", "RBRTE", "USD", "barrel"),
    "WTI": Series("EIA", "RWTC", "USD", "barrel"),
    "SP500": Series("FRED", "SP500", None, "index_points"),
    "NASDAQ": Series("FRED", "NASDAQCOM", None, "index_points"),
    "VIX": Series("FRED", "VIXCLS", None, "index_points"),
}


@dataclass(frozen=True)
class Observation:
    symbol: str
    observation_date: date
    price: Decimal
    currency: str | None
    unit: str
    source: str
    collected_at: datetime


@dataclass(frozen=True)
class SaveResult:
    inserted: int
    updated: int


class ProviderError(Exception):
    """A provider could not deliver usable data. The message never contains an API key."""
