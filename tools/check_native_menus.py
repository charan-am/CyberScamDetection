"""Count real Chrome context-menu items in an isolated profile via UI Automation.

Usage (Windows, interactive desktop, locally built packages):
    python tools/check_native_menus.py NEW_ZIP
    python tools/check_native_menus.py OLD_340_ZIP NEW_341_ZIP

The upgrade form installs the old package at the same unpacked path, replaces
it with the new package, clicks Chrome's Reload button and verifies that the
menus still appear once with no new runtime errors.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

UIA_SCRIPT = r"""
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes
$root = [System.Windows.Automation.AutomationElement]::RootElement
$cond = [System.Windows.Automation.PropertyCondition]::new(
  [System.Windows.Automation.AutomationElement]::ProcessIdProperty, [int]$env:CG_TEST_PID)
$menucond = [System.Windows.Automation.PropertyCondition]::new(
  [System.Windows.Automation.AutomationElement]::ControlTypeProperty,
  [System.Windows.Automation.ControlType]::MenuItem)
foreach ($w in $root.FindAll([System.Windows.Automation.TreeScope]::Children, $cond)) {
  foreach ($item in $w.FindAll([System.Windows.Automation.TreeScope]::Descendants, $menucond)) {
    if ($item.Current.Name -like '*CG Shield*') { Write-Output $item.Current.Name }
  }
}
"""

FIXTURE = (
    '<p style="font-size:24px">Please share your OTP now</p>'
    '<a href="https://sbi-kyc.example/login">Synthetic link</a>'
)
MENU_NAMES = {
    "selection": "Check selection with CG Shield",
    "link": "Check link address with CG Shield",
}


def read_menu(pid: int) -> list[str]:
    output = subprocess.check_output(
        ["powershell", "-NoProfile", "-Command", UIA_SCRIPT],
        env={**os.environ, "CG_TEST_PID": str(pid)},
        timeout=20,
    )
    return output.decode("utf-8", "replace").splitlines()


def manifest_version(path: Path) -> str:
    with ZipFile(path) as archive:
        return json.loads(archive.read("manifest.json"))["version"]


with sync_playwright() as pw, tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
    root = Path(temp)
    ext = root / "ext"
    new_zip = Path(sys.argv[-1])
    old_zip = Path(sys.argv[1]) if len(sys.argv) > 2 else None
    new_version = manifest_version(new_zip)
    initial_zip = old_zip or new_zip
    with ZipFile(initial_zip) as archive:
        archive.extractall(ext)
    initial_version = manifest_version(initial_zip)

    ctx = pw.chromium.launch_persistent_context(
        root / "profile",
        channel="chrome",
        headless=False,
        ignore_default_args=["--disable-extensions"],
        args=["--enable-unsafe-extension-debugging", "--force-renderer-accessibility"],
    )
    session = ctx.browser.new_browser_cdp_session()
    pid = next(
        entry["id"]
        for entry in session.send("SystemInfo.getProcessInfo")["processInfo"]
        if entry["type"] == "browser"
    )
    extid = session.send("Extensions.loadUnpacked", {"path": str(ext)})["id"]
    print("Chrome", ctx.browser.version, extid, "loaded", initial_version)
    worker = next(iter(ctx.service_workers), None) or ctx.wait_for_event("serviceworker")
    prefix = worker.url.rsplit("/", 1)[0]

    ctx.route(
        "https://*.example/**",
        lambda route: route.fulfill(content_type="text/html", body=FIXTURE),
    )

    info = ctx.new_page()
    info.goto("chrome://extensions/")
    dev = info.locator("#devMode")
    if not dev.evaluate("el => el.checked"):
        dev.click()
    info.locator(f'extensions-item[id="{extid}"]').wait_for(timeout=6000)

    def extension_version() -> str:
        return info.evaluate(
            "async id => (await chrome.developerPrivate.getExtensionInfo(id)).version",
            extid,
        )

    def wait_version(expected: str, timeout: float = 10.0) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if extension_version() == expected:
                return
            time.sleep(0.1)
        raise AssertionError(f"version did not become {expected}: {extension_version()}")

    def chrome_errors() -> list[str]:
        return info.evaluate(
            """async id => {
              const details = await chrome.developerPrivate.getExtensionInfo(id);
              return details.runtimeErrors.map(error => error.message);
            }""",
            extid,
        )

    def reload_button() -> None:
        info.bring_to_front()
        info.locator(f'extensions-item[id="{extid}"] #dev-reload-button').click(timeout=6000)

    def extension_page():
        page = ctx.new_page()
        page.goto(prefix + "/popup.html")
        return page

    def sync(page, paused: bool) -> None:
        result = page.evaluate(
            """async paused => {
              await chrome.storage.local.set({paused});
              const replies = await Promise.all(Array.from({length: 12}, () =>
                chrome.runtime.sendMessage({type: "CG_SYNC_PROTECTION"})));
              return replies.every(response => response && response.ok);
            }""",
            paused,
        )
        assert result, "CG_SYNC_PROTECTION failed"

    def inspect(kind: str, visible: bool = True) -> None:
        page = ctx.new_page()
        page.goto("https://synthetic.example/fixture")
        page.bring_to_front()
        if kind == "selection":
            page.locator("p").select_text()
        page.locator("p" if kind == "selection" else "a").click(
            button="right", position={"x": 35, "y": 10}
        )
        names = read_menu(pid)
        page.close()
        expected = MENU_NAMES[kind]
        assert names.count(expected) == int(visible), (kind, names)
        print(kind, names.count(expected))

    def both(stage: str, visible: bool = True) -> None:
        print(stage)
        inspect("selection", visible)
        inspect("link", visible)

    wait_version(initial_version)
    if old_zip:
        print("Before update:", chrome_errors())
        with ZipFile(new_zip) as archive:
            archive.extractall(ext)
        reload_button()
        wait_version(new_version)
        popup = extension_page()
        sync(popup, False)
        both(f"in-place update {initial_version} -> {new_version} with concurrent requests")
    else:
        popup = extension_page()
        sync(popup, False)
        both("fresh install with concurrent requests")

    sync(popup, True)
    both("paused", False)
    sync(popup, False)
    both("resumed")

    monitor = ctx.new_cdp_session(popup)
    versions: dict[str, str] = {}

    def changed(event) -> None:
        for item in event["versions"]:
            if item["scriptURL"] == worker.url:
                versions[item["versionId"]] = item["runningStatus"]

    monitor.on("ServiceWorker.workerVersionUpdated", changed)
    monitor.send("ServiceWorker.enable")
    deadline = time.time() + 5.0
    while time.time() < deadline and "running" not in versions.values():
        popup.wait_for_timeout(100)
    running = next((key for key, status in versions.items() if status == "running"), None)
    assert running is not None, versions
    monitor.send("ServiceWorker.stopWorker", {"versionId": running})
    for _ in range(50):
        if versions.get(running) == "stopped":
            break
        popup.wait_for_timeout(100)
    assert versions[running] == "stopped", versions
    assert popup.evaluate("chrome.runtime.sendMessage({type:'CG_GET_STATUS'}).then(r => r && r.ok)")
    both("service-worker restart")

    reload_button()
    wait_version(new_version)
    time.sleep(0.5)
    probe = extension_page()
    deadline = time.time() + 8.0
    while True:
        try:
            if probe.evaluate(
                """async expected => {
                  const response = await chrome.runtime.sendMessage({type: "CG_GET_STATUS"});
                  return Boolean(response && response.ok &&
                    chrome.runtime.getManifest().version === expected);
                }""",
                new_version,
            ):
                break
        except Exception:
            pass
        if time.time() > deadline:
            raise AssertionError("extension did not restart after reload")
        time.sleep(0.2)
    both("extension reload")

    errors = chrome_errors()
    print("Chrome runtime errors:", errors)
    assert not errors, errors
    print("No Chrome runtime errors")
    ctx.close()
