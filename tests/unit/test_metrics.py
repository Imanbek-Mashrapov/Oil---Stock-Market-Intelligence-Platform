"""TC-11 and TC-12: the calculations match the worked examples in docs/METRICS.md.

Expected values are copied from that document, not produced by the code under test.
"""

from datetime import date, timedelta
from decimal import Decimal

import numpy as np
import pandas as pd
import pytest

from analytics.metrics import (
    correlate,
    daily_returns,
    is_outdated,
    rebase,
    rolling_correlation,
)
from analytics.models import INSTRUMENTS, InsufficientDataError

WTI_2020 = {"2020-04-17": 18.00, "2020-04-20": -36.98, "2020-04-21": 9.00, "2020-04-22": 13.50}
SP500_2020 = {"2020-04-17": 2800, "2020-04-20": 2750, "2020-04-21": 2700, "2020-04-22": 2754}
BRENT_2024 = {
    "2024-01-10": 100,
    "2024-01-11": 110,
    "2024-01-12": 99,
    "2024-01-15": 108,
    "2024-01-16": 118.8,
    "2024-01-17": 118.8,
}
SP500_2024 = {
    "2024-01-10": 1000,
    "2024-01-11": 1300,
    "2024-01-12": 1170,
    "2024-01-16": 1287,
    "2024-01-17": 900.9,
}
CYCLE_X = [10, -10, 20, 0]
CYCLE_Y = [30, -10, 10, -30]
FIRST_DAY = date(2024, 1, 1)


def series(prices: dict[str, float]) -> pd.Series:
    return pd.Series(list(prices.values()), index=pd.to_datetime(list(prices)))


def daily_series(prices: list[float]) -> pd.Series:
    return pd.Series(prices, index=pd.date_range(FIRST_DAY, periods=len(prices)))


def from_returns(start: float, returns: list[float]) -> pd.Series:
    """Unrounded prices that produce the given percentage returns."""
    prices = [start]
    for value in returns:
        prices.append(prices[-1] * (1 + value / 100))
    return daily_series(prices)


def day(number: int) -> date:
    """Date of the given observation in a daily series, counting from 1."""
    return FIRST_DAY + timedelta(days=number - 1)


@pytest.fixture
def example_5b() -> tuple[pd.Series, pd.Series]:
    """Section 5, Example B: 33 shared prices, 32 paired returns, r = 0.60.

    Rounded to 6 decimals, as the database stores prices.
    """
    return from_returns(100, CYCLE_X * 8).round(6), from_returns(1000, CYCLE_Y * 8).round(6)


# Section 2: daily percentage return


def test_tc11_returns_example_2a():
    prices = daily_series([80.00, 82.00, 77.90])
    returns = daily_returns(prices)
    assert returns.tolist() == pytest.approx([np.nan, 2.5, -5.0], nan_ok=True)
    assert returns.index.equals(prices.index)


def test_tc12_negative_price_gives_no_return_example_2b():
    returns = daily_returns(series(WTI_2020))
    assert returns.tolist() == pytest.approx([np.nan, np.nan, np.nan, 50.0], nan_ok=True)


def test_zero_price_gives_no_return():
    returns = daily_returns(daily_series([10, 0, 10, 11]))
    assert returns.tolist() == pytest.approx([np.nan, np.nan, np.nan, 10.0], nan_ok=True)


def test_null_price_is_not_an_observation():
    returns = daily_returns(daily_series([80.00, np.nan, 82.00]))
    assert returns.tolist() == pytest.approx([np.nan, np.nan, 2.5], nan_ok=True)


def test_returns_accept_decimal_prices_and_plain_dates():
    prices = pd.Series([Decimal("80.000000"), Decimal("82.000000")], index=[day(1), day(2)])
    returns = daily_returns(prices)
    assert returns.dtype == "float64"
    assert returns.iloc[1] == pytest.approx(2.5)
    assert isinstance(returns.index, pd.DatetimeIndex)
    assert returns.index.name == "observation_date"


