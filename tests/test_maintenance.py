"""
Maintenance tests: plan a service, complete it, edit, delete.
Depends on the test_vehicle fixture which handles [TEST] vehicle lifecycle.
"""
from playwright.sync_api import expect

from helpers import (
    TEST_MAINTENANCE,
    add_planned_service,
    complete_service,
    service_title,
    stat_value,
)


def test_add_service_appears_in_list(auth_page, base_url, test_vehicle):
    """A planned service is listed with the odometer it is due at (50,000 + 5,000)."""
    add_planned_service(auth_page, base_url)

    expect(service_title(auth_page)).to_be_visible()
    expect(auth_page.get_by_text("expected at 55,000 km")).to_be_visible()


def test_maintenance_notes_visible(auth_page, base_url, test_vehicle):
    """Opening a service shows its notes."""
    add_planned_service(auth_page, base_url)

    service_title(auth_page).click()
    expect(auth_page.get_by_text(TEST_MAINTENANCE["notes"], exact=True)).to_be_visible()


def test_maintenance_stats_update_after_completion(auth_page, base_url, test_vehicle):
    """Completing a service updates the Completed and Total Cost cards."""
    add_planned_service(auth_page, base_url)
    expect(stat_value(auth_page, "Completed")).to_have_text("0")

    complete_service(auth_page)

    expect(stat_value(auth_page, "Completed")).to_have_text("1")
    expect(stat_value(auth_page, "Total Cost YTD")).to_have_text("€95")


def test_completed_service_shows_details(auth_page, base_url, test_vehicle):
    """A completed service shows when, at what odometer and for how much."""
    add_planned_service(auth_page, base_url)
    complete_service(auth_page)

    details = auth_page.get_by_text("Completed on")
    expect(details).to_contain_text("51,000 km")
    expect(details).to_contain_text(f"€{TEST_MAINTENANCE['cost']}")
    expect(auth_page.get_by_role("button", name="Log service")).to_be_hidden()


def test_edit_service(auth_page, base_url, test_vehicle):
    """Editing a planned service changes when it is due."""
    add_planned_service(auth_page, base_url)

    service_title(auth_page).click()
    auth_page.get_by_role("button", name="Edit").click()
    auth_page.fill('input[name="expected_odometer"]', "60000")
    auth_page.get_by_role("button", name="Save", exact=True).click()

    expect(auth_page.get_by_text("expected at 60,000 km")).to_be_visible()


def test_delete_service(auth_page, base_url, test_vehicle):
    """Deleting a planned service removes it from the list."""
    add_planned_service(auth_page, base_url)

    service_title(auth_page).click()
    auth_page.get_by_role("button", name="Delete").click()
    auth_page.get_by_role("button", name="Yes").click()

    expect(auth_page.get_by_text("No services added yet")).to_be_visible()
