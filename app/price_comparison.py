"""Price Comparison: rebased prices and pair correlations for the selected instruments."""

from collections.abc import Sequence
from datetime import date

import streamlit as st

from analytics import service
from analytics.models import INSTRUMENTS, Comparison, DatabaseUnavailableError, InsufficientDataError
from app import charts, components, formatting


def _select() -> tuple[list[str], date | None, date | None, bool]:
    today = service.get_today()
    limits = {"min_value": components.FIRST_DATE, "max_value": today, "format": components.DATE_FORMAT}
    instruments, first, last, button = st.columns([5, 2, 2, 1.4], vertical_alignment="bottom")
    symbols = instruments.multiselect(
        "Instruments",
        options=list(INSTRUMENTS),
        format_func=formatting.display_name,
        placeholder="Choose two or more",
        wrap=True,
        key="cmp_instruments",
    )
    start = first.date_input("Start date", value=None, key="cmp_start_date", **limits)
    end = last.date_input("End date", value=None, key="cmp_end_date", **limits)
    pressed = button.button("Compare", type="primary", key="cmp_compare", width="stretch")
    return symbols, start, end, pressed


def _selection_problem(symbols: Sequence[str], start: date | None, end: date | None) -> str | None:
    if len(symbols) < 2:
        return "Select at least two instruments to compare."
    if start is None or end is None:
        return "Select both a start date and an end date."
    if start > end:
        return components.REVERSED_DATES
    return None


def _show_comparison(comparison: Comparison) -> None:
    components.chart("cmp_chart", charts.rebased_prices(comparison))
    summary = (
        f"Base date: {formatting.date_text(comparison.base_date)}. "
        f"Last shared date: {formatting.date_text(comparison.end_date)}. "
        f"Unmatched dates: {comparison.unmatched_dates}."
    )
    components.result("cmp_summary", summary, "fact")
    components.note(
        "Rebased to 100 means that each price is shown as a percentage of its own price on the base date. "
        "This puts instruments with different units on one scale. A line at 105 is 5% above its start."
    )

    st.header("Change over the period", anchor=False)
    changes = comparison.change_pct
    for column, (symbol, change) in zip(st.columns(len(changes)), changes.items(), strict=True):
        with column:
            components.instrument_name(symbol)
            components.result(f"cmp_change_{symbol}", formatting.percent(change), "coefficient")

    st.header("Correlation of daily returns", anchor=False)
    for pair in comparison.correlations:
        symbols = (pair.symbol_a, pair.symbol_b)
        with st.container(key=f"ui_pair_{'_'.join(symbols)}"):
            names, details = st.columns([1, 2])
            names.markdown(f"**{formatting.join_names(symbols)}**")
            with details:
                components.pair_result(f"cmp_pair_{'_'.join(symbols)}", pair)


def _show_result(symbols: Sequence[str], start: date | None, end: date | None, pressed: bool) -> None:
    if not pressed:
        components.note("Choose instruments and dates, then press Compare.")
        return
    problem = _selection_problem(symbols, start, end)
    if problem:
        components.warning("cmp_message", problem)
        return
    try:
        with components.loading():
            comparison = service.compare_prices(symbols, start, end)
    except InsufficientDataError:
        components.warning(
            "cmp_message", "Not enough shared data for this selection. Choose other dates or instruments."
        )
    except DatabaseUnavailableError:
        components.database_error()
    else:
        _show_comparison(comparison)


def show_page() -> None:
    components.note("See how far instruments moved from a common starting point, and how closely they moved together.")
    _show_result(*_select())
    components.correlation_notes()


show_page()
