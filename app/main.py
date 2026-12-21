"""Start the app: python -m streamlit run app/main.py (full command in docs/CONTRACTS.md)."""

from pathlib import Path

import streamlit as st

from app import theme

st.set_page_config(page_title="Oil & Stock Market Intelligence", layout="wide")
st.logo(Path(__file__).parent / "logo.svg", size="large")
theme.apply_styles()

page = st.navigation(
    [
        st.Page("market_overview.py", title="Market Overview", default=True),
        st.Page("price_comparison.py", title="Price Comparison", url_path="price_comparison"),
        st.Page("correlation_analysis.py", title="Correlation Analysis", url_path="correlation_analysis"),
    ]
)
st.title(page.title, anchor=False)
page.run()
