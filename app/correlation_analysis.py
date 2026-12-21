"""Correlation Analysis: matrix, selected pair and rolling correlation."""

from datetime import date, timedelta

import streamlit as st

from analytics import service
from analytics.models import (
    INSTRUMENTS,
    ROLLING_WINDOWS,
    DatabaseUnavailableError,
    InsufficientDataError,
    PairCorrelation,
    RollingCorrelation,
)
from app import charts, components, formatting

_DEFAULT_PERIOD = timedelta(days=365)


def _select() -> tuple[str, str, date, date, int]:
    today = service.get_today()
    symbols = list(INSTRUMENTS)
    limits = {"min_value": components.FIRST_DATE, "max_value": today, "format": components.DATE_FORMAT}
    first, second, start, end, window = st.columns(5)
    names = {"options": symbols, "format_func": formatting.display_name}
    symbol_a = first.selectbox("First instrument", index=symbols.index("BRENT"), key="corr_instrument_a", **names)
    symbol_b = second.selectbox("Second instrument", index=symbols.index("SP500"), key="corr_instrument_b", **names)
    start_date = start.date_input("Start date", value=today - _DEFAULT_PERIOD, key="corr_start_date", **limits)
    end_date = end.date_input("End date", value=today, key="corr_end_date", **limits)
    size = window.radio("Window (paired returns)", ROLLING_WINDOWS, key="corr_window", horizontal=True)
    return symbol_a, symbol_b, start_date, end_date, size


def _show_rolling(rolling: RollingCorrelation | InsufficientDataError, pair_names: str) -> None:
    if isinstance(rolling, InsufficientDataError):
        components.warning(
            "corr_rolling_message",
            f"Insufficient data for this window: {rolling.found} paired returns, at least {rolling.required} needed.",
        )
        return
    components.chart("corr_rolling_chart", charts.rolling_correlation(rolling, pair_names))
    latest = formatting.coefficient(rolling.values.iloc[-1])
    summary = f"Window: {rolling.window} paired returns. Windows: {len(rolling.values)}. Latest value: {latest}."
    components.result("corr_rolling_summary", summary, "fact")


def _load(
    symbol_a: str, symbol_b: str, start: date, end: date, window: int
) -> tuple[list[PairCorrelation], RollingCorrelation | InsufficientDataError]:
    pairs = service.get_correlations(start, end)
    try:
        return pairs, service.get_rolling_correlation(symbol_a, symbol_b, start, end, window)
    except InsufficientDataError as error:
        return pairs, error


def show_page() -> None:
    components.note("See how closely the daily returns of the instruments move together, and how that changes over time.")
    symbol_a, symbol_b, start, end, window = _select()
    if symbol_a == symbol_b:
        components.warning("corr_message", "Select two different instruments.")
        components.correlation_notes()
        return
    if start > end:
        components.warning("corr_message", components.REVERSED_DATES)
        components.correlation_notes()
        return
    try:
        with components.loading():
            pairs, rolling = _load(symbol_a, symbol_b, start, end, window)
    except DatabaseUnavailableError:
        components.database_error()
        components.correlation_notes()
        return

    pair = next(item for item in pairs if {item.symbol_a, item.symbol_b} == {symbol_a, symbol_b})
    pair_names = formatting.join_names((pair.symbol_a, pair.symbol_b))
    selected, matrix = st.columns([2, 3], gap="medium")
    with selected:
        components.heading(pair_names)
        components.pair_result("corr_pair", pair)
        components.correlation_notes()
    with matrix:
        dates = (formatting.date_text(start), formatting.date_text(end))
        components.chart("corr_matrix", charts.correlation_matrix(pairs, *dates))
    _show_rolling(rolling, pair_names)


show_page()
