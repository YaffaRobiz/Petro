"""
Fuel log tests: add, verify stats, edit, delete.
Depends on the test_vehicle fixture which handles [TEST] vehicle lifecycle.
"""
from playwright.sync_api import expect

from helpers import TEST_FUEL, add_fill_up, fuel_row, stat_value


def test_add_fill_up_appears_in_table(auth_page, base_url, test_vehicle):
    """A new fill-up entry appears in the fuel log table."""
    add_fill_up(auth_page, base_url)

    row = fuel_row(auth_page, TEST_FUEL["odometer"])
    expect(row).to_contain_text(f"{TEST_FUEL['liters']} L")
    expect(row).to_contain_text(f"€{TEST_FUEL['cost']}")


def test_fill_up_count_updates_after_add(auth_page, base_url, test_vehicle):
    """The Fill-Ups card counts the entries."""
    add_fill_up(auth_page, base_url)
    expect(stat_value(auth_page, "Fill-Ups")).to_have_text("1")

    add_fill_up(auth_page, base_url, odometer="52000")
    expect(stat_value(auth_page, "Fill-Ups")).to_have_text("2")


def test_cost_per_liter_calculated(auth_page, base_url, test_vehicle):
    """The €/L column is cost ÷ liters: 68.00 / 42.50 = 1.600."""
    add_fill_up(auth_page, base_url)

    expect(fuel_row(auth_page, TEST_FUEL["odometer"])).to_contain_text("€1.600")


def test_edit_fill_up(auth_page, base_url, test_vehicle):
    """Editing a fill-up updates the row with new values."""
    add_fill_up(auth_page, base_url)

    auth_page.get_by_role("button", name="Edit").click()
    auth_page.fill('input[name="cost"]', "75.00")
    auth_page.get_by_role("button", name="Save", exact=True).click()

    expect(fuel_row(auth_page, TEST_FUEL["odometer"])).to_contain_text("€75.00")


def test_km_per_liter_calculated_with_two_fill_ups(auth_page, base_url, test_vehicle):
    """The second fill-up shows km/L from the odometer difference: 1000 / 40 = 25.0."""
    add_fill_up(auth_page, base_url, odometer="51000")
    add_fill_up(auth_page, base_url, odometer="52000", liters="40.00", cost="64.00")

    expect(fuel_row(auth_page, "52000").get_by_role("cell", name="25.0", exact=True)).to_be_visible()
    expect(stat_value(auth_page, "Avg km/L")).to_have_text("25.0")


def test_delete_fill_up(auth_page, base_url, test_vehicle):
    """Deleting a fill-up removes it from the table."""
    add_fill_up(auth_page, base_url)
    expect(fuel_row(auth_page, TEST_FUEL["odometer"])).to_be_visible()

    auth_page.get_by_role("button", name="Delete").click()
    auth_page.get_by_role("button", name="Yes").click()

    expect(auth_page.get_by_text("No fill-ups logged yet")).to_be_visible()
