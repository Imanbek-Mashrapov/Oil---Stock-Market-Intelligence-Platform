"""TC-03: the complete sequence flow. Step numbers are those of docs/SEQUENCE_FLOW.md."""

import pytest

from tests import pages


def test_tc03_complete_main_flow(browser, app_url):
    # 1. The user opens the dashboard.
    pages.open_page(browser, app_url, "Market Overview")

    # 2. The app requests the market overview.
    # 3. The service fetches the latest prices of five indicators.
    # 4. The database returns observations.
    # 5. The service returns the latest prices.
    pages.expect_text(browser, "overview_BRENT_price", "72.08 USD per barrel")
    pages.expect_text(browser, "overview_WTI_price", "68.66 USD per barrel")
    pages.expect_text(browser, "overview_SP500_price", "3,750.59 index points")
    pages.expect_text(browser, "overview_NASDAQ_price", "11,494.70 index points")
    pages.expect_text(browser, "overview_VIX_price", "42.43 index points")
    pages.expect_text(browser, "overview_BRENT_observation_date", "2025-06-24")
    pages.expect_absent(browser, "db_error")

    # 6. The app displays Market Overview.
    for symbol in ("BRENT", "WTI", "SP500", "NASDAQ", "VIX"):
        for part in ("price", "change", "observation_date", "collected_at", "status"):
            key = f"overview_{symbol}_{part}"
            assert pages.text_of(browser, key), f"{key} is missing or empty"

    # 7. The user selects Brent and S&P 500.
    pages.click_sidebar_link(browser, "Price Comparison")
    pages.select_instruments(browser, "Brent", "S&P 500")
    pages.expect_text(browser, "cmp_instruments", "Instruments\nBrent\nS&P 500")
    pages.expect_absent(browser, *pages.COMPARISON_RESULTS)

    # 8. The user selects the dates and presses Compare.
    pages.set_date(browser, "cmp_start_date", "2024-01-02")
    pages.set_date(browser, "cmp_end_date", "2024-02-15")
    pages.press_compare(browser)

    # 9. The app requests the comparison.
    # 10. The service fetches aligned observations.
    pages.expect_text(
        browser,
        "cmp_summary",
        "Base date: 2024-01-02. Last shared date: 2024-02-15. Unmatched dates: 0.",
    )
    pages.expect_absent(browser, "cmp_message", "db_error")
    assert pages.shown_date(browser, "cmp_start_date") == "2024-01-02"
    assert pages.shown_date(browser, "cmp_end_date") == "2024-02-15"

    # 11. The database returns data.
    pages.expect_text(
        browser,
        "cmp_pair_BRENT_SP500_details",
        "Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0.",
    )

    # 12. The service calculates returns and correlation.
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_coefficient", "0.60")

    # 13. The service returns the analytics.
    pages.expect_text(browser, "cmp_change_BRENT", "+296.76%")
    pages.expect_text(browser, "cmp_change_SP500", "-56.61%")

    # 14. The app builds the chart.
    # 15. Plotly returns the figure.
    lines = pages.chart_lines(browser, "cmp_chart")
    assert list(lines) == ["Brent", "S&P 500"]
    assert lines["Brent"][0] == ("2024-01-02", 100)
    assert lines["S&P 500"][0] == ("2024-01-02", 100)
    assert lines["Brent"][-1] == ("2024-02-15", pytest.approx(396.76, abs=0.01))
    assert lines["S&P 500"][-1] == ("2024-02-15", pytest.approx(43.39, abs=0.01))

    # 16. The app displays the comparison and results.
    pages.expect_heading(browser, "Price Comparison")
    for key in (
        "cmp_chart",
        "cmp_summary",
        "cmp_change_BRENT",
        "cmp_change_SP500",
        "cmp_pair_BRENT_SP500_coefficient",
        "cmp_pair_BRENT_SP500_details",
    ):
        assert pages.text_of(browser, key), f"{key} is missing or empty"
