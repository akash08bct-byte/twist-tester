"""Optional UI smoke test. Requires playwright and a Chromium installation."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright, expect

index = Path(__file__).resolve().parents[1] / "templates" / "index.html"
with sync_playwright() as playwright:
    options = {"headless": True}
    if os.environ.get("CHROMIUM_PATH"):
        options["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = playwright.chromium.launch(**options)
    page = browser.new_page(viewport={"width": 1366, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(index.as_uri())
    page.fill("#username", "wrong")
    page.fill("#password", "wrong")
    page.click("#login-form button[type=submit]")
    expect(page.locator("#login-error")).to_be_visible()
    page.fill("#username", "admin")
    page.fill("#password", "admin123")
    page.click("#login-form button[type=submit]")
    expect(page.locator("#home")).to_be_visible()
    expect(page.locator("#home-readings tbody tr")).to_have_count(5)
    expect(page.locator("#home-readings")).to_be_visible()
    page.click("#home-start")
    expect(page.locator("#mode-dialog")).to_be_visible()
    page.click("#manual-mode")
    page.fill("[name=machine]", "RF2")
    page.fill("#reading", "026.500")
    page.press("#reading", "Enter")
    rows = page.locator("#readings-body tr:visible")
    expect(rows).to_have_count(6)
    expect(rows.nth(5).locator("td")).to_have_text(["6", "RF2", "026.500", "", ""])
    page.select_option("[name=twistUnit]", "TPM")
    page.fill("#reading", "925.1234")
    page.click("#add-reading")
    expect(rows).to_have_count(7)
    expect(rows.nth(6).locator("td")).to_have_text(["7", "RF2", "", "925.1234", ""])
    expect(rows.nth(5)).to_contain_text("026.500")
    page.click("#undo")
    page.click("#back-home")
    expect(rows).to_have_count(6)
    page.click("#home-start")
    page.click("#automatic-mode")
    expect(rows).to_have_count(5)
    page.click("#back-home")
    page.click("#home-start")
    page.click("#manual-mode")
    expect(rows.last).to_contain_text("026.500")
    if os.environ.get("SCREENSHOT_PATH"):
        page.screenshot(path=os.environ["SCREENSHOT_PATH"], full_page=True)
    page.click("#logout")
    expect(page.locator("#login")).to_be_visible()
    assert not errors, errors
    browser.close()
print("UI smoke test passed.")
