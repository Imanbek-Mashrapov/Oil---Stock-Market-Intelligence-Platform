"""Market Overview: the latest observation of every instrument."""

from html import escape

import streamlit as st

from analytics import service
from analytics.models import DatabaseUnavailableError, LatestPrice
from app import components, formatting

_OIL = ("BRENT", "WTI")
_INDICES = ("SP500", "NASDAQ", "VIX")
_LABEL_WIDTH = 112  # pixels, so that the values line up


def _show_fact(label: str, key: str, text: str, style: str = "fact") -> None:
    with st.container(horizontal=True, gap="xsmall", vertical_alignment="center", wrap=False):
        components.label(label, _LABEL_WIDTH)
        components.result(key, text, style)


def _show_price(key: str, latest: LatestPrice) -> None:
    value = formatting.number(latest.price)
    unit = formatting.unit_text(latest.currency, latest.unit)
    with st.container(key=key):
        st.html(f'<span class="value">{value}</span> <span class="unit">{escape(unit)}</span>')


def _show_quote(latest: LatestPrice) -> None:
    prefix = f"overview_{latest.symbol}"
    with st.container(key=f"ui_quote_{latest.symbol}", gap="xsmall"):
        components.instrument_name(latest.symbol)
        status = formatting.status_text(latest)
        status_style = f"status status-{latest.status}"
        if latest.status == "no_data":
            components.result(f"{prefix}_status", status, status_style)
            return
        _show_price(f"{prefix}_price", latest)
        change = formatting.change_text(latest.change, latest.change_pct)
        _show_fact("Change", f"{prefix}_change", change, "change")
        _show_fact("Observation date", f"{prefix}_observation_date", formatting.date_text(latest.observation_date))
        _show_fact("Collection time", f"{prefix}_collected_at", formatting.time_text(latest.collected_at))
        _show_fact("Status", f"{prefix}_status", status, status_style)


def _show_group(title: str, key: str, latest: list[LatestPrice]) -> None:
    st.header(title, anchor=False)
    with st.container(key=key):
        for column, item in zip(st.columns(len(latest), gap="medium"), latest, strict=True):
            with column:
                _show_quote(item)


def show_page() -> None:
    components.note(
        "The latest stored price of each instrument and its change from the previous observation. "
        "The observation date is the day the price is for. The collection time is when it was stored here."
    )
    try:
        with components.loading():
            latest = {item.symbol: item for item in service.get_latest_prices(service.get_today())}
    except DatabaseUnavailableError:
        components.database_error()
        return
    _show_group("Oil", "ui_lead_oil", [latest[symbol] for symbol in _OIL])
    _show_group("Stock market indices", "ui_indices", [latest[symbol] for symbol in _INDICES])


show_page()
