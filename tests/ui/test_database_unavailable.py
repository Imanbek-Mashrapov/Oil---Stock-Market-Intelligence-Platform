"""TC-10. Uses its own copy of the app, so no database is needed or stopped."""

from tests import pages


def test_tc10_database_unavailable(browser, app_without_database_url):
    # Step 1: Market Overview.
    pages.open_page(browser, app_without_database_url, "Market Overview")
    expect_database_error(browser)
    pages.expect_absent(browser, "overview_BRENT_price", "overview_SP500_price")

    # Step 2: Price Comparison reads the database only after Compare is pressed.
    pages.click_sidebar_link(browser, "Price Comparison")
    pages.select_instruments(browser, "Brent", "S&P 500")
    pages.set_date(browser, "cmp_start_date", "2024-01-02")
    pages.set_date(browser, "cmp_end_date", "2024-02-15")
    pages.expect_absent(browser, "db_error")
    pages.press_compare(browser)
    expect_database_error(browser)
    pages.expect_absent(browser, "cmp_message", *pages.COMPARISON_RESULTS)

    # Step 3: Correlation Analysis.
    pages.click_sidebar_link(browser, "Correlation Analysis")
    expect_database_error(browser)
    pages.expect_absent(browser, "corr_message", *pages.CORRELATION_RESULTS)


def expect_database_error(browser):
    """The message, the sidebar and, as step 4 asks on every page, no technical details."""
    pages.expect_text(browser, "db_error", pages.DATABASE_ERROR)
    pages.expect_sidebar_links(browser, "Market Overview", "Price Comparison", "Correlation Analysis")
    text = pages.page_text(browser)
    for detail in ("5999", "127.0.0.1", "oil_app", "psycopg", "Traceback"):
        assert detail not in text
