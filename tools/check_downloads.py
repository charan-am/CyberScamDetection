"""Verify deployed files against the workspace, not just remote metadata."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen
from playwright.sync_api import sync_playwright, expect

base = sys.argv[1].rstrip("/")
root = Path(__file__).resolve().parents[1]
files = root / "web/public/downloads"
release = json.loads((files / "release.json").read_bytes())
output = root / "verification"
output.mkdir(exist_ok=True)
for name in ["SHA256SUMS.txt", "release.json"]:
    with urlopen(f"{base}/downloads/{name}", timeout=30) as response:
        assert response.read() == (files / name).read_bytes()
with sync_playwright() as driver:
    browser = driver.chromium.launch(channel="chrome")
    page = browser.new_page(permissions=["clipboard-read", "clipboard-write"])
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text[:125]) if m.type == "error" else None)
    for width in [360, 390, 768, 1024, 1366, 1920]:
        page.set_viewport_size({"width": width, "height": 900})
        for path in ["/", "/protection", "/scan", "/resources", "/extension-privacy", "/download"]:
            assert page.goto(base + path, wait_until="networkidle").ok
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (path,width)
            if width == 1366:
                page.screenshot(path=output / f"post41-{path[1:]}.png", animations="disabled")
        expect(page.locator("#developer-install")).not_to_have_attribute("open", "")
        page.locator("#download-chrome button").first.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        dialog.get_by_text("Analyse Selected Text").click()
        expect(dialog).to_contain_text("Strong warning")
        assert dialog.evaluate("el=>el.scrollWidth <= el.clientWidth+1"), width
        page.keyboard.press("Escape")
        expect(dialog).not_to_be_visible()
        print(width, "six routes and keyboard OK")
    page.goto(base, wait_until="networkidle")
    page.locator('a[href="/download#download-android"]').first.click()
    expect(page.locator("#download-android")).to_be_visible()
    page.goto(base + "/download#demo", wait_until="networkidle")
    expect(dialog).to_be_visible()
    for name, marker in [("Lottery","processing fee"),("Everyday","No known rule"),
                         ("Link","Possible risky link"),("Bank","Strong warning")]:
        dialog.get_by_text(name, exact=True).click()
        dialog.get_by_text("Scan Current Link" if name == "Link" else "Analyse Selected Text").click()
        expect(dialog.locator("[aria-live]")).to_contain_text(marker)
        if name == "Link":
            dialog.get_by_text("Why flagged?").click()
            expect(dialog).to_contain_text("registered domain")
            dialog.get_by_text("Continue Anyway").click()
            expect(dialog).to_contain_text("No destination opened")
            dialog.get_by_text("Go Back").click()
    dialog.get_by_text("Ask CG", exact=True).click()
    dialog.locator("input").fill("How do I report fraud?")
    dialog.locator("input").press("Enter")
    expect(dialog.get_by_role("status")).to_contain_text("1930")
    dialog.get_by_text("Reset demonstration").click()
    expect(dialog.locator("input")).to_have_count(0)
    page.keyboard.press("Escape")
    if not page.locator("#other-downloads").evaluate("el=>el.open"):
        page.locator("#other-downloads > summary").click()
    for key in [*release["artifacts"], "opera"]:
        record = release["artifacts"]["chrome" if key == "opera" else key]
        if key == "chrome":
            page.get_by_text("Install Developer Version").click()
            page.get_by_text("Copy address", exact=True).click()
            expect(page.locator("#developer-install")).to_contain_text("Copied.")
            assert page.evaluate("navigator.clipboard.readText()") == "chrome://extensions"
            expect(page.locator("#developer-install li")).to_have_count(3)
        with page.expect_download() as event:
            page.locator(f"#download-{key} a[download]").click()
        data = event.value.path().read_bytes()
        assert len(data) == record["bytes"]
        assert hashlib.sha256(data).hexdigest() == record["sha256"]
        if key != "chrome":
            expect(dialog).to_be_visible()
            page.keyboard.press("Escape")
        print(key, "download, digest and guide OK")
    assert not errors, errors[:4]
    browser.close()