def test_two_prices_on_one_date_are_rejected():
    prices = series({"2024-01-01": 80.0, "2024-01-02": 82.0})
    with pytest.raises(ValueError):
        daily_returns(pd.concat([prices, prices.iloc[:1]]))


# Section 3: the percentage change on Market Overview is the latest daily return


@pytest.mark.parametrize(
    ("previous", "latest", "expected"),
    [(82.00, 77.90, -5.0), (16.00, 18.00, 12.5), (18.00, -36.98, None), (-36.98, 9.00, None)],
)
def test_latest_percentage_change_example_3(previous, latest, expected):
    change = daily_returns(daily_series([previous, latest])).iloc[-1]
    assert np.isnan(change) if expected is None else change == pytest.approx(expected)


# Section 4: prices rebased to 100


def test_rebase_example_4a():
    prices = pd.DataFrame(
        {"BRENT": daily_series([80, 84, 76]), "SP500": daily_series([4000, 4040, 4100])}
    )
    rebased = rebase(prices)
    assert rebased["BRENT"].tolist() == pytest.approx([100, 105, 95])
    assert rebased["SP500"].tolist() == pytest.approx([100, 101, 102.5])
    assert (rebased.iloc[-1] - 100).tolist() == pytest.approx([-5.0, 2.5])


def test_rebase_moves_base_date_past_negative_price_example_4b():
    prices = pd.DataFrame({"WTI": series(WTI_2020), "SP500": series(SP500_2020)})
    rebased = rebase(prices.loc["2020-04-20":])
    assert [d.date() for d in rebased.index] == [date(2020, 4, 21), date(2020, 4, 22)]
    assert rebased["WTI"].tolist() == pytest.approx([100, 150])
    assert rebased["SP500"].tolist() == pytest.approx([100, 102])


def test_rebase_draws_later_negative_price_below_zero_example_4c():
    rebased = rebase(pd.DataFrame({"WTI": series(WTI_2020)}))
    assert rebased["WTI"].tolist() == pytest.approx([100, -205.44, 50, 75], abs=0.005)


def test_rebase_base_date_needs_every_price_positive():
    prices = pd.DataFrame(
        {"WTI": daily_series([-1, 10, 20, 30]), "BRENT": daily_series([50, 0, 40, 60])}
    )
    rebased = rebase(prices)
    assert rebased.index[0].date() == day(3)
    assert rebased["WTI"].tolist() == pytest.approx([100, 150])


@pytest.mark.parametrize(("prices", "found"), [([80], 1), ([-5, 80], 1), ([-5, 0], 0), ([], 0)])
def test_rebase_needs_two_dates_from_the_base_date(prices, found):
    with pytest.raises(InsufficientDataError) as error:
        rebase(pd.DataFrame({"WTI": daily_series(prices)}))
    assert (error.value.found, error.value.required) == (found, 2)


# Sections 5 and 8: correlation and its details


def test_tc11_correlation_arithmetic_and_alignment_order_example_5a():
    """A window of 4 shows the coefficient that `correlate` refuses for 4 pairs.

    Returns calculated before aligning would give 0.67.
    """
    values = rolling_correlation(series(BRENT_2024), series(SP500_2024), window=4)
    assert values.tolist() == pytest.approx([0.60])
    assert [d.date() for d in values.index] == [date(2024, 1, 17)]


def test_tc11_correlation_details_example_5a():
    stats = correlate(series(BRENT_2024), series(SP500_2024))
    assert (stats.coefficient, stats.insufficient_reason) == (None, "too_few_pairs")
    assert (stats.period_start, stats.period_end) == (date(2024, 1, 10), date(2024, 1, 17))
    assert (stats.paired_returns, stats.excluded_pairs, stats.unmatched_dates) == (4, 0, 1)


