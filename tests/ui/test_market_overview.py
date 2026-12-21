"""TC-01, TC-02 and TC-09. The steps are in docs/testing/TEST_CASES.md."""

from tests import pages


def test_tc01_market_overview_shows_five_indicators(browser, app_url):
    # Step 1: open the app.
    pages.open_page(browser, app_url, "Market Overview")

    # Step 2: the sidebar.
    pages.expect_sidebar_links(browser, "Market Overview", "Price Comparison", "Correlation Analysis")

    # Step 3: exactly five indicators.
    pages.expect_indicators(browser, "Brent", "WTI", "S&P 500", "NASDAQ Composite", "VIX")

    # Step 4: the latest prices.
    pages.expect_text(browser, "overview_BRENT_price", "72.08 USD per barrel")
    pages.expect_text(browser, "overview_WTI_price", "68.66 USD per barrel")
    pages.expect_text(browser, "overview_SP500_price", "3,750.59 index points")
    pages.expect_text(browser, "overview_NASDAQ_price", "11,494.70 index points")
    pages.expect_text(browser, "overview_VIX_price", "42.43 index points")

    # Step 5: the changes from the previous observation.
    pages.expect_text(browser, "overview_BRENT_change", "+2.24 (+3.21%)")
    pages.expect_text(browser, "overview_WTI_change", "-1.10 (-1.58%)")
    pages.expect_text(browser, "overview_SP500_change", "-64.41 (-1.69%)")
    pages.expect_text(browser, "overview_NASDAQ_change", "-163.03 (-1.40%)")
    pages.expect_text(browser, "overview_VIX_change", "+2.60 (+6.53%)")


def test_tc02_dates_and_collection_times(browser, app_url):
    # Step 1: open the app.
    pages.open_page(browser, app_url, "Market Overview")

    # Steps 2 to 4: the observation dates.
    pages.expect_text(browser, "overview_BRENT_observation_date", "2025-06-24")
    pages.expect_text(browser, "overview_WTI_observation_date", "2025-06-10")
    pages.expect_text(browser, "overview_SP500_observation_date", "2025-06-30")
    pages.expect_text(browser, "overview_NASDAQ_observation_date", "2025-06-30")
    pages.expect_text(browser, "overview_VIX_observation_date", "2025-06-30")

    # Step 5: the collection times.
    for symbol in ("BRENT", "WTI", "SP500", "NASDAQ", "VIX"):
        pages.expect_text(browser, f"overview_{symbol}_collected_at", "2025-07-01 06:00 UTC")


def test_tc09_old_data_is_marked_as_outdated(browser, app_url):
    # Step 1: WTI is 21 days old on the fixed date 2025-07-01.
    pages.open_page(browser, app_url, "Market Overview")
    pages.expect_text(browser, "overview_WTI_status", "Outdated: 21 days old, limit 12 days")

    # Step 2: the outdated value is still shown.
    pages.expect_text(browser, "overview_WTI_price", "68.66 USD per barrel")
    pages.expect_text(browser, "overview_WTI_observation_date", "2025-06-10")

    # Step 3: Brent is 7 days old, within the limit for oil.
    pages.expect_text(browser, "overview_BRENT_status", "Current")

    # Step 4: the other three are 1 day old.
    pages.expect_text(browser, "overview_SP500_status", "Current")
    pages.expect_text(browser, "overview_NASDAQ_status", "Current")
    pages.expect_text(browser, "overview_VIX_status", "Current")
