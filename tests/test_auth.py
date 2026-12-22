"""
Auth tests: login, logout, protected route redirect.
"""
import re

from playwright.sync_api import expect

from conftest import log_in, save_login
from helpers import open_dashboard, open_page


def test_login_redirects_to_dashboard(guest_page, base_url, test_vehicle):
    """Successful login lands on the dashboard."""
    log_in(guest_page, base_url)

    expect(guest_page).to_have_url(f"{base_url}/")
    expect(guest_page.get_by_role("heading", name="Dashboard")).to_be_visible()


def test_invalid_login_shows_error(guest_page, base_url):
    """Wrong credentials show an error and stay on the login page."""
    open_page(guest_page, f"{base_url}/login")
    guest_page.get_by_label("Email").fill("wrong@example.com")
    guest_page.get_by_label("Password", exact=True).fill("wrongpassword")
    guest_page.get_by_role("button", name="Sign in").click()

    expect(guest_page.get_by_text("Invalid login credentials")).to_be_visible()
    expect(guest_page).to_have_url(f"{base_url}/login")


def test_protected_route_redirects_to_login(guest_page, base_url):
    """Visiting a protected route while logged out redirects to /login."""
    guest_page.goto(f"{base_url}/vehicle/ANY-PLATE")
    expect(guest_page).to_have_url(f"{base_url}/login")


def test_logout_redirects_to_login(browser, auth_page, auth_state, base_url, test_vehicle):
    """Logging out lands on /login and locks the dashboard again."""
    try:
        open_dashboard(auth_page, base_url)
        auth_page.get_by_role("button", name="Log out").click()
        expect(auth_page).to_have_url(f"{base_url}/login")

        auth_page.goto(f"{base_url}/")
        expect(auth_page).to_have_url(f"{base_url}/login")
    finally:
        # Supabase ends every session of the user on logout, including the one
        # the other tests share, so log in again for them and for the cleanup.
        save_login(browser, base_url, auth_state)
        log_in(auth_page, base_url)


def test_login_page_not_shown_when_authenticated(auth_page, base_url):
    """Visiting /login while already logged in redirects into the app."""
    auth_page.goto(f"{base_url}/login")
    expect(auth_page).to_have_url(re.compile(rf"^{re.escape(base_url)}/(new-vehicle)?$"))
