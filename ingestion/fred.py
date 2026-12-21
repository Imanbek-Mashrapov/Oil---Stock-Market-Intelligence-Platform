"""FRED client: S&P 500, NASDAQ Composite and VIX."""

from datetime import date

import requests

from ingestion.client import get_json, to_observations
from ingestion.models import SERIES, Observation, ProviderError

_URL = "https://api.stlouisfed.org/fred/series/observations"


def fetch_prices(symbol: str, start: date, session: requests.Session) -> list[Observation]:
    """Prices from `start` on, oldest first."""
    params = {
        "series_id": SERIES[symbol].series_id,
        "file_type": "json",
        "observation_start": start.isoformat(),
        "sort_order": "asc",
    }
    body = get_json(session, _URL, params, "FRED", "FRED_API_KEY")
    try:
        values = [(row["date"], row["value"]) for row in body["observations"]]
    except (KeyError, TypeError):
        raise ProviderError("FRED sent a response in an unexpected format") from None
    return to_observations(symbol, values)
