"""Pure calculations. Formulas and boundaries are defined in docs/METRICS.md."""

from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd

from analytics.models import MIN_PAIRED_RETURNS, CorrelationStats, InsufficientDataError

# Returns closer together than this, in percentage points, count as equal.
_VARIATION_TOLERANCE = 1e-9
_MIN_REBASED_DATES = 2


@dataclass(frozen=True)
class _PairedReturns:
    returns: np.ndarray  # two rows (a, b), one column per valid pair
    start_dates: pd.DatetimeIndex  # date of the earlier price of each pair
    end_dates: pd.DatetimeIndex  # date each pair of returns belongs to
    excluded: int
    unmatched: int


def daily_returns(prices: pd.Series) -> pd.Series:
    """Percentage change from the previous available observation.

    Keeps the input's index. NaN for the first date and for excluded returns.
    """
    clean = _observations(prices)
    previous = clean.shift(1)
    returns = 100 * (clean / previous - 1)
    returns = returns.where((clean > 0) & (previous > 0))
    return returns.reindex(_date_index(prices.index))


def correlate(prices_a: pd.Series, prices_b: pd.Series) -> CorrelationStats:
    """Pearson correlation of the returns of two instruments, with its details."""
    pairs = _pair_returns(prices_a, prices_b)
    count = len(pairs.end_dates)

    coefficient = None
    reason = None
    if count < MIN_PAIRED_RETURNS:
        reason = "too_few_pairs"
    else:
        value = float(_pearson(pairs.returns[0], pairs.returns[1]))
        if np.isnan(value):
            reason = "no_variation"
        else:
            coefficient = value

    return CorrelationStats(
        coefficient=coefficient,
        insufficient_reason=reason,
        period_start=pairs.start_dates[0].date() if count else None,
        period_end=pairs.end_dates[-1].date() if count else None,
        paired_returns=count,
        excluded_pairs=pairs.excluded,
        unmatched_dates=pairs.unmatched,
    )


def rolling_correlation(prices_a: pd.Series, prices_b: pd.Series, window: int) -> pd.Series:
    """Correlation over each run of `window` valid pairs, dated by its last pair.

    A window in which either instrument's returns do not vary gives NaN.
    """
    if window < 2:
        raise ValueError("window must be 2 or more")
    pairs = _pair_returns(prices_a, prices_b)
    count = len(pairs.end_dates)
    if count < window:
        raise InsufficientDataError(found=count, required=window)

    windows = np.lib.stride_tricks.sliding_window_view(pairs.returns, window, axis=1)
    return pd.Series(_pearson(windows[0], windows[1]), index=pairs.end_dates[window - 1 :])


def rebase(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices as a percentage of the base date's price.

    The base date is the first date on which every price is above zero.
    Earlier dates are left out.
    """
    shared = prices.set_axis(_date_index(prices.index)).dropna().astype("float64").sort_index()
    _require_unique_dates(shared.index)
    all_positive = (shared > 0).all(axis=1).to_numpy()
    from_base = shared.iloc[all_positive.argmax() :] if all_positive.any() else shared.iloc[:0]
    if len(from_base) < _MIN_REBASED_DATES:
        raise InsufficientDataError(found=len(from_base), required=_MIN_REBASED_DATES)
    return 100 * from_base / from_base.iloc[0]


def is_outdated(observation_date: date, today: date, limit_days: int) -> bool:
    """True when the observation is older than the limit. Exactly at the limit is current."""
    return (today - observation_date).days > limit_days


def _pair_returns(prices_a: pd.Series, prices_b: pd.Series) -> _PairedReturns:
    """Align on shared dates, then calculate returns, then drop pairs with a null."""
    a, b = _observations(prices_a), _observations(prices_b)
    shared = a.index.intersection(b.index).sort_values()
    returns = np.vstack([daily_returns(a.loc[shared]), daily_returns(b.loc[shared])])[:, 1:]
    valid = ~np.isnan(returns).any(axis=0)
    return _PairedReturns(
        returns=returns[:, valid],
        start_dates=shared[:-1][valid],
        end_dates=shared[1:][valid],
        excluded=int((~valid).sum()),
        unmatched=len(a) + len(b) - 2 * len(shared),
    )


def _pearson(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Pearson correlation along the last axis, NaN where x or y does not vary."""
    dx = x - x.mean(axis=-1, keepdims=True)
    dy = y - y.mean(axis=-1, keepdims=True)
    varies = (np.ptp(x, axis=-1) >= _VARIATION_TOLERANCE) & (
        np.ptp(y, axis=-1) >= _VARIATION_TOLERANCE
    )
    spread = np.sqrt((dx**2).sum(axis=-1) * (dy**2).sum(axis=-1))
    coefficient = (dx * dy).sum(axis=-1) / np.where(varies, spread, 1.0)
    return np.where(varies, np.clip(coefficient, -1.0, 1.0), np.nan)


def _observations(prices: pd.Series) -> pd.Series:
    """Prices as floats in date order. A null price is not an observation."""
    clean = prices.set_axis(_date_index(prices.index)).dropna().astype("float64").sort_index()
    _require_unique_dates(clean.index)
    return clean


def _date_index(index: pd.Index) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(index, name="observation_date")


def _require_unique_dates(index: pd.Index) -> None:
    if not index.is_unique:
        raise ValueError("prices contain more than one value for the same date")
