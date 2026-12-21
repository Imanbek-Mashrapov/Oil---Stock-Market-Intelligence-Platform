"""TC-05 and one extra check. The steps are in docs/testing/TEST_CASES.md."""

import pytest

from tests import pages

NAMES = ["Brent", "WTI", "S&P 500", "NASDAQ Composite", "VIX"]


def test_tc05_matrix_and_rolling_window(browser, app_url):
    # Step 1: the start values of the page.
    pages.open_page(browser, f"{app_url}/correlation_analysis", "Correlation Analysis")
    pages.expect_selected(browser, "corr_instrument_a", "Brent")
    pages.expect_selected(browser, "corr_instrument_b", "S&P 500")
    assert pages.shown_date(browser, "corr_start_date") == "2024-07-01"
    assert pages.shown_date(browser, "corr_end_date") == "2025-07-01"
    assert pages.selected_window(browser) == "30"

    # Step 2: the matrix.
    pages.expect_matrix(
        browser,
        [
            ["1.00", "0.93", "-0.27", "-0.28", "0.27"],
            ["0.93", "1.00", "-0.37", "-0.37", "0.29"],
            ["-0.27", "-0.37", "1.00", "0.94", "-0.71"],
            ["-0.28", "-0.37", "0.94", "1.00", "-0.72"],
            ["0.27", "0.29", "-0.71", "-0.72", "1.00"],
        ],
    )
    assert pages.matrix_names(browser) == (NAMES, NAMES)

    # Step 3: the selected pair.
    pages.expect_text(browser, "corr_pair_coefficient", "-0.27")
    pages.expect_text(
        browser,
        "corr_pair_details",
        "Period: 2025-01-02 to 2025-06-24. Paired returns: 120. Excluded pairs: 0. Unmatched dates: 7.",
    )

    # Steps 4 to 6: each window gives another line.
    expect_rolling(browser, window=30, windows=91, latest="0.80")
    pages.choose_window(browser, 60)
    expect_rolling(browser, window=60, windows=61, latest="0.22")
    pages.choose_window(browser, 90)
    expect_rolling(browser, window=90, windows=31, latest="-0.12")

    # Step 7: the dates of Part A.
    pages.choose_window(browser, 30)
    pages.set_date(browser, "corr_start_date", "2024-01-02")
    pages.set_date(browser, "corr_end_date", "2024-02-15")
    expect_rolling(browser, window=30, windows=3, latest="0.60")

    # Step 8: only Brent and S&P 500 have prices in Part A.
    pages.expect_matrix(
        browser,
        [
            ["1.00", "n/a", "0.60", "n/a", "n/a"],
            ["n/a", "n/a", "n/a", "n/a", "n/a"],
            ["0.60", "n/a", "1.00", "n/a", "n/a"],
            ["n/a", "n/a", "n/a", "n/a", "n/a"],
            ["n/a", "n/a", "n/a", "n/a", "n/a"],
        ],
    )

    # Step 9: 32 returns are too few for a window of 60.
    pages.choose_window(browser, 60)
    pages.expect_text(
        browser,
        "corr_rolling_message",
        "Insufficient data for this window: 32 paired returns, at least 60 needed.",
    )
    pages.expect_absent(browser, "corr_rolling_chart", "corr_rolling_summary")


def test_extra_same_instrument_twice(browser, app_url):
    pages.open_page(browser, f"{app_url}/correlation_analysis", "Correlation Analysis")
    pages.select_second_instrument(browser, "Brent")
    pages.expect_text(browser, "corr_message", "Select two different instruments.")
    pages.expect_absent(browser, *pages.CORRELATION_RESULTS)


def expect_rolling(browser, window, windows, latest):
    """The summary, and a chart line with one point per window that ends at the latest value."""
    pages.expect_text(
        browser,
        "corr_rolling_summary",
        f"Window: {window} paired returns. Windows: {windows}. Latest value: {latest}.",
    )
    pages.expect_absent(browser, "corr_rolling_message")
    line = pages.expect_one_line(browser, "corr_rolling_chart", points=windows)
    assert line[-1][1] == pytest.approx(float(latest), abs=0.005)
