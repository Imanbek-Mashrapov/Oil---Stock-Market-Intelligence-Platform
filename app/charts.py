"""Plotly figures. Every number comes from the Analytics Service."""

from collections.abc import Sequence
from dataclasses import dataclass

import plotly.graph_objects as go

from analytics.models import INSTRUMENTS, Comparison, PairCorrelation, RollingCorrelation
from app import formatting, theme

_FONT = '"Source Sans", "Segoe UI", sans-serif'


@dataclass(frozen=True)
class Chart:
    """The page shows the title and period above the figure, where they wrap in a narrow window."""

    title: str
    period: str
    figure: go.Figure


def rebased_prices(comparison: Comparison) -> Chart:
    base = formatting.date_text(comparison.base_date)
    end = formatting.date_text(comparison.end_date)
    figure = go.Figure()
    for symbol in comparison.rebased.columns:
        style = theme.INSTRUMENT_STYLES[symbol]
        figure.add_scatter(
            x=comparison.rebased.index,
            y=comparison.rebased[symbol],
            name=formatting.display_name(symbol),
            mode="lines",
            line={"color": style.color, "dash": style.dash, "width": 2.25},
            customdata=comparison.rebased[symbol].map(formatting.number),
            hovertemplate="%{customdata}",
        )
    figure.add_hline(y=100, line={"color": theme.page_color("textColor"), "width": 1}, opacity=0.45)
    _style(figure, height=390)
    figure.update_layout(
        hovermode="x unified",
        legend={"orientation": "h", "x": 0, "xanchor": "left", "y": 1.02, "yanchor": "bottom"},
    )
    figure.update_xaxes(title_text="Observation date", hoverformat="%Y-%m-%d")
    figure.update_yaxes(title_text="Rebased price (base date = 100)")
    return Chart(f"Prices rebased to 100 on {base}", f"{base} to {end}", figure)


def correlation_matrix(pairs: Sequence[PairCorrelation], start: str, end: str) -> Chart:
    by_symbols = {frozenset((pair.symbol_a, pair.symbol_b)): pair for pair in pairs}
    grid = [[by_symbols[frozenset((row, column))] for column in INSTRUMENTS] for row in INSTRUMENTS]
    names = [formatting.display_name(symbol) for symbol in INSTRUMENTS]
    figure = go.Figure()
    # Plotly has no hover on a heatmap without any value, so an even layer below carries it.
    figure.add_heatmap(
        x=names,
        y=names,
        z=[[0] * len(names)] * len(names),
        customdata=[[_hover_text(pair) for pair in row] for row in grid],
        hovertemplate="%{customdata}<extra></extra>",
        colorscale=[[0, theme.NOT_AVAILABLE_COLOR], [1, theme.NOT_AVAILABLE_COLOR]],
        showscale=False,
        xgap=2,
        ygap=2,
    )
    figure.add_trace(
        go.Heatmap(
            x=names,
            y=names,
            z=[[pair.stats.coefficient for pair in row] for row in grid],
            hoverinfo="skip",
            colorscale=theme.CORRELATION_SCALE,
            zmin=-1,
            zmid=0,
            zmax=1,
            xgap=2,
            ygap=2,
            colorbar={
                "title": {"text": "Correlation (no unit)", "side": "top", "font": {"size": 13}},
                "orientation": "h",
                "y": 1.02,
                "yanchor": "bottom",
                "tickvals": [-1, 0, 1],
                "ticktext": ["-1", "0", "1"],
                "thickness": 10,
                "outlinewidth": 0,
            },
        )
    )
    for row, row_pairs in zip(names, grid, strict=True):
        for column, pair in zip(names, row_pairs, strict=True):
            value = pair.stats.coefficient
            figure.add_annotation(
                x=column,
                y=row,
                text=formatting.coefficient(value),
                showarrow=False,
                font={"size": 14, "color": _cell_text_color(value)},
            )
    _style(figure, height=420)
    figure.update_layout(margin_t=64)
    # Fixed axes keep all rows and columns when no cell has a value.
    axis = {"title_text": "Instrument", "type": "category", "categoryarray": names}
    last = len(names) - 0.5
    figure.update_xaxes(range=[-0.5, last], tickangle=-35, **axis)
    figure.update_yaxes(range=[last, -0.5], showgrid=False, **axis)
    return Chart("Correlation of daily returns", f"Selected dates: {start} to {end}", figure)


def rolling_correlation(rolling: RollingCorrelation, pair_names: str) -> Chart:
    values = rolling.values
    # A line needs two neighbors, so a value between two gaps is drawn as a point.
    alone = values.notna() & values.shift(1).isna() & values.shift(-1).isna()
    color = theme.page_color("primaryColor")
    figure = go.Figure(
        go.Scatter(
            x=values.index,
            y=values,
            mode="lines+markers",
            line={"color": color, "width": 2.25},
            marker={"color": color, "size": alone.map({True: 7, False: 0})},
            connectgaps=False,
            customdata=values.map(formatting.coefficient),
            hovertemplate="%{x|%Y-%m-%d}: %{customdata}<extra></extra>",
        )
    )
    figure.add_hline(y=0, line={"color": theme.page_color("textColor"), "width": 1}, opacity=0.45)
    _style(figure, height=320)
    figure.update_xaxes(title_text="Date of the last return in the window")
    figure.update_yaxes(
        title_text="Correlation (no unit)",
        range=[-1.05, 1.05],
        tickvals=[-1, -0.5, 0, 0.5, 1],
        ticktext=["-1", "-0.5", "0", "0.5", "1"],
    )
    title = f"Rolling correlation, {rolling.window} paired returns"
    return Chart(title, f"{pair_names}, {formatting.period(rolling.stats)}", figure)


def _hover_text(pair: PairCorrelation) -> str:
    names = f"{formatting.display_name(pair.symbol_a)} and {formatting.display_name(pair.symbol_b)}"
    value = formatting.coefficient(pair.stats.coefficient)
    # Two lines, so that the box fits a narrow window.
    details = formatting.details_line(pair.stats).replace(" Excluded", " <br>Excluded")
    return f"<b>{names.replace('&', '&amp;')}</b><br>{value}<br>{details}"


def _cell_text_color(value: float | None) -> str:
    """White on the dark ends of the scale and black elsewhere, so every value is readable."""
    on_dark = value is not None and (value > 0.82 or value < -0.86)
    return "#FFFFFF" if on_dark else "#000000"


def _style(figure: go.Figure, height: int) -> None:
    ink = theme.page_color("textColor")
    rule = theme.page_color("borderColor")
    figure.update_layout(
        template="none",
        height=height,
        margin={"l": 0, "r": 8, "t": 8, "b": 0},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT, "size": 13, "color": ink},
        hoverlabel={
            "bgcolor": theme.page_color("backgroundColor"),
            "bordercolor": rule,
            "font": {"color": ink, "family": _FONT},
        },
    )
    figure.update_xaxes(automargin=True, showgrid=False, linecolor=rule, zeroline=False, title={"standoff": 12, "font_size": 13})
    figure.update_yaxes(automargin=True, gridcolor=rule, zeroline=False, title={"standoff": 12, "font_size": 13})
