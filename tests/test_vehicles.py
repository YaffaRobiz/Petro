"""
Vehicle tests: add, view details, navigate, delete.
All test data uses the [TEST] prefix and is cleaned up after each test.
"""
from playwright.sync_api import expect

from helpers import (
    TEST_PLATE,
    TEST_VEHICLE,
    create_vehicle,
    delete_vehicle,
    open_dashboard,
    open_vehicle_page,
    page_not_found,
    stat_card,
)


def test_add_vehicle_appears_on_dashboard(auth_page, base_url, test_vehicle):
    """A newly created vehicle becomes the one shown on the dashboard."""
    open_dashboard(auth_page, base_url)
    expect(auth_page.get_by_text(TEST_VEHICLE["nickname"]).first).to_be_visible()


def test_vehicle_switcher_shows_vehicle(auth_page, base_url, test_vehicle):
    """The switcher in the sidebar shows the vehicle's name and plate."""
    open_dashboard(auth_page, base_url)
    switcher = auth_page.get_by_role("button").filter(has_text=TEST_PLATE)
    expect(switcher).to_contain_text(TEST_VEHICLE["nickname"])


def test_vehicle_detail_page_shows_info(auth_page, base_url, test_vehicle):
    """Vehicle page shows everything entered when the vehicle was added."""
    open_vehicle_page(auth_page, base_url)

    details = auth_page.locator("dl")
    for field in ("make", "model", "year", "license_plate", "fuel_type", "nickname"):
        expect(details.get_by_text(TEST_VEHICLE[field], exact=True)).to_be_visible()


def test_starting_odometer_is_current_odometer(auth_page, base_url, test_vehicle):
    """With no logs yet, the current odometer is the starting one."""
    open_dashboard(auth_page, base_url)
    expect(stat_card(auth_page, "Odometer")).to_contain_text("50,000")


def test_sidebar_opens_fuel_and_maintenance_pages(auth_page, base_url, test_vehicle):
    """The sidebar links lead to this vehicle's fuel and maintenance pages."""
    open_vehicle_page(auth_page, base_url)

    auth_page.get_by_role("link", name="Refueling").click()
    expect(auth_page).to_have_url(f"{base_url}/vehicle/{TEST_PLATE}/fuel")

    auth_page.get_by_role("link", name="Maintenance").click()
    expect(auth_page).to_have_url(f"{base_url}/vehicle/{TEST_PLATE}/maintenance")


def test_delete_vehicle(auth_page, base_url):
    """Deleting a vehicle removes its page."""
    delete_vehicle(auth_page, base_url)  # left over from an interrupted run
    create_vehicle(auth_page, base_url)

    delete_vehicle(auth_page, base_url)

    open_vehicle_page(auth_page, base_url)
    expect(page_not_found(auth_page)).to_be_visible()
