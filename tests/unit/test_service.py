"""Unit tests of the Analytics Service. No test here uses a database.

`stored` replaces the query function with rows in memory, so the SQL itself is
not tested here. Expected values come from docs/METRICS.md.
"""

import logging
import socket
import time
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal

import psycopg
import pytest

from analytics import service
from analytics.models import INSTRUMENTS, DatabaseUnavailableError, InsufficientDataError

START, END = date(2020, 1, 1), date(2024, 12, 31)
COLLECTED_AT = datetime(2025, 7, 1, 11, 0, tzinfo=timezone(timedelta(hours=5)))
PASSWORD = "not-a-real-password"


@pytest.fixture(autouse=True)
def settings(monkeypatch):
    """Known settings, and no reading of the real .env file."""
    monkeypatch.setattr(service, "load_env", lambda: None)
    monkeypatch.delenv("APP_TODAY", raising=False)
    monkeypatch.setenv("DB_HOST", "127.0.0.1")
    monkeypatch.setenv("DB_PORT", "1")
    monkeypatch.setenv("DB_NAME", "oil_stock_test")
    monkeypatch.setenv("DB_APP_PASSWORD", PASSWORD)


@pytest.fixture
def stored(monkeypatch):
    """Makes the service see the given prices: {symbol: {date: price}}."""

    def store(prices: dict[str, dict[str, str]]) -> None:
        rows = [
            (symbol, date.fromisoformat(day), Decimal(price))
            for symbol, by_date in prices.items()
            for day, price in sorted(by_date.items())
        ]

        def query(sql, params):
            if "start" in params:
                return [
                    row
                    for row in rows
                    if row[0] in params["symbols"] and params["start"] <= row[1] <= params["end"]
                ]
            latest = [row for symbol in prices for row in [r for r in rows if r[0] == symbol][-2:]]
            return [
                (*row, "USD", "barrel", COLLECTED_AT)
                if row[0] in ("BRENT", "WTI")
                else (*row, None, "index_points", COLLECTED_AT)
                for row in latest
            ]

        monkeypatch.setattr(service, "_query", query)

    return store


def by_day(*prices: str) -> dict[str, str]:
    """Prices on consecutive days from 2024-01-01."""
    first = date(2024, 1, 1)
    return {str(first + timedelta(days=n)): price for n, price in enumerate(prices)}


# get_today


def test_today_is_app_today_when_set(monkeypatch):
    monkeypatch.setenv("APP_TODAY", "2025-07-01")
    assert service.get_today() == date(2025, 7, 1)


@pytest.mark.parametrize("value", [None, ""])
def test_today_is_the_utc_date_otherwise(monkeypatch, value):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            # 20:30 UTC, which is already the next day five hours further east.
            return datetime(2025, 7, 2, 1, 30, tzinfo=COLLECTED_AT.tzinfo).astimezone(tz)

    monkeypatch.setattr(service, "datetime", Clock)
    if value is not None:
        monkeypatch.setenv("APP_TODAY", value)
    assert service.get_today() == date(2025, 7, 1)


@pytest.mark.parametrize("value", ["tomorrow", "2025-02-30", "01.07.2025"])
def test_invalid_app_today_is_an_error(monkeypatch, value):
    monkeypatch.setenv("APP_TODAY", value)
    with pytest.raises(ValueError, match="APP_TODAY"):
        service.get_today()


# get_latest_prices: METRICS.md, sections 3 and 9


@pytest.mark.parametrize(
    ("symbol", "previous", "latest", "change", "change_pct"),
    [
        ("BRENT", "82.00", "77.90", -4.10, -5.0),
        ("VIX", "16.00", "18.00", 2.0, 12.5),
        ("WTI", "18.00", "-36.98", -54.98, None),
        ("WTI", "-36.98", "9.00", 45.98, None),
    ],
)
def test_latest_price_and_change_example_3(stored, symbol, previous, latest, change, change_pct):
    stored({symbol: by_day("50.00", previous, latest)})
    item = next(p for p in service.get_latest_prices(date(2024, 1, 4)) if p.symbol == symbol)
    assert item.price == float(latest)
    assert item.change == pytest.approx(change)
    assert item.change_pct == (None if change_pct is None else pytest.approx(change_pct))


