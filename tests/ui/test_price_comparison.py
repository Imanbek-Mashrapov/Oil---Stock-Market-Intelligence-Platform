"""TC-04, TC-06, TC-07 and TC-08. The steps are in docs/testing/TEST_CASES.md."""

from tests import pages


def test_tc04_correlation_matches_known_value(browser, app_url):
    """Expected values: docs/METRICS.md, section 5, Example B."""
    details = "Period: 2024-01-02 to 2024-02-15. Paired returns: 32. Excluded pairs: 0. Unmatched dates: 0."

    # Step 1: compare Brent and S&P 500.
    pages.open_page(browser, f"{app_url}/price_comparison", "Price Comparison")
    pages.select_instruments(browser, "Brent", "S&P 500")
    pages.set_date(browser, "cmp_start_date", "2024-01-02")
    pages.set_date(browser, "cmp_end_date", "2024-02-15")
    pages.press_compare(browser)

    # Steps 2 and 3: the coefficient and the details line.
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_coefficient", "0.60")
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_details", details)
    pages.expect_absent(browser, "cmp_message")

    # Step 4: Correlation Analysis starts with the same two instruments.
    pages.click_sidebar_link(browser, "Correlation Analysis")
    pages.expect_selected(browser, "corr_instrument_a", "Brent")
    pages.expect_selected(browser, "corr_instrument_b", "S&P 500")

    # Step 5: the same dates.
    pages.set_date(browser, "corr_start_date", "2024-01-02")
    pages.set_date(browser, "corr_end_date", "2024-02-15")

    # Steps 6 and 7: the same result.
    pages.expect_text(browser, "corr_pair_details", details)
    pages.expect_text(browser, "corr_pair_coefficient", "0.60")


def test_tc06_one_instrument_is_not_enough(browser, app_url):
    # Step 1: the page starts empty.
    pages.open_page(browser, f"{app_url}/price_comparison", "Price Comparison")
    pages.expect_text(browser, "cmp_instruments", "Instruments")  # the label alone
    assert pages.shown_date(browser, "cmp_start_date") == "yyyy-mm-dd"
    assert pages.shown_date(browser, "cmp_end_date") == "yyyy-mm-dd"

    # Step 2: compare Brent alone.
    pages.select_instruments(browser, "Brent")
    pages.set_date(browser, "cmp_start_date", "2024-01-02")
    pages.set_date(browser, "cmp_end_date", "2024-02-15")
    pages.press_compare(browser)
    pages.expect_text(browser, "cmp_message", "Select at least two instruments to compare.")

    # Step 3: no result is shown.
    pages.expect_absent(browser, *pages.COMPARISON_RESULTS)

    # Step 4: add S&P 500.
    pages.select_instruments(browser, "S&P 500")
    pages.press_compare(browser)
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_coefficient", "0.60")
    pages.expect_absent(browser, "cmp_message")


def test_tc07_too_few_returns_give_a_warning(browser, app_url):
    warning = "Insufficient data for Brent and S&P 500: 29 paired returns, at least 30 needed."

    # Step 1: 30 prices give 29 returns.
    pages.open_page(browser, f"{app_url}/price_comparison", "Price Comparison")
    pages.select_instruments(browser, "Brent", "S&P 500")
    pages.set_date(browser, "cmp_start_date", "2024-01-02")
    pages.set_date(browser, "cmp_end_date", "2024-02-12")
    pages.press_compare(browser)
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_message", warning)

    # Step 2: no coefficient is shown.
    pages.expect_absent(browser, "cmp_pair_BRENT_SP500_coefficient")

    # Step 3: the chart is still shown.
    assert list(pages.chart_lines(browser, "cmp_chart")) == ["Brent", "S&P 500"]

    # Step 4: one more price is enough.
    pages.set_date(browser, "cmp_end_date", "2024-02-13")
    pages.press_compare(browser)
    pages.expect_text(browser, "cmp_pair_BRENT_SP500_coefficient", "0.60")
    pages.expect_text(
        browser,
        "cmp_pair_BRENT_SP500_details",
        "Period: 2024-01-02 to 2024-02-13. Paired returns: 30. Excluded pairs: 0. Unmatched dates: 0.",
    )
    pages.expect_absent(browser, "cmp_pair_BRENT_SP500_message")

    # Step 5: the same warning on Correlation Analysis.
    pages.click_sidebar_link(browser, "Correlation Analysis")
    pages.set_date(browser, "corr_start_date", "2024-01-02")
    pages.set_date(browser, "corr_end_date", "2024-02-12")
    pages.expect_text(browser, "corr_pair_message", warning)

    # Step 6: no rolling chart.
    pages.expect_text(
        browser,
        "corr_rolling_message",
        "Insufficient data for this window: 29 paired returns, at least 30 needed.",
    )
    pages.expect_absent(browser, "corr_pair_coefficient", "corr_rolling_chart", "corr_rolling_summary")


def test_tc08_wrong_dates_give_a_clear_message(browser, app_url):
    # Step 1: no dates.
    pages.open_page(browser, f"{app_url}/price_comparison", "Price Comparison")
    pages.select_instruments(browser, "Brent", "S&P 500")
    pages.press_compare(browser)
    expect_only_message(browser, "Select both a start date and an end date.")

    # Step 2: only a start date. Changing a date hides the old message.
    pages.set_date(browser, "cmp_start_date", "2024-02-15")
    pages.expect_absent(browser, "cmp_message")
    pages.press_compare(browser)
    expect_only_message(browser, "Select both a start date and an end date.")

    # Step 3: the end is before the start.
    pages.set_date(browser, "cmp_end_date", "2024-01-02")
    pages.press_compare(browser)
    expect_only_message(browser, "The start date must be on or before the end date.")

    # Step 4: a range without prices.
    pages.set_date(browser, "cmp_start_date", "2024-02-16")
    pages.set_date(browser, "cmp_end_date", "2025-01-01")
    pages.press_compare(browser)
    expect_only_message(
        browser, "Not enough shared data for this selection. Choose other dates or instruments."
    )

    # Step 5: the end is before the start on Correlation Analysis.
    pages.click_sidebar_link(browser, "Correlation Analysis")
    pages.set_date(browser, "corr_end_date", "2024-06-28")
    pages.expect_text(browser, "corr_message", "The start date must be on or before the end date.")
    pages.expect_absent(browser, *pages.CORRELATION_RESULTS)


def expect_only_message(browser, text):
    """TC-08, after each of steps 1 to 4: the heading, one message, no result and no program error."""
    pages.expect_text(browser, "cmp_message", text)
    pages.expect_absent(browser, *pages.COMPARISON_RESULTS)
    pages.expect_heading(browser, "Price Comparison")
    assert not pages.program_error_is_shown(browser)
