"""Instrument and heatmap colors, and the page styles.

The colors of the page itself are in .streamlit/config.toml.
"""

from dataclasses import dataclass
from pathlib import Path

import streamlit as st

_STYLES = Path(__file__).parent / "styles.css"


@dataclass(frozen=True)
class LineStyle:
    color: str
    dash: str  # a second signal, so that lines differ without color too


# Okabe-Ito colors, which stay distinct with common forms of color blindness.
INSTRUMENT_STYLES: dict[str, LineStyle] = {
    "BRENT": LineStyle("#0072B2", "solid"),
    "WTI": LineStyle("#009E73", "dash"),
    "SP500": LineStyle("#D55E00", "solid"),
    "NASDAQ": LineStyle("#CC79A7", "dash"),
    "VIX": LineStyle("#3A3F45", "dot"),
}

# From -1 to 1 with the neutral color at 0. Brown to teal is color-blind safe.
CORRELATION_SCALE = [
    [0.0, "#8C510A"],
    [0.25, "#D8B365"],
    [0.5, "#F7F7F5"],
    [0.75, "#5AB4AC"],
    [1.0, "#01665E"],
]

NOT_AVAILABLE_COLOR = "#DDE4E7"  # matrix cells without a value


def page_color(name: str) -> str:
    """A color from .streamlit/config.toml, for example "textColor"."""
    return st.get_option(f"theme.{name}")


def apply_styles() -> None:
    variables = {
        "ink": page_color("textColor"),
        "rule": page_color("borderColor"),
        "accent": page_color("primaryColor"),
        **{f"instrument-{symbol}": style.color for symbol, style in INSTRUMENT_STYLES.items()},
    }
    root = "".join(f"--{name}: {color};" for name, color in variables.items())
    css = _STYLES.read_text(encoding="utf-8")
    st.html(f"<style>:root {{{root}}}\n{css}</style>")