def test_latest_price_carries_the_stored_details(stored):
    stored({"BRENT": by_day("82.00", "77.90"), "VIX": by_day("16.00", "18.00")})
    brent, _, _, _, vix = service.get_latest_prices(date(2024, 1, 4))
    assert (brent.status, brent.observation_date, brent.age_days) == (
        "current",
        date(2024, 1, 2),
        2,
    )
    assert (brent.currency, brent.unit) == ("USD", "barrel")
    assert (vix.currency, vix.unit) == (None, "index_points")
    assert brent.collected_at == datetime(2025, 7, 1, 6, 0, tzinfo=UTC)
    assert brent.collected_at.utcoffset() == timedelta(0)


def test_one_observation_has_no_change(stored):
    stored({"SP500": by_day("4000.00")})
    item = service.get_latest_prices(date(2024, 1, 4))[2]
    assert (item.price, item.change, item.change_pct) == (4000.0, None, None)


def test_extra_instrument_without_prices_is_no_data(stored):
    stored({"BRENT": by_day("82.00", "77.90")})
    items = service.get_latest_prices(date(2024, 1, 4))
    assert [item.symbol for item in items] == ["BRENT", "WTI", "SP500", "NASDAQ", "VIX"]
    assert [item.status for item in items] == ["current"] + ["no_data"] * 4
    for item in items[1:]:
        values = vars(item).copy()
        assert (values.pop("symbol"), values.pop("status")) == (item.symbol, "no_data")
        assert set(values.values()) == {None}


@pytest.mark.parametrize(
    ("symbol", "observed", "age", "status"),
    [
        ("SP500", "2026-12-16", 5, "current"),
        ("SP500", "2026-12-15", 6, "outdated"),
        ("BRENT", "2026-12-09", 12, "current"),
        ("BRENT", "2026-12-08", 13, "outdated"),
    ],
)
def test_latest_price_status_example_9(stored, symbol, observed, age, status):
    stored({symbol: {observed: "80.00"}})
    items = service.get_latest_prices(date(2026, 12, 21))
    item = next(p for p in items if p.symbol == symbol)
    assert (item.age_days, item.status) == (age, status)


# compare_prices: METRICS.md, sections 4, 5 and 8


def test_comparison_example_4a_in_standard_order(stored):
    stored({"BRENT": by_day("80", "84", "76"), "SP500": by_day("4000", "4040", "4100")})
    result = service.compare_prices(["SP500", "BRENT"], START, END)
    assert list(result.prices.columns) == list(result.rebased.columns) == ["BRENT", "SP500"]
    assert result.prices["BRENT"].tolist() == [80, 84, 76]
    assert result.rebased["SP500"].tolist() == pytest.approx([100, 101, 102.5])
    assert result.change_pct == {"BRENT": pytest.approx(-5.0), "SP500": pytest.approx(2.5)}
    assert (result.base_date, result.end_date) == (date(2024, 1, 1), date(2024, 1, 3))
    assert result.unmatched_dates == 0
    assert result.prices.index.name == "observation_date"
    assert (result.prices.dtypes == "float64").all()


def test_comparison_moves_the_base_date_example_4b(stored):
    stored(
        {
            "WTI": {"2020-04-20": "-36.98", "2020-04-21": "9.00", "2020-04-22": "13.50"},
            "SP500": {"2020-04-20": "2750", "2020-04-21": "2700", "2020-04-22": "2754"},
        }
    )
    result = service.compare_prices(["WTI", "SP500"], START, END)
    assert (result.base_date, result.end_date) == (date(2020, 4, 21), date(2020, 4, 22))
    assert result.prices.index.equals(result.rebased.index)
    assert result.unmatched_dates == 0  # 2020-04-20 is shared, although it is not drawn
    assert result.change_pct == {"WTI": pytest.approx(50.0), "SP500": pytest.approx(2.0)}


