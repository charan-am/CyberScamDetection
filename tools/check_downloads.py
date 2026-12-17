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
    for width in [360, 768, 1366]:
        page.set_viewport_size({"width": width, "height": 850})
        for path in ["/", "/protection", "/scan", "/resources", "/download"]:
            assert page.goto(base + path, wait_until="networkidle").ok
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (path,width)
        expect(page.locator(".recommended")).to_have_id("download-chrome")
        page.locator("#download-chrome button").first.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        page.keyboard.press("Escape")
        expect(dialog).not_to_be_visible()
        print(width, "five routes and keyboard OK")
    for key in [*release["artifacts"], "opera"]:
        record = release["artifacts"]["chrome" if key == "opera" else key]
        with page.expect_download() as event:
            page.locator(f"#download-{key} .download-btn").click()
        data = event.value.path().read_bytes()
        assert len(data) == record["bytes"]
        assert hashlib.sha256(data).hexdigest() == record["sha256"]
        expect(dialog).to_be_visible()
        if key == "chrome":
            for n in range(2, 9):
                expect(dialog).to_contain_text(f"Step {n} of 8")
                if n == 3:
                    dialog.get_by_text("Copy address").click()
                    expect(dialog).to_contain_text("Address copied")
                    assert page.evaluate("navigator.clipboard.readText()") == "chrome://extensions"
                if n in [4, 5, 8]:
                    expect(dialog.locator("img")).to_have_js_property("complete", True)
                    assert dialog.locator("img").evaluate("el=>el.naturalWidth>0")
                    dialog.screenshot(path=output / f"guide-{n}.png")
                if n < 8:
                    dialog.get_by_text("Next step").click()
        page.keyboard.press("Escape")
        print(key, "download, digest and guide OK")
    assert not errors, errors[:4]
    browser.close()
