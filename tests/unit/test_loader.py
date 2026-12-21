"""TC-15: missing values and provider errors are handled, and API keys never leak.

The responses in responses/ have the format the providers really send. The S&P 500
values are made up, because that data may not be republished.
"""

import json
import logging
from datetime import UTC, date
from decimal import Decimal
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
import requests

from ingestion import client, eia, fred, load
from ingestion.models import ProviderError

RESPONSES = Path(__file__).parent / "responses"
START = date(2020, 4, 17)
KEY = "test-key-123"
PROVIDERS = [
    pytest.param(fred.fetch_prices, "SP500", "fred_sp500.json", id="FRED"),
    pytest.param(eia.fetch_prices, "WTI", "eia_rwtc.json", id="EIA"),
]


class RecordedAdapter(requests.adapters.BaseAdapter):
    """Answers each request with the next recorded response instead of the network."""

    def __init__(self, replies):
        super().__init__()
        self.replies = list(replies)
        self.urls = []

    def send(self, request, **kwargs):
        self.urls.append(request.url)
        assert kwargs["timeout"], "every request needs a timeout"
        reply = self.replies.pop(0)
        if isinstance(reply, type):  # real network errors have the URL in their text
            raise reply(f"failed for url: {request.url}", request=request)
        status, body = reply
        response = requests.Response()
        response.status_code = status
        response._content = body.encode()
        response.url = request.url
        response.request = request
        return response

    def close(self):
        pass


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    monkeypatch.setenv("FRED_API_KEY", KEY)
    monkeypatch.setenv("EIA_API_KEY", KEY)
    monkeypatch.delenv("LOADER_MAX_RETRIES", raising=False)


@pytest.fixture(autouse=True)
def pauses(monkeypatch):
    """Records the pauses between attempts without waiting."""
    taken = []
    monkeypatch.setattr(client.time, "sleep", taken.append)
    return taken


def recorded(*replies):
    session = requests.Session()
    adapter = RecordedAdapter(replies)
    session.mount("https://", adapter)
    return session, adapter


def ok(filename):
    return 200, (RESPONSES / filename).read_text(encoding="utf-8")


def test_tc15_fred_missing_value_is_skipped():
    session, _ = recorded(ok("fred_sp500.json"))
    result = fred.fetch_prices("SP500", date(2025, 1, 2), session)
    assert [(o.observation_date, o.price) for o in result] == [
        (date(2025, 1, 2), Decimal("4100.50")),
        (date(2025, 1, 6), Decimal("4120.25")),
    ]
    assert {(o.symbol, o.currency, o.unit, o.source) for o in result} == {
        ("SP500", None, "index_points", "FRED")
    }


def test_tc15_eia_text_price_becomes_a_number_and_may_be_negative():
    session, _ = recorded(ok("eia_rwtc.json"))
    result = eia.fetch_prices("WTI", START, session)
    assert [o.price for o in result] == [
        Decimal("18.31"), Decimal("-36.98"), Decimal("8.91"), Decimal("13.64")
    ]
    assert all(isinstance(o.price, Decimal) for o in result)
    assert result[1].observation_date == date(2020, 4, 20)
    assert {(o.symbol, o.currency, o.unit, o.source) for o in result} == {
        ("WTI", "USD", "barrel", "EIA")
    }
    assert result[0].collected_at.tzinfo is UTC


@pytest.mark.parametrize(
    ("fetch", "symbol", "body"),
    [
        (
            fred.fetch_prices,
            "VIX",
            {"observations": [
                {"date": "2025-01-02", "value": "82.00"}, {"date": "2025-01-03", "value": None}
            ]},
        ),
        (
            eia.fetch_prices,
            "BRENT",
            {"response": {"data": [
                {"period": "2025-01-02", "value": "82.00"}, {"period": "2025-01-03", "value": None}
            ]}},
        ),
    ],
    ids=["FRED", "EIA"],
)
def test_tc15_null_value_is_skipped(fetch, symbol, body):
    session, _ = recorded((200, json.dumps(body)))
    result = fetch(symbol, START, session)
    assert [(o.observation_date, o.price) for o in result] == [(date(2025, 1, 2), Decimal("82.00"))]


def test_tc15_requests_ask_for_the_right_series_and_start_date():
    session, adapter = recorded(ok("fred_sp500.json"), ok("eia_rwtc.json"))
    fred.fetch_prices("NASDAQ", START, session)
    eia.fetch_prices("BRENT", START, session)
    fred_query, eia_query = (parse_qs(urlsplit(url).query) for url in adapter.urls)
    assert fred_query["series_id"] == ["NASDAQCOM"]
    assert fred_query["observation_start"] == ["2020-04-17"]
    assert eia_query["facets[series][]"] == ["RBRTE"]
    assert eia_query["start"] == ["2020-04-17"]


