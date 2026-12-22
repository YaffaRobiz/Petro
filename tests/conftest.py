import os

import pytest
from playwright.sync_api import Browser

from helpers import (
    TEST_VEHICLE,
    create_vehicle,
    delete_vehicle,
    open_page,
    wait_until_interactive,
)

# ── Environment ────────────────────────────────────────────────
TEST_EMAIL = os.environ.get("TEST_USER_EMAIL", "")
TEST_PASSWORD = os.environ.get("TEST_USER_PASSWORD", "")


def log_in(page, base_url: str) -> None:
    open_page(page, f"{base_url}/login")
    page.get_by_label("Email").fill(TEST_EMAIL)
    page.get_by_label("Password", exact=True).fill(TEST_PASSWORD)
    page.get_by_role("button", name="Sign in").click()
    page.wait_for_url(lambda url: "/login" not in url)
    wait_until_interactive(page)


def save_login(browser: Browser, base_url: str, path: str) -> None:
    """Log in and save the session to a file, so tests can start logged in."""
    context = browser.new_context()
    log_in(context.new_page(), base_url)
    context.storage_state(path=path)
    context.close()


@pytest.fixture(scope="session", autouse=True)
def require_credentials():
    if not TEST_EMAIL or not TEST_PASSWORD:
        pytest.exit("Set TEST_USER_EMAIL and TEST_USER_PASSWORD first (see README).", 1)


# ── Log in once, save storage state, reuse across tests ────────
@pytest.fixture(scope="session")
def auth_state(browser, base_url, tmp_path_factory):
    path = str(tmp_path_factory.mktemp("auth") / "state.json")
    save_login(browser, base_url, path)
    return path


# ── Per-test authenticated page ────────────────────────────────
@pytest.fixture
def auth_page(new_context, auth_state):
    """Each test gets a fresh page that is already authenticated."""
    return new_context(storage_state=auth_state).new_page()


# ── Per-test logged-out page ───────────────────────────────────
@pytest.fixture
def guest_page(new_context):
    """A fresh page with nobody logged in."""
    return new_context().new_page()


# ── [TEST] vehicle fixture (create → yield → delete) ──────────
@pytest.fixture
def test_vehicle(auth_page, base_url):
    """Creates a [TEST] vehicle before the test and deletes it after."""
    delete_vehicle(auth_page, base_url)  # left over from an interrupted run
    create_vehicle(auth_page, base_url)
    yield TEST_VEHICLE
    delete_vehicle(auth_page, base_url)
