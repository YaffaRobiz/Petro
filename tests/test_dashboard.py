"""
Dashboard tests: the cards show what was logged for the vehicle.
"""
from playwright.sync_api import expect

from helpers import (
    TEST_FUEL,
    add_fill_up,
    add_planned_service,
    open_dashboard,
    service_title,
    stat_card,
    stat_value,
)


def test_dashboard_loads(auth_page, base_url, test_vehicle):
    """Dashboard shows its four cards and the vehicle's starting odometer."""
    open_dashboard(auth_page, base_url)

    expect(auth_page.get_by_role("heading", name="Dashboard")).to_be_visible()
    for label in ("Monthly Spent", "Odometer", "Fuel Consumption", "Maintenance"):
        expect(auth_page.locator(f'p:text-is("{label}")')).to_be_visible()
    expect(stat_card(auth_page, "Odometer")).to_contain_text("50,000")


def test_dashboard_shows_fuel_consumption_after_two_fills(auth_page, base_url, test_vehicle):
    """1,000 km on 40 L is 25.0 km/L, or 4.0 L/100km after switching units."""
    add_fill_up(auth_page, base_url, odometer="51000")
    add_fill_up(auth_page, base_url, odometer="52000", liters="40.00", cost="64.00")

    open_dashboard(auth_page, base_url)
    expect(stat_value(auth_page, "Last fill-up")).to_have_text("25.0")

    auth_page.get_by_role("button", name="L/100km").click()
    expect(stat_value(auth_page, "Last fill-up")).to_have_text("4.0")


def test_dashboard_updates_after_fill_up(auth_page, base_url, test_vehicle):
    """A fill-up raises the monthly spending and the odometer."""
    add_fill_up(auth_page, base_url)

    open_dashboard(auth_page, base_url)
    expect(auth_page.get_by_text(f"€{TEST_FUEL['cost']}", exact=True).first).to_be_visible()
    expect(stat_card(auth_page, "Odometer")).to_contain_text("51,000")


def test_dashboard_shows_planned_service(auth_page, base_url, test_vehicle):
    """Maintenance card lists a planned service and how far away it is."""
    add_planned_service(auth_page, base_url)

    open_dashboard(auth_page, base_url)
    expect(service_title(auth_page)).to_be_visible()
    expect(auth_page.get_by_text("In 5,000 km", exact=True)).to_be_visible()


def test_dashboard_new_fillup_button_opens_form(auth_page, base_url, test_vehicle):
    """'New fill-up' opens the form without leaving the dashboard."""
    open_dashboard(auth_page, base_url)
    auth_page.get_by_role("button", name="New fill-up").click()

    expect(auth_page.get_by_role("heading", name="New Fill-Up")).to_be_visible()
    expect(auth_page).to_have_url(f"{base_url}/")
