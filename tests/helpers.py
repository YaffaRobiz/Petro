"""
Shared test data and page actions.

When a screen changes, this is the first place to update: the tests describe
what should happen, and these helpers know where to click.
"""
from playwright.sync_api import Locator, Page, expect

# ── Test data ──────────────────────────────────────────────────
TEST_PLATE = "TEST-E2E"

TEST_VEHICLE = {
    "make": "Toyota",
    "model": "Corolla E2E",
    "year": "2020",
    "fuel_type": "Petrol",
    "license_plate": TEST_PLATE,
    "nickname": "[TEST] Corolla",
    "odometer": "50000",
}

TEST_FUEL = {
    "odometer": "51000",
    "liters": "42.50",
    "cost": "68.00",
}

TEST_MAINTENANCE = {
    "category": "Core Maintenance",
    "service_type": "Oil Change",
    "due_km": "5000",
    "odometer": "51000",
    "cost": "95.00",
    "notes": "[TEST] automated test note",
}


# ── Navigation ─────────────────────────────────────────────────
def wait_until_interactive(page: Page) -> None:
    """
    Wait until React has attached to every button on the page.

    Buttons are visible slightly before they work, and a click in that gap is
    lost. "networkidle" does not help: Next.js leaves link prefetches open, so
    some pages never become idle.
    """
    page.wait_for_function(
        """() => {
            const buttons = [...document.querySelectorAll("button")]
            return buttons.length > 0 && buttons.every(button =>
                Object.keys(button).some(key => key.startsWith("__reactProps")))
        }"""
    )


def open_page(page: Page, url: str) -> None:
    """Open a page and wait until it is ready to be clicked."""
    page.goto(url)
    wait_until_interactive(page)


def open_dashboard(page: Page, base_url: str) -> None:
    open_page(page, f"{base_url}/")


def open_vehicle_page(page: Page, base_url: str) -> None:
    open_page(page, f"{base_url}/vehicle/{TEST_PLATE}")


def open_fuel_page(page: Page, base_url: str) -> None:
    open_page(page, f"{base_url}/vehicle/{TEST_PLATE}/fuel")


def open_maintenance_page(page: Page, base_url: str) -> None:
    open_page(page, f"{base_url}/vehicle/{TEST_PLATE}/maintenance")


# ── Reading the page ───────────────────────────────────────────
def stat_card(page: Page, label: str) -> Locator:
    """The smallest box on the page that contains this label."""
    return page.locator("div").filter(has=page.get_by_text(label, exact=True)).last


def stat_value(page: Page, label: str) -> Locator:
    """The value shown under a label, for example the number under "Fill-Ups"."""
    return stat_card(page, label).locator("p").nth(1)


def page_not_found(page: Page) -> Locator:
    return page.get_by_text("This page could not be found.")


# ── Vehicles ───────────────────────────────────────────────────
def create_vehicle(page: Page, base_url: str) -> None:
    open_page(page, f"{base_url}/new-vehicle")
    # The app only shows this page to a user with no vehicles, so the test
    # account must not own any other vehicle.
    expect(page).to_have_url(f"{base_url}/new-vehicle")

    page.select_option('select[name="make"]', TEST_VEHICLE["make"])
    page.fill('input[name="model"]', TEST_VEHICLE["model"])
    page.fill('input[name="year"]', TEST_VEHICLE["year"])
    page.select_option('select[name="fuel_type"]', TEST_VEHICLE["fuel_type"])
    page.fill('input[name="license_plate"]', TEST_VEHICLE["license_plate"])
    page.fill('input[name="nickname"]', TEST_VEHICLE["nickname"])
    page.fill('input[name="initial_odometer"]', TEST_VEHICLE["odometer"])
    page.get_by_role("button", name="Save Vehicle").click()
    page.wait_for_url(f"{base_url}/")


def delete_vehicle(page: Page, base_url: str) -> None:
    """Delete the test vehicle if it exists. Its fuel and service logs go with it."""
    open_vehicle_page(page, base_url)
    vehicle_page = page.get_by_role("heading", name="Vehicle Info")
    expect(vehicle_page.or_(page_not_found(page))).to_be_visible()
    if page_not_found(page).is_visible():
        return
    page.get_by_role("button", name="Delete vehicle").click()
    page.get_by_role("button", name="Yes, delete").click()
    page.wait_for_url(lambda url: TEST_PLATE not in url)


# ── Fuel ───────────────────────────────────────────────────────
def add_fill_up(page: Page, base_url: str, **overrides: str) -> None:
    """Add a fill-up from the fuel page and wait until it is saved."""
    fill_up = {**TEST_FUEL, **overrides}
    open_fuel_page(page, base_url)
    page.get_by_role("button", name="New fill-up").click()
    page.fill('input[name="odometer"]', fill_up["odometer"])
    page.fill('input[name="liters"]', fill_up["liters"])
    page.fill('input[name="cost"]', fill_up["cost"])
    page.get_by_role("button", name="Save fill-up").click()
    # The form closes only after the server has accepted the entry
    expect(page.get_by_role("heading", name="New Fill-Up")).to_be_hidden()


def fuel_row(page: Page, odometer: str) -> Locator:
    """The table row of the fill-up made at this odometer reading."""
    return page.get_by_role("row").filter(has_text=f"{int(odometer):,} km")


# ── Maintenance ────────────────────────────────────────────────
def add_planned_service(page: Page, base_url: str) -> None:
    """Plan a future service from the maintenance page and wait until it is saved."""
    open_maintenance_page(page, base_url)
    page.get_by_role("button", name="Add service").click()
    # The "Past service" tab has the same fields, so stay inside the open form
    form = page.locator("form:visible").filter(
        has=page.get_by_role("button", name="Save service")
    )
    form.locator('select[name="category"]').select_option(label=TEST_MAINTENANCE["category"])
    form.locator('select[name="service_type"]').select_option(TEST_MAINTENANCE["service_type"])
    form.locator('input[name="due_km"]').fill(TEST_MAINTENANCE["due_km"])
    form.locator('textarea[name="notes"]').fill(TEST_MAINTENANCE["notes"])
    form.get_by_role("button", name="Save service").click()
    expect(page.get_by_role("heading", name="New Service")).to_be_hidden()


def complete_service(page: Page) -> None:
    """Mark the planned service as done and wait until it is saved."""
    page.get_by_role("button", name="Log service").click()
    page.fill('input[name="cost"]:visible', TEST_MAINTENANCE["cost"])
    page.fill('input[name="odometer"]:visible', TEST_MAINTENANCE["odometer"])
    page.get_by_role("button", name="Confirm").click()
    expect(page.get_by_role("heading", name="Log Service")).to_be_hidden()


def service_title(page: Page) -> Locator:
    """The planned service's name in the task list."""
    return page.get_by_text(TEST_MAINTENANCE["service_type"], exact=True)