@pytest.mark.parametrize("last", ["-36.98", "0"])
def test_change_over_the_period_needs_a_positive_last_price(stored, last):
    stored({"WTI": by_day("18.00", last), "SP500": by_day("2800", "2750")})
    change = service.compare_prices(["WTI", "SP500"], START, END).change_pct
    assert change["WTI"] is None
    assert change["SP500"] == pytest.approx(-1.7857, abs=0.0001)


def test_unmatched_dates_across_all_instruments_example_6(stored):
    """Dates 2 and 3 of the section 6 example are each missing for one instrument."""
    brent, wti, sp500 = (by_day("10", "11", "12", "13", "14") for _ in range(3))
    del wti["2024-01-03"], sp500["2024-01-02"]
    stored({"BRENT": brent, "WTI": wti, "SP500": sp500})

    result = service.compare_prices(["BRENT", "WTI", "SP500"], START, END)

    assert result.unmatched_dates == 2
    assert [d.day for d in result.prices.index] == [1, 4, 5]
    pairs = [(p.symbol_a, p.symbol_b, p.stats) for p in result.correlations]
    assert [(a, b, s.paired_returns, s.unmatched_dates) for a, b, s in pairs] == [
        ("BRENT", "WTI", 3, 1),
        ("BRENT", "SP500", 3, 1),
        ("WTI", "SP500", 2, 2),
    ]


def test_comparison_uses_only_prices_inside_the_range(stored):
    prices = by_day("80", "84", "76", "90")
    stored({"BRENT": prices, "SP500": prices})
    result = service.compare_prices(["BRENT", "SP500"], date(2024, 1, 2), date(2024, 1, 3))
    assert (result.base_date, result.end_date) == (date(2024, 1, 2), date(2024, 1, 3))


@pytest.mark.parametrize(
    ("brent", "sp500", "found"),
    [({}, {}, 0), (by_day("80", "81"), {}, 0), (by_day("80"), by_day("4000"), 1)],
)
def test_comparison_needs_two_shared_dates(stored, brent, sp500, found):
    stored({"BRENT": brent, "SP500": sp500})
    with pytest.raises(InsufficientDataError) as error:
        service.compare_prices(["BRENT", "SP500"], START, END)
    assert (error.value.found, error.value.required) == (found, 2)


# get_correlations and get_rolling_correlation


def cycle(first: str, factors: tuple[str, ...]) -> dict[str, str]:
    """33 prices from a repeated cycle of four returns: METRICS.md, section 5, Example B."""
    prices = [Decimal(first)]
    for factor in factors * 8:
        prices.append(prices[-1] * Decimal(factor))
    return by_day(*(str(round(price, 6)) for price in prices))


@pytest.fixture
def example_5b(stored):
    stored(
        {
            "BRENT": cycle("100", ("1.1", "0.9", "1.2", "1")),
            "SP500": cycle("1000", ("1.3", "0.9", "1.1", "0.7")),
        }
    )


def test_matrix_has_every_pair_once_and_the_diagonal(example_5b):
    items = service.get_correlations(START, END)
    pairs = [(item.symbol_a, item.symbol_b) for item in items]
    order = list(INSTRUMENTS)
    assert len(pairs) == len(set(pairs)) == 15
    assert all(order.index(a) <= order.index(b) for a, b in pairs)
    stats = {pair: item.stats for pair, item in zip(pairs, items)}
    assert stats["BRENT", "SP500"].coefficient == pytest.approx(0.60, abs=1e-6)
    assert stats["BRENT", "BRENT"].coefficient == pytest.approx(1.0)
    assert stats["BRENT", "VIX"].insufficient_reason == "too_few_pairs"


@pytest.mark.parametrize("symbols", [("BRENT", "SP500"), ("SP500", "BRENT")])
def test_rolling_result_example_7b(example_5b, symbols):
    result = service.get_rolling_correlation(*symbols, START, END, 30)
    assert result.window == 30
    assert result.values.tolist() == pytest.approx([0.6014, 0.6009, 0.6014], abs=0.00005)
    assert (result.stats.paired_returns, result.stats.period_start) == (32, date(2024, 1, 1))


