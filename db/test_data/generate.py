"""Write market_prices.csv: made-up prices, not market data. Requirements: docs/tasks/T-005.

The committed file is the dataset. Run this only to change it on purpose, because
tests compare the app with numbers calculated from it.

Usage: python -m db.test_data.generate
"""

import csv
from pathlib import Path

import numpy as np
import pandas as pd

OUTPUT = Path(__file__).resolve().parent / "market_prices.csv"

# docs/METRICS.md section 5, Example B: these four return pairs, eight times. r = 0.60.
_BRENT_RETURNS = [10, -10, 20, 0]
_SP500_RETURNS = [30, -10, 10, -30]

_US_HOLIDAYS = ["2025-02-17", "2025-05-26"]  # Brent has a price, the others do not
_UK_HOLIDAY = ["2025-05-05"]  # every instrument except Brent has a price


def part_a() -> dict[str, pd.Series]:
    days = pd.bdate_range("2024-01-02", "2024-02-15")
    return {
        "BRENT": _prices(100, _BRENT_RETURNS * 8, days),
        "SP500": _prices(1000, _SP500_RETURNS * 8, days),
    }


def part_b() -> dict[str, pd.Series]:
    days = pd.bdate_range("2025-01-02", "2025-06-30")
    steps = len(days) - 1
    rng = np.random.default_rng(2025)
    oil, stocks, *noise = rng.standard_normal((5, steps))

    # How closely stocks follow oil changes over time, so that the 30, 60 and 90 windows differ.
    link = np.full(steps, -0.8)
    link[-64:] = -0.2
    link[-34:] = 0.8
    stocks = link * oil + np.sqrt(1 - link**2) * stocks

    prices = {
        "BRENT": _prices(75, 1.8 * oil, days),
        "WTI": _prices(71, 1.8 * (0.9 * oil + 0.44 * noise[0]), days),
        "SP500": _prices(4000, 1.0 * stocks, days),
        "NASDAQ": _prices(12000, 1.3 * (0.9 * stocks + 0.44 * noise[1]), days),
        "VIX": _prices(16, 5.0 * (-0.7 * stocks + 0.71 * noise[2]), days),
    }
    prices = {symbol: series.round(2) for symbol, series in prices.items()}
    prices["WTI"]["2025-04-21"] = -36.98
    last_dates = {"BRENT": "2025-06-24", "WTI": "2025-06-10"}
    for symbol, series in prices.items():
        missing = _UK_HOLIDAY if symbol == "BRENT" else _US_HOLIDAYS
        prices[symbol] = series.drop(pd.to_datetime(missing))[: last_dates.get(symbol)]
    return prices


def _prices(first: float, returns_pct: list[float] | np.ndarray, days: pd.Index) -> pd.Series:
    factors = np.concatenate([[1.0], 1 + np.asarray(returns_pct) / 100])
    return pd.Series(first * np.cumprod(factors), index=days)


def main() -> None:
    with OUTPUT.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["symbol", "observation_date", "price"])
        for part in (part_a(), part_b()):
            for symbol, series in part.items():
                writer.writerows((symbol, f"{day:%Y-%m-%d}", f"{price:.6f}") for day, price in series.items())


if __name__ == "__main__":
    main()
