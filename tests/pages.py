"""What the Selenium tests do on the pages: open, choose, read and check.

`key` is a key from docs/CONTRACTS.md, section 6. Streamlit redraws the page after every
action, so each function finds its element again and waits for the result it needs.
"""

from collections.abc import Callable
from typing import Any

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

WAIT_SECONDS = 15
DATABASE_ERROR = "Market data is temporarily unavailable. Please try again later."

# Every key that shows a result for Brent and S&P 500, for "no result is shown".
COMPARISON_RESULTS = (
    "cmp_chart",
    "cmp_summary",
    "cmp_change_BRENT",
    "cmp_change_SP500",
    "cmp_pair_BRENT_SP500_coefficient",
    "cmp_pair_BRENT_SP500_details",
    "cmp_pair_BRENT_SP500_message",
)
CORRELATION_RESULTS = (
    "corr_matrix",
    "corr_pair_coefficient",
    "corr_pair_details",
    "corr_pair_message",
    "corr_rolling_chart",
    "corr_rolling_summary",
    "corr_rolling_message",
)


# Open a page


def open_page(browser: WebDriver, url: str, heading: str) -> None:
    browser.get(url)
    expect_heading(browser, heading)


def click_sidebar_link(browser: WebDriver, name: str) -> None:
    _click(browser, lambda: browser.find_element(By.LINK_TEXT, name))
    expect_heading(browser, name)


# Choose and enter


def select_instruments(browser: WebDriver, *names: str) -> None:
    for name in names:
        _choose_option(browser, "cmp_instruments", name)
        browser.switch_to.active_element.send_keys(Keys.ESCAPE)  # closes the list


def select_second_instrument(browser: WebDriver, name: str) -> None:
    _choose_option(browser, "corr_instrument_b", name)


def set_date(browser: WebDriver, key: str, day: str) -> None:
    """Type a date such as 2024-01-02. The field is three parts: year, month and day."""
    _click(browser, lambda: _inside(browser, key, '[role="spinbutton"]'))
    year = _inside(browser, key, '[role="spinbutton"]')
    year.send_keys(day.replace("-", ""))
    year.send_keys(Keys.ESCAPE)  # saves the date and closes the calendar
    _wait(browser, lambda: shown_date(browser, key) == day, f"{key} does not show {day}")


def press_compare(browser: WebDriver) -> None:
    _click(browser, lambda: _inside(browser, "cmp_compare", "button"))


def choose_window(browser: WebDriver, returns: int) -> None:
    labels = f'.//label[normalize-space()="{returns}"]'
    _click(browser, lambda: _container(browser, "corr_window").find_element(By.XPATH, labels))


# Read


def text_of(browser: WebDriver, key: str) -> str | None:
    """The visible text of a result, or None if it is not on the page."""
    containers = browser.find_elements(By.CSS_SELECTOR, f".st-key-{key}")
    return containers[0].text if containers else None


def shown_date(browser: WebDriver, key: str) -> str:
    parts = _container(browser, key).find_elements(By.CSS_SELECTOR, '[role="spinbutton"]')
    return "-".join(part.text for part in parts)


def page_text(browser: WebDriver) -> str:
    return browser.find_element(By.TAG_NAME, "body").text


def program_error_is_shown(browser: WebDriver) -> bool:
    return bool(browser.find_elements(By.CSS_SELECTOR, '[data-testid="stException"]'))


def selected_window(browser: WebDriver) -> str:
    return _container(browser, "corr_window").find_element(By.CSS_SELECTOR, "label:has(input:checked)").text


def chart_lines(browser: WebDriver, key: str) -> dict[str, list[tuple[str, float]]]:
    """The points of each line that the chart draws: {name: [(date, value), ...]}."""
    _wait(browser, lambda: _inside(browser, key, ".scatterlayer .trace path.js-line"), f"{key} has no line")
    script = """
        const chart = document.querySelector(arguments[0] + " .js-plotly-plot");
        return chart.calcdata.map(points => [
            points[0].trace.name || "",
            points.map(point => [new Date(point.x).toISOString().slice(0, 10), point.y]),
        ]);
    """
    lines = browser.execute_script(script, f".st-key-{key}")
    return {name: [(day, value) for day, value in points] for name, points in lines}


def matrix_rows(browser: WebDriver) -> list[list[str]]:
    """The texts in the cells of the matrix, row by row as they appear on the page."""
    cells = _container(browser, "corr_matrix").find_elements(By.CSS_SELECTOR, "svg .annotation text")
    from_top_left = sorted(cells, key=lambda cell: (cell.location["y"], cell.location["x"]))
    texts = [cell.text for cell in from_top_left]
    return [texts[start : start + 5] for start in range(0, len(texts), 5)]


