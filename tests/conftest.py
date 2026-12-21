"""Prepares the test database, the app and the browser, and saves a screenshot on failure."""

import os
import shutil
import socket
import subprocess
import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import psycopg
import pytest
import pytest_html
import requests
from selenium import webdriver

from db.connection import SettingsError, load_env, require
from db.seed_test_data import seed

PROJECT = Path(__file__).resolve().parent.parent
REPORTS = PROJECT / "tests" / "reports"
SCREENSHOTS = REPORTS / "screenshots"

TODAY = "2025-07-01"  # the fixed date of the test data
APP_PORT = 8502
APP_WITHOUT_DATABASE_PORT = 8503
CLOSED_PORT = 5999  # nothing listens here, so the app cannot reach a database

DATABASE_HELP = """
The test database is not ready: {reason}
Run these commands from the project folder, then start the tests again:
    docker compose up -d --wait db
    python -m db.setup
"""


# Before the first test


def pytest_sessionstart() -> None:
    shutil.rmtree(SCREENSHOTS, ignore_errors=True)  # only show failures of this run


def pytest_collection_finish(session: pytest.Session) -> None:
    """Load the fixed data, or stop with one message. Tests without a database do not need this."""
    needs_database = any("test_database" in item.fixturenames for item in session.items)
    if not needs_database or session.config.option.collectonly:
        return
    load_env()
    try:
        name = require("TEST_DB_NAME")
        if not name.endswith("_test"):
            pytest.exit(f"Refusing to run: TEST_DB_NAME must end in _test, but it is {name!r}", 1)
        seed()
    except (SettingsError, psycopg.Error) as error:
        pytest.exit(DATABASE_HELP.format(reason=str(error).strip()), 1)


# Database


@pytest.fixture(scope="session")
def test_database() -> str:
    """The name of the test database. `pytest_collection_finish` has loaded the fixed data."""
    return require("TEST_DB_NAME")


# App


@pytest.fixture(scope="session")
def app_url(test_database: str) -> Iterator[str]:
    """The app, reading the test database."""
    with running_app(APP_PORT, {"DB_NAME": test_database}) as url:
        yield url


@pytest.fixture(scope="session")
def app_without_database_url() -> Iterator[str]:
    """A second copy of the app that looks for the database on a port where nothing listens."""
    assert not port_is_open(CLOSED_PORT), f"Port {CLOSED_PORT} must not be in use"
    settings = {
        "DB_HOST": "127.0.0.1",
        "DB_PORT": str(CLOSED_PORT),
        "DB_NAME": "oil_stock_test",
        "DB_APP_PASSWORD": "not-a-real-password",
    }
    with running_app(APP_WITHOUT_DATABASE_PORT, settings) as url:
        yield url


@contextmanager
def running_app(port: int, settings: dict[str, str]) -> Iterator[str]:
    """Start the app as its own process, and stop it afterwards."""
    if port_is_open(port):
        pytest.exit(f"Port {port} is in use. Close the app that runs there, then start the tests again.", 1)
    command = [
        *(sys.executable, "-m", "streamlit", "run", "app/main.py"),
        *("--server.address", "127.0.0.1", "--server.port", str(port), "--server.headless", "true"),
    ]
    environment = {**os.environ, **settings, "APP_TODAY": TODAY}
    REPORTS.mkdir(exist_ok=True)
    with (REPORTS / f"app-{port}.log").open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            command, cwd=PROJECT, env=environment, stdout=log, stderr=subprocess.STDOUT
        )
        try:
            url = f"http://127.0.0.1:{port}"
            wait_until_healthy(process, url, log.name)
            yield url
        finally:
            process.terminate()
            process.wait()
            # On Windows the server is a child of this process and closes its port a moment later.
            deadline = time.monotonic() + 15
            while port_is_open(port) and time.monotonic() < deadline:
                pass


def wait_until_healthy(process: subprocess.Popen, url: str, log: str) -> None:
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        try:
            if requests.get(f"{url}/_stcore/health", timeout=1).text == "ok":
                return
        except requests.RequestException:
            pass
        try:
            process.wait(timeout=0.2)
        except subprocess.TimeoutExpired:
            continue  # still starting
        break
    pytest.exit(f"The app did not start. See {log}", 1)


def port_is_open(port: int) -> bool:
    with socket.socket() as client:
        client.settimeout(0.5)
        return client.connect_ex(("127.0.0.1", port)) == 0


# Browser


@pytest.fixture
def browser() -> Iterator[webdriver.Chrome]:
    """A new Chrome window for each test, without a visible window."""
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1366,1000")
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """When a Selenium test fails, save what the browser shows and add it to the HTML report."""
    report = yield
    if report.when == "call" and report.failed and "browser" in item.funcargs:
        driver = item.funcargs["browser"]
        SCREENSHOTS.mkdir(parents=True, exist_ok=True)
        driver.set_window_size(1366, 2000)  # high enough for the whole page
        driver.save_screenshot(SCREENSHOTS / f"{item.name}.png")
        report.extras = [pytest_html.extras.png(driver.get_screenshot_as_base64())]
    return report
