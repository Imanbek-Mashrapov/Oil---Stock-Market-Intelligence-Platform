"""EIA client: Brent and WTI spot prices."""

from datetime import date

import requests

from ingestion.client import get_json, to_observations
from ingestion.models import SERIES, Observation, ProviderError

_URL = "https://api.eia.gov/v2/petroleum/pri/spt/data/"


def fetch_prices(symbol: str, start: date, session: requests.Session) -> list[Observation]:
    """Prices from `start` on, oldest first.

    EIA sends at most 5000 rows, about 20 years of daily prices. If there were ever more,
    the next run would continue from the last stored date.
    """
    params = {
        "frequency": "daily",
        "data[0]": "value",
        "facets[series][]": SERIES[symbol].series_id,
        "start": start.isoformat(),
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "length": "5000",
    }
    body = get_json(session, _URL, params, "EIA", "EIA_API_KEY")
    try:
        values = [(row["period"], row["value"]) for row in body["response"]["data"]]
    except (KeyError, TypeError):
        raise ProviderError("EIA sent a response in an unexpected format") from None
    return to_observations(symbol, values)