def matrix_names(browser: WebDriver) -> tuple[list[str], list[str]]:
    """The names of the rows from top to bottom, and of the columns from left to right."""
    matrix = _container(browser, "corr_matrix")
    rows = matrix.find_elements(By.CSS_SELECTOR, "svg .ytick text")
    columns = matrix.find_elements(By.CSS_SELECTOR, "svg .xtick text")
    rows.sort(key=lambda name: name.location["y"])
    columns.sort(key=lambda name: name.location["x"])
    return [name.text for name in rows], [name.text for name in columns]


# Check


def expect_heading(browser: WebDriver, heading: str) -> None:
    _wait(
        browser,
        lambda: browser.find_element(By.TAG_NAME, "h1").text == heading,
        f"The heading is not {heading!r}",
    )


def expect_sidebar_links(browser: WebDriver, *names: str) -> None:
    def links() -> list[str]:
        found = browser.find_elements(By.CSS_SELECTOR, '[data-testid="stSidebarNav"] a')
        return [link.text for link in found]

    _wait(browser, lambda: links() == list(names), f"The sidebar links are not {names}")


def expect_indicators(browser: WebDriver, *names: str) -> None:
    """Check that Market Overview shows these indicators in this order, and no others."""
    statuses = '[class*="st-key-overview_"][class*="_status"]'
    _wait(
        browser,
        lambda: len(browser.find_elements(By.CSS_SELECTOR, statuses)) == len(names),
        f"There are not exactly {len(names)} indicators",
    )
    assert [line for line in page_text(browser).splitlines() if line in names] == list(names)


def expect_selected(browser: WebDriver, key: str, option: str) -> None:
    _wait(
        browser,
        lambda: _inside(browser, key, "input").get_attribute("value") == option,
        f"{option!r} is not selected in {key}",
    )


def expect_text(browser: WebDriver, key: str, expected: str) -> None:
    """Wait until a result shows exactly this text."""
    try:
        _wait(browser, lambda: text_of(browser, key) == expected)
    except TimeoutException:
        actual = text_of(browser, key)
    else:
        return
    raise AssertionError(f"{key}\n  expected: {expected!r}\n  on page:  {actual!r}")


def expect_matrix(browser: WebDriver, expected: list[list[str]]) -> None:
    """Wait until the matrix shows exactly these cells."""
    try:
        _wait(browser, lambda: matrix_rows(browser) == expected)
    except TimeoutException:
        pass
    assert matrix_rows(browser) == expected


def expect_one_line(browser: WebDriver, key: str, points: int) -> list[tuple[str, float]]:
    """Wait until the chart draws one line with this number of points, and return the points."""

    def line_lengths() -> list[int]:
        return [len(line) for line in chart_lines(browser, key).values()]

    _wait(browser, lambda: line_lengths() == [points], f"{key} does not have one line with {points} points")
    (line,) = chart_lines(browser, key).values()
    return line


def expect_absent(browser: WebDriver, *keys: str) -> None:
    """Check that none of these is on the page once it has finished updating.

    After an action, first wait for what should appear. The page can look finished for a
    moment before it starts to update.
    """
    finished = '[data-testid="stApp"][data-test-script-state="notRunning"]'
    _wait(
        browser,
        lambda: browser.find_element(By.CSS_SELECTOR, finished)
        and all(text_of(browser, key) is None for key in keys),
        f"At least one of these is still shown: {', '.join(keys)}",
    )


# Shared by the functions above


def _wait(browser: WebDriver, condition: Callable[[], Any], message: str = "") -> None:
    """Repeat the check until it is true. Elements that are missing or redrawn mean "not yet"."""
    not_yet = (NoSuchElementException, StaleElementReferenceException)
    WebDriverWait(browser, WAIT_SECONDS, ignored_exceptions=not_yet).until(lambda _: condition(), message)


def _container(browser: WebDriver, key: str) -> WebElement:
    return browser.find_element(By.CSS_SELECTOR, f".st-key-{key}")


def _inside(browser: WebDriver, key: str, selector: str) -> WebElement:
    return _container(browser, key).find_element(By.CSS_SELECTOR, selector)


def _click(browser: WebDriver, find: Callable[[], WebElement]) -> None:
    def click() -> bool:
        try:
            find().click()
        except ElementClickInterceptedException:  # covered while the page is being redrawn
            return False
        return True

    _wait(browser, click, "The element could not be clicked")


def _choose_option(browser: WebDriver, key: str, name: str) -> None:
    _click(browser, lambda: _inside(browser, key, "input"))
    _inside(browser, key, "input").send_keys(name)
    _click(browser, lambda: browser.find_element(By.XPATH, f'//*[@role="option"][normalize-space()="{name}"]'))