def test_tc11_correlation_that_is_shown_example_5b(example_5b):
    stats = correlate(*example_5b)
    assert stats.coefficient == pytest.approx(0.60, abs=1e-6)
    assert stats.insufficient_reason is None
    assert (stats.period_start, stats.period_end) == (day(1), day(33))
    assert (stats.paired_returns, stats.excluded_pairs, stats.unmatched_dates) == (32, 0, 0)


def test_tc12_negative_price_is_counted_as_excluded_example_5c():
    stats = correlate(series(WTI_2020), series(SP500_2020))
    assert (stats.coefficient, stats.insufficient_reason) == (None, "too_few_pairs")
    assert (stats.period_start, stats.period_end) == (date(2020, 4, 21), date(2020, 4, 22))
    assert (stats.paired_returns, stats.excluded_pairs, stats.unmatched_dates) == (1, 2, 0)


@pytest.mark.parametrize(
    ("dates", "negative_at", "excluded", "paired", "shown"),
    [
        (30, None, 0, 29, False),
        (31, None, 0, 30, True),
        (32, 16, 2, 29, False),
        (33, 16, 2, 30, True),
        (32, 1, 1, 30, True),
        (32, 32, 1, 30, True),
    ],
)
def test_minimum_counts_paired_returns_boundary_table(dates, negative_at, excluded, paired, shown):
    prices = [100.0 + number % 3 for number in range(dates)]
    other = daily_series([200.0 + number % 5 for number in range(dates)])
    if negative_at is not None:
        prices[negative_at - 1] = -1.0

    stats = correlate(daily_series(prices), other)

    assert (stats.excluded_pairs, stats.paired_returns) == (excluded, paired)
    assert (stats.coefficient is not None) is shown
    assert stats.insufficient_reason == (None if shown else "too_few_pairs")
    assert stats.period_start == day(2 if negative_at == 1 else 1)
    assert stats.period_end == day(dates - 1 if negative_at == dates else dates)


def test_pair_with_two_nulls_is_excluded_once():
    both_negative = daily_series([10, -1, 10, 11])
    stats = correlate(both_negative, both_negative)
    assert (stats.paired_returns, stats.excluded_pairs) == (1, 2)


@pytest.mark.parametrize("constant_return", [0, 1])
def test_extra_no_variation_is_insufficient_data(example_5b, constant_return):
    # Powers leave floating-point noise, so the 1% returns are not exactly equal.
    constant = daily_series([100 * (1 + constant_return / 100) ** n for n in range(33)])
    if constant_return:
        assert daily_returns(constant).nunique() > 1
    for pair in ((constant, example_5b[1]), (example_5b[0], constant)):
        stats = correlate(*pair)
        assert (stats.coefficient, stats.insufficient_reason) == (None, "no_variation")
        assert stats.paired_returns == 32
        assert (stats.period_start, stats.period_end) == (day(1), day(33))


@pytest.mark.parametrize(
    ("a", "b", "unmatched"),
    [([], [], 0), ([80], [4000], 0), ([80, 81], [], 2)],
)
def test_no_paired_returns_has_no_period(a, b, unmatched):
    stats = correlate(daily_series(a), daily_series(b))
    assert (stats.coefficient, stats.insufficient_reason) == (None, "too_few_pairs")
    assert (stats.period_start, stats.period_end) == (None, None)
    assert (stats.paired_returns, stats.excluded_pairs) == (0, 0)
    assert stats.unmatched_dates == unmatched


# Section 6: correlation matrix


@pytest.mark.parametrize(
    ("dates_a", "dates_b", "paired"),
    [
        ([1, 2, 3, 4, 5], [1, 2, 4, 5], 3),
        ([1, 2, 3, 4, 5], [1, 3, 4, 5], 3),
        ([1, 2, 4, 5], [1, 3, 4, 5], 2),
        ([1, 2, 3, 4, 5], [1, 2, 3, 4, 5], 4),
    ],
)
def test_matrix_counts_example_6(dates_a, dates_b, paired):
    a = daily_series([80.0, 81.0, 82.0, 83.0, 84.0]).iloc[[number - 1 for number in dates_a]]
    b = daily_series([70.0, 71.0, 72.0, 73.0, 74.0]).iloc[[number - 1 for number in dates_b]]
    assert correlate(a, b).paired_returns == paired


