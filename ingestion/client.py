"""What the FRED and EIA clients share: requests with retries, parsing, and redaction."""

import logging
import os
import re
import time
from collections.abc import Iterable
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any

import requests

from db.connection import SettingsError
from ingestion.models import SERIES, Observation, ProviderError

log = logging.getLogger(__name__)

_TIMEOUT_SECONDS = (5, 30)  # connect, read
_DEFAULT_MAX_RETRIES = 3
_NETWORK_ERRORS = (
    requests.ConnectionError,
    requests.Timeout,
    requests.exceptions.ChunkedEncodingError,
)
_KEY_VARIABLES = ("FRED_API_KEY", "EIA_API_KEY")


def redact(text: str) -> str:
    """Remove API keys. Both providers take the key in the URL, so any URL contains it."""
    text = re.sub(r"(api_key(?:=|%3D))[^&\s'\"]+", r"\1***", text, flags=re.IGNORECASE)
    for name in _KEY_VARIABLES:
        key = os.environ.get(name)
        if key:
            text = text.replace(key, "***")
    return text


def max_retries() -> int:
    """LOADER_MAX_RETRIES: how often a failed request is repeated. 0 means never."""
    value = os.environ.get("LOADER_MAX_RETRIES") or str(_DEFAULT_MAX_RETRIES)
    if not (value.isascii() and value.isdigit()):
        raise SettingsError(
            f"LOADER_MAX_RETRIES must be a whole number of 0 or more, but it is {value!r}"
        )
    return int(value)


def get_json(
    session: requests.Session, url: str, params: dict[str, str], provider: str, key_variable: str
) -> Any:
    """GET with the API key added. Retries network errors, 429 and 5xx, then raises ProviderError.

    Messages are built from the status code or the error type only: the text of a
    `requests` exception contains the URL, and with it the key.
    """
    api_key = os.environ.get(key_variable)
    if not api_key:
        raise ProviderError(f"{key_variable} is not set")

    retries = max_retries()
    attempt = 0
    while True:
        can_retry = attempt < retries
        try:
            response = session.get(
                url, params={**params, "api_key": api_key}, timeout=_TIMEOUT_SECONDS
            )
        except _NETWORK_ERRORS as exc:
            problem = type(exc).__name__
        except requests.RequestException as exc:
            problem = type(exc).__name__
            can_retry = False
        else:
            if response.status_code == 200:
                break
            problem = f"HTTP {response.status_code}"
            if response.status_code != 429 and response.status_code < 500:
                can_retry = False

        if not can_retry:
            raise ProviderError(f"{provider} request failed: {problem}")
        pause = 2**attempt  # 1, 2, 4 seconds
        attempt += 1
        log.warning("provider=%s problem=%r retry_in_seconds=%s", provider, problem, pause)
        time.sleep(pause)

    try:
        return response.json()
    except ValueError:
        pass
    raise ProviderError(f"{provider} sent a response that is not JSON")


def to_observations(
    symbol: str, values: Iterable[tuple[str, str | float | None]]
) -> list[Observation]:
    """Build observations from (date, price) pairs. Skips missing prices."""
    series = SERIES[symbol]
    collected_at = datetime.now(UTC)
    observations = []
    for day, value in values:
        if value is None or value == ".":  # "." is how FRED marks a missing value
            continue
        try:
            price = Decimal(str(value))
            observation_date = date.fromisoformat(day)
        except (InvalidOperation, TypeError, ValueError):
            price = None
        if price is None or not price.is_finite():
            raise ProviderError(f"{series.source} sent an invalid row: {day!r}, {value!r}")
        observations.append(
            Observation(
                symbol=symbol,
                observation_date=observation_date,
                price=price,
                currency=series.currency,
                unit=series.unit,
                source=series.source,
                collected_at=collected_at,
            )
        )
    return observations