def test_rolling_result_needs_enough_pairs(example_5b):
    with pytest.raises(InsufficientDataError) as error:
        service.get_rolling_correlation("BRENT", "SP500", START, END, 60)
    assert (error.value.found, error.value.required) == (32, 60)


# Input checks. The database is unreachable here, so they must come before the query.


@pytest.mark.parametrize("symbols", [[], ["BRENT"], ["BRENT", "BRENT"], ["BRENT", "DUBAI"]])
def test_invalid_symbols_are_rejected(symbols):
    with pytest.raises(ValueError):
        service.compare_prices(symbols, START, END)


def test_start_after_end_is_rejected():
    with pytest.raises(ValueError):
        service.compare_prices(["BRENT", "SP500"], END, START)
    with pytest.raises(ValueError):
        service.get_correlations(END, START)
    with pytest.raises(ValueError):
        service.get_rolling_correlation("BRENT", "SP500", END, START, 30)


@pytest.mark.parametrize(
    ("symbol_b", "window"), [("SP500", 45), ("SP500", 0), ("BRENT", 30), ("DUBAI", 30)]
)
def test_invalid_rolling_selection_is_rejected(symbol_b, window):
    with pytest.raises(ValueError):
        service.get_rolling_correlation("BRENT", symbol_b, START, END, window)


# Database unavailable

DATABASE_CALLS = [
    lambda: service.get_latest_prices(END),
    lambda: service.compare_prices(["BRENT", "SP500"], START, END),
    lambda: service.get_correlations(START, END),
    lambda: service.get_rolling_correlation("BRENT", "SP500", START, END, 30),
]
CALL_NAMES = ["latest", "compare", "correlations", "rolling"]


@pytest.fixture
def closed_port():
    """A port that is reserved for this test but on which nothing listens."""
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        yield str(reserved.getsockname()[1])


@pytest.mark.parametrize("call", DATABASE_CALLS, ids=CALL_NAMES)
def test_unreachable_database_gives_a_clean_error(call, closed_port, monkeypatch, caplog):
    monkeypatch.setenv("DB_PORT", closed_port)
    started = time.monotonic()
    with caplog.at_level(logging.DEBUG), pytest.raises(DatabaseUnavailableError) as error:
        call()
    assert time.monotonic() - started < 5
    assert str(error.value) == "Market data is temporarily unavailable"
    assert error.value.__cause__ is None and error.value.__context__ is None
    assert closed_port in caplog.text  # the details are in the log
    assert PASSWORD not in caplog.text


@pytest.mark.parametrize("name", ["DB_HOST", "DB_NAME", "DB_APP_PASSWORD"])
def test_missing_setting_is_an_unavailable_database(name, monkeypatch, caplog):
    monkeypatch.delenv(name)
    with pytest.raises(DatabaseUnavailableError) as error:
        service.get_latest_prices(END)
    assert name not in str(error.value)
    assert name in caplog.text


class FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return None

    def execute(self, sql, params):
        raise psycopg.errors.InsufficientPrivilege("permission denied for schema mart")


def test_failed_query_is_an_unavailable_database(monkeypatch):
    monkeypatch.setattr(psycopg, "connect", lambda **kwargs: FakeConnection())
    with pytest.raises(DatabaseUnavailableError) as error:
        service.get_latest_prices(END)
    assert "permission" not in str(error.value)


@pytest.mark.parametrize(("port", "expected"), [(None, "5434"), ("", "5434"), ("6000", "6000")])
def test_connection_settings(monkeypatch, port, expected):
    if port is None:
        monkeypatch.delenv("DB_PORT")
    else:
        monkeypatch.setenv("DB_PORT", port)
    used = {}
    monkeypatch.setattr(psycopg, "connect", lambda **kwargs: used.update(kwargs) or FakeConnection())
    with pytest.raises(DatabaseUnavailableError):
        service.get_latest_prices(END)
    assert used == {
        "host": "127.0.0.1",
        "port": expected,
        "dbname": "oil_stock_test",
        "user": "oil_app",
        "password": PASSWORD,
        "connect_timeout": 3,
    }
