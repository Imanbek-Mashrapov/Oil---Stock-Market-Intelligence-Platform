"""Page parts that more than one page uses."""

from contextlib import AbstractContextManager
from datetime import date
from html import escape

import streamlit as st

from analytics.models import MIN_PAIRED_RETURNS, PairCorrelation
from app import formatting
from app.charts import Chart

FIRST_DATE = date(2017, 1, 1)
DATE_FORMAT = "YYYY-MM-DD"
REVERSED_DATES = "The start date must be on or before the end date."


def result(key: str, text: str, style: str) -> None:
    """One result text in its own keyed container, which holds nothing else."""
    with st.container(key=key):
        st.html(f'<span class="{style}">{escape(text)}</span>')


def label(text: str, width: int) -> None:
    st.html(f'<span class="label">{escape(text)}</span>', width=width)


def heading(text: str) -> None:
    """A section heading level with the title of a chart beside it."""
    st.html(f'<h2 class="chart-title">{escape(text)}</h2>')


def note(text: str) -> None:
    st.html(f'<div class="note">{escape(text)}</div>')


def instrument_name(symbol: str) -> None:
    name = escape(formatting.display_name(symbol))
    st.html(f'<span class="instrument" style="--instrument: var(--instrument-{symbol})">{name}</span>')


def chart(key: str, content: Chart) -> None:
    with st.container(key=key, gap="xsmall"):
        st.html(
            f'<h2 class="chart-title">{escape(content.title)}</h2>'
            f'<div class="chart-period">{escape(content.period)}</div>'
        )
        st.plotly_chart(
            content.figure,
            theme=None,
            config={"displayModeBar": False},
            alt=f"{content.title}. {content.period}.",
        )


def warning(key: str, text: str) -> None:
    with st.container(key=key):
        st.warning(text)


def database_error() -> None:
    with st.container(key="db_error"):
        st.error("Market data is temporarily unavailable. Please try again later.")


def loading() -> AbstractContextManager[None]:
    return st.spinner("Loading market data...")


def pair_result(key_prefix: str, pair: PairCorrelation) -> None:
    """The coefficient, or the reason there is none, followed by the details line."""
    stats = pair.stats
    with st.container(gap="xsmall"):
        if stats.coefficient is None:
            warning(f"{key_prefix}_message", formatting.insufficient_text(pair))
        else:
            result(f"{key_prefix}_coefficient", formatting.coefficient(stats.coefficient), "coefficient")
        result(f"{key_prefix}_details", formatting.details_line(stats), "fact")


def correlation_notes() -> None:
    note(
        "Paired returns are the daily percentage changes of two instruments between the same two dates. "
        f"A correlation needs at least {MIN_PAIRED_RETURNS} of them. "
        "Near 1, the two usually rise and fall together. Near -1, they usually move in opposite directions. "
        "Near 0, there is no clear straight-line relationship."
    )
    note(
        "Correlation does not show that oil causes market moves. "
        "Nothing here is investment advice."
    )