@pytest.mark.parametrize(("fetch", "symbol", "filename"), PROVIDERS)
@pytest.mark.parametrize(
    "problem",
    [(429, ""), (500, ""), (503, ""), requests.ConnectionError, requests.Timeout],
    ids=["429", "500", "503", "connection", "timeout"],
)
class TestRetries:
    def test_tc15_recovers(self, fetch, symbol, filename, problem, pauses, caplog):
        session, adapter = recorded(problem, ok(filename))
        with caplog.at_level(logging.DEBUG):
            assert fetch(symbol, START, session)
        assert len(adapter.urls) == 2
        assert len(pauses) == 1
        assert "retry_in_seconds" in caplog.text
        assert_no_key(caplog.text)

    def test_tc15_gives_up_after_three_retries_with_growing_pauses(
        self, fetch, symbol, filename, problem, pauses, caplog
    ):
        session, adapter = recorded(*[problem] * 10)
        with caplog.at_level(logging.DEBUG), pytest.raises(ProviderError) as error:
            fetch(symbol, START, session)
        assert len(adapter.urls) == 4
        assert pauses == sorted(set(pauses)) and len(pauses) == 3
        assert_no_key(str(error.value), caplog.text)
        # A chained `requests` exception would put the URL into the traceback.
        assert error.value.__cause__ is None and error.value.__context__ is None


@pytest.mark.parametrize(("setting", "requests_made"), [("0", 1), ("1", 2), ("5", 6), ("", 4)])
def test_tc15_number_of_retries_can_be_set(setting, requests_made, monkeypatch):
    monkeypatch.setenv("LOADER_MAX_RETRIES", setting)
    session, adapter = recorded(*[(503, "")] * 10)
    with pytest.raises(ProviderError):
        eia.fetch_prices("WTI", START, session)
    assert len(adapter.urls) == requests_made


@pytest.mark.parametrize("setting", ["-1", "2.5", "many", " "])
def test_tc15_invalid_number_of_retries_stops_the_loader(setting, monkeypatch, caplog):
    monkeypatch.setenv("LOADER_MAX_RETRIES", setting)
    monkeypatch.setattr(load, "load_env", lambda: None)
    monkeypatch.setattr(load, "connect", lambda *args: pytest.fail("the run was started"))
    assert load.main() == 1
    assert "LOADER_MAX_RETRIES" in caplog.text


@pytest.mark.parametrize("status", [400, 401, 403, 404])
@pytest.mark.parametrize(("fetch", "symbol", "filename"), PROVIDERS)
def test_tc15_other_4xx_is_not_retried(fetch, symbol, filename, status, pauses):
    session, adapter = recorded((status, '{"error": "bad request"}'))
    with pytest.raises(ProviderError, match=str(status)) as error:
        fetch(symbol, START, session)
    assert len(adapter.urls) == 1
    assert pauses == []
    assert_no_key(str(error.value))


@pytest.mark.parametrize(
    "body",
    [
        "<html>maintenance</html>",
        "{}",
        "[]",
        '{"observations": [{"date": "2025-07-03", "value": "abc"}],'
        ' "response": {"data": [{"period": "2025-07-03", "value": "abc"}]}}',
        '{"observations": [{"date": "2025-07-03", "value": "NaN"}],'
        ' "response": {"data": [{"period": "2025-07-03", "value": "NaN"}]}}',
        '{"observations": [{"date": "not a date", "value": "1"}],'
        ' "response": {"data": [{"period": "not a date", "value": "1"}]}}',
    ],
    ids=["html", "empty", "list", "text price", "NaN", "bad date"],
)
@pytest.mark.parametrize(("fetch", "symbol", "filename"), PROVIDERS)
def test_tc15_unusable_response_is_a_provider_error(fetch, symbol, filename, body):
    session, _ = recorded((200, body))
    with pytest.raises(ProviderError):
        fetch(symbol, START, session)


@pytest.mark.parametrize(
    ("fetch", "symbol", "variable"),
    [(fred.fetch_prices, "VIX", "FRED_API_KEY"), (eia.fetch_prices, "WTI", "EIA_API_KEY")],
)
def test_tc15_missing_key_is_reported_by_name(fetch, symbol, variable, monkeypatch):
    monkeypatch.delenv(variable)
    session, adapter = recorded()
    with pytest.raises(ProviderError, match=variable):
        fetch(symbol, START, session)
    assert adapter.urls == []


def test_tc15_log_output_hides_keys_even_in_a_traceback():
    try:
        raise requests.ConnectionError(f"https://x.test/?api_key={KEY}&length=5")
    except requests.ConnectionError as exc:
        record = logging.LogRecord(
            "x", logging.ERROR, "x", 1, "key is %s", (KEY,),
            (type(exc), exc, exc.__traceback__),
        )
    text = load._RedactingFormatter().format(record)
    assert_no_key(text)
    assert "api_key=***&length=5" in text


def assert_no_key(*texts):
    for text in texts:
        assert KEY not in text