def test_matrix_diagonal_and_symmetry(example_5b):
    brent, sp500 = example_5b
    assert correlate(brent, brent).coefficient == pytest.approx(1.0)
    assert correlate(brent, sp500) == correlate(sp500, brent)


def test_matrix_diagonal_follows_the_minimum():
    prices = daily_series([80.0 + number % 3 for number in range(30)])
    stats = correlate(prices, prices)
    assert (stats.coefficient, stats.paired_returns) == (None, 29)


# Section 7: rolling correlation


def test_rolling_values_and_gap_example_7a():
    values = rolling_correlation(
        from_returns(100, [1, 2, 3, 1, 4]), from_returns(1000, [1, 2, 3, 3, 3]), window=3
    )
    assert [d.date() for d in values.index] == [day(4), day(5), day(6)]
    assert values.index.name == "observation_date"
    assert values.iloc[:2].tolist() == pytest.approx([1.0, 0.0])
    assert np.isnan(values.iloc[2])


def test_rolling_window_of_30_example_7b(example_5b):
    values = rolling_correlation(*example_5b, window=30)
    assert values.tolist() == pytest.approx([0.6014, 0.6009, 0.6014], abs=0.00005)
    assert [d.date() for d in values.index] == [day(31), day(32), day(33)]


@pytest.mark.parametrize("window", [60, 90])
def test_rolling_window_needs_enough_pairs_example_7b(example_5b, window):
    with pytest.raises(InsufficientDataError) as error:
        rolling_correlation(*example_5b, window=window)
    assert (error.value.found, error.value.required) == (32, window)


@pytest.mark.parametrize("window", [30, 60, 90])
def test_rolling_minimum_is_window_plus_one_dates(window):
    a = daily_series([100.0 + number % 3 for number in range(window + 1)])
    b = daily_series([200.0 + number % 5 for number in range(window + 1)])
    assert len(rolling_correlation(a, b, window)) == 1
    with pytest.raises(InsufficientDataError):
        rolling_correlation(a.iloc[1:], b.iloc[1:], window)


def test_rolling_window_skips_excluded_pairs():
    """The negative price on day 4 removes the pairs of days 4 and 5."""
    a = daily_series([100, 110, 99, -1, 99, 118.8, 118.8])
    b = daily_series([1000, 1300, 1170, 1170, 1170, 1287, 900.9])
    values = rolling_correlation(a, b, window=4)
    assert values.tolist() == pytest.approx([0.60])
    assert [d.date() for d in values.index] == [day(7)]


def test_rolling_rejects_window_below_two(example_5b):
    with pytest.raises(ValueError):
        rolling_correlation(*example_5b, window=1)


# Section 9: outdated check


@pytest.mark.parametrize(
    ("symbol", "observed", "outdated"),
    [
        ("SP500", date(2026, 12, 16), False),
        ("SP500", date(2026, 12, 15), True),
        ("BRENT", date(2026, 12, 9), False),
        ("BRENT", date(2026, 12, 8), True),
    ],
)
def test_outdated_example_9(symbol, observed, outdated):
    limit = INSTRUMENTS[symbol].outdated_limit_days
    assert is_outdated(observed, date(2026, 12, 21), limit) is outdated


def test_instruments_and_age_limits():
    limits = {symbol: item.outdated_limit_days for symbol, item in INSTRUMENTS.items()}
    assert list(limits.items()) == [
        ("BRENT", 12),
        ("WTI", 12),
        ("SP500", 5),
        ("NASDAQ", 5),
        ("VIX", 5),
    ]
