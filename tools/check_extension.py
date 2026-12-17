"""Run against the packaged extension in disposable Chrome for Testing profiles."""
import json
import os
import tempfile
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

from package_extension import package

FIXTURE = """<main id="main"><p>Please share your OTP now</p>
<a href="https://sbi-kyc.example/login">Test link</a></main>"""


def launch(p, profile, ext):
    ctx = p.chromium.launch_persistent_context(
        profile, channel=os.getenv("CG_BROWSER", "chrome"), headless=True,
        ignore_default_args=["--disable-extensions"],
        args=["--enable-unsafe-extension-debugging"],
    )
    ctx.browser.new_browser_cdp_session().send("Extensions.loadUnpacked", {"path": str(ext)})
    print("Browser", ctx.browser.version)
    return ctx


def check(p, root):
    ext = root / "extension"
    with ZipFile(package().with_name("cyberguardian-chrome.zip")) as archive:
        archive.extractall(ext)
    ctx = launch(p, root / "profile", ext)
    ctx.set_default_timeout(5000)
    worker = next(iter(ctx.service_workers), None) or ctx.wait_for_event("serviceworker")
    prefix = worker.url.rsplit("/", 1)[0]
    requests = []

    def fixture(route):
        requests.append(route.request.url)
        route.fulfill(content_type="text/html", body=FIXTURE)

    ctx.route("https://**/*", fixture)
    welcome = next((page for page in ctx.pages if page.url.endswith("/welcome.html")), None)
    if not welcome:
        welcome = ctx.wait_for_event("page", predicate=lambda page: page.url.endswith("/welcome.html"))
    welcome.click("#practice")
    expect(welcome.locator("#cg-shield-warning-host")).to_be_visible()
    welcome.keyboard.press("Escape")
    expect(welcome.locator("#cg-shield-warning-host")).to_have_count(0)
    if os.getenv("CG_BROWSER", "chrome") == "chrome":
        official = ctx.new_page()
        official.goto("https://cg-shield.vercel.app/fixture")
        assert official.evaluate("""async () => {
          const nonce = crypto.randomUUID();
          const r = await chrome.runtime.sendMessage("hiiinnhjkjjapkfanlbljeikoiddihni",
            {type:"CG_PRESENT", nonce});
          return r.nonce === nonce && r.type === "CG_PRESENT";
        }""")
        official.goto("https://example.org/fixture")
        assert not official.evaluate("Boolean(window.chrome?.runtime?.sendMessage)")
        worker.evaluate("chrome.action.openPopup()")
        assert worker.evaluate("chrome.runtime.getContexts({contextTypes:['POPUP']}).then(r=>r.length===1)")
        assert welcome.evaluate("chrome.extension.getViews({type:'popup'})[0].document.body.offsetWidth") <= 380
        official.close()
        requests.clear()
        print("Origin-restricted presence and Chrome action popup OK")
        # Send synthetic menu events through Chrome's real registered listener.
        for kind in ["link", "selection"]:
            with ctx.expect_page() as menu_page:
                worker.evaluate("""kind=>chrome.contextMenus.onClicked.dispatch({
                  menuItemId:'cg-shield-check-'+kind,linkUrl:'https://sbi-kyc.example/login',
                  selectionText:'Please share your OTP now'
                })""", kind)
            menu = menu_page.value
            expect(menu.locator("#finding-list")).to_contain_text("sbi" if kind == "link" else "OTP")
            assert "#" not in menu.url
            menu.close()
        print("Synthetic menu delivery through registered handlers OK")
    popup = ctx.new_page()
    popup.goto(prefix + "/popup.html")
    expect(popup.locator("#tab-site")).not_to_contain_text("Reading")
    print("Popup navigation ms", popup.evaluate("performance.getEntriesByType('navigation')[0].loadEventEnd"))
    print(popup.evaluate("navigator.userAgent"))
    assert not popup.evaluate("async()=> (await chrome.permissions.getAll()).origins.length")
    metrics = ctx.new_cdp_session(popup)
    metrics.send("Performance.enable")

    def sample():
        return {item["name"]: item["value"] for item in metrics.send("Performance.getMetrics")["metrics"]}

    initial = sample()
    popup.click("#preferences > summary")
    popup.click("#clear-activity")
    expect(popup.locator("#stat-scans")).to_have_text("0")
    popup.click("#manual summary")
    popup.fill("#message-text", "Please share your OTP now")
    popup.click("#check-message")
    expect(popup.locator("#result-summary")).to_contain_text("Suspicious")
    expect(popup.locator("#stat-suspicious")).to_have_text("1")
    popup.screenshot(path="verification/v4-popup.png", full_page=True)
    popup.click("#clear-activity")
    expect(popup.locator("#stat-scans")).to_have_text("0")
    popup.click("#clear-all")
    popup.fill("#message-text", "https://sbi-kyc.example/login")
    popup.click("#check-message")
    expect(popup.locator("#finding-list")).to_contain_text("sbi")
    final = sample()
    print("Two popup checks including automation and screenshot:",
          round((final["TaskDuration"] - initial["TaskDuration"]) * 1000, 2),
          "ms main-thread tasks;", int(final["JSHeapUsedSize"]), "bytes JS heap")
    assert "#" not in popup.url
    popup.click("#pause-protection")
    expect(popup.locator("#protection-state")).to_contain_text("paused")
    popup.click("#pause-protection")
    expect(popup.locator("#protection-state")).to_contain_text("Manual")
    popup.click("#toggle-protection")
    expect(popup.locator("#check-message")).to_be_disabled()
    popup.click("#toggle-protection")
    expect(popup.locator("#check-message")).to_be_enabled()
    popup.click("#open-assistant")
    expect(popup.locator("#assistant-status")).to_contain_text("opened")
    print(popup.inner_text("#assistant-status"))
    panel = ctx.new_page()
    ctx.set_offline(True)
    panel.goto(prefix + "/sidepanel.html")
    panel.fill("#assistant-question", "How can I report fraud?")
    panel.press("#assistant-question", "Enter")
    expect(panel.locator("#messages .assistant").last).to_contain_text("1930")
    panel.fill("#assistant-question", "What next?")
    panel.press("#assistant-question", "Enter")
    expect(panel.locator("#messages .assistant").last).to_contain_text("previous question")
    panel.click("#assistant-minimise")
    expect(panel.locator("#assistant-question")).not_to_be_visible()
    panel.click("#assistant-minimise")
    panel.fill("#assistant-question", "Please share your OTP now")
    panel.get_by_text("Check typed message", exact=False).click()
    expect(panel.locator("#messages .assistant").last).to_contain_text("Suspicious")
    panel.screenshot(path="verification/v4-assistant.png", full_page=True)
    panel.click("#assistant-clear")
    expect(panel.locator("#messages")).to_be_empty()
    ctx.set_offline(False)
    assert not requests
    print("Manual, link, offline assistant OK")
    assert not popup.evaluate("""async () => (await chrome.runtime.sendMessage({
      type:'CG_ENABLE_TAB_PROTECTION',tabId:1,origin:'https://web.whatsapp.com'})).ok""")
    ctx.close()
    # A separate fixture-only copy simulates already granted access, never shipped.
    manifest = ext / "manifest.json"
    data = json.loads(manifest.read_text())
    data["host_permissions"] = ["https://web.whatsapp.com/*", "https://messages.google.com/*", "https://mail.google.com/*"]
    manifest.write_text(json.dumps(data))
    ctx = launch(p, root / "fixtures", ext)
    ctx.set_default_timeout(5000)
    ctx.route("https://**/*", fixture)
    worker = next(iter(ctx.service_workers), None) or ctx.wait_for_event("serviceworker")
    first_run = next((page for page in ctx.pages if page.url.endswith("/welcome.html")), None)
    if not first_run:
        first_run = ctx.wait_for_event("page", predicate=lambda page: page.url.endswith("/welcome.html"))
    first_run.close()
    popup = ctx.pages[0]
    popup.goto(worker.url.rsplit("/", 1)[0] + "/popup.html")
    for host in ["web.whatsapp.com", "messages.google.com", "mail.google.com"]:
        origin = "https://" + host
        site = ctx.new_page()
        site.goto(origin + "/fixture")
        assert not site.locator("#cg-shield-watch-host").count()
        if host == "web.whatsapp.com" and os.getenv("CG_BROWSER","chrome") == "chrome":
            site.locator("p").select_text()
            site.bring_to_front()
            assert worker.evaluate("chrome.tabs.query({active:true,currentWindow:true}).then(t=>t[0].url)") == site.url
            worker.evaluate("chrome.action.openPopup()")
            def action(selector):
                return popup.evaluate("""selector=>{
                  const view = chrome.extension.getViews({type:'popup'})[0];
                  view.document.querySelector('#result').hidden=true;
                  view.document.querySelector(selector).click();
                  return new Promise((resolve,reject)=>{
                    const result=view.document.querySelector('#result');
                    const finish=()=>resolve(result.textContent);
                    if (!result.hidden) return finish();
                    new MutationObserver(finish).observe(result,{attributes:true});
                    setTimeout(()=>reject(new Error(view.document.body.innerText)),2500);
                  });
                }""", selector)
            assert "Structure only" in action("#check-url")
            assert "OTP" in action("#check-selection")
            print("Toolbar current URL and selected text with fixture host grant OK")
        popup.bring_to_front()
        granted = popup.evaluate("origin=>chrome.permissions.contains({origins:[origin+'/*']})", origin)
        assert granted, "Chrome requires interactive approval"
        popup.evaluate("origin=>chrome.storage.local.set({siteOrigins:[origin]})", origin)
        wait_registration(popup, 1)
        site.bring_to_front()
        site.reload()
        if host != "web.whatsapp.com":
            site.emulate_media(color_scheme="dark")
            site.add_style_tag(content="body { color: white; background: #151515 }")
            site.evaluate("""() => {
                const p = document.querySelector('p');
                const article = document.createElement('article');
                const span = document.createElement('span');
                span.textContent = p.textContent;
                p.replaceChildren(span);
                p.replaceWith(article);
                article.append(p);
            }""")
        site.locator("p").select_text()
        site.evaluate("document.dispatchEvent(new MouseEvent('mouseup'))")
        expect(site.locator("#cg-shield-selection-host")).to_be_visible()
        site.locator("#cg-shield-selection-host").click()
        expect(site.locator("#cg-shield-result-host")).to_be_attached()
        site.keyboard.press("Escape")
        if host.startswith("web"):
            site.locator("#cg-shield-watch-host").click()
            site.evaluate("document.querySelector('main').append(document.querySelector('a').cloneNode(true))")
            expect(site.get_by_text("CG: risky link")).to_have_count(1)
        else:
            expect(site.locator("#cg-shield-watch-host")).to_have_count(0)
        site.locator("a").first.click()
        warning = site.locator("#cg-shield-warning-host")
        expect(warning).to_be_visible()
        site.keyboard.press("Tab")
        site.keyboard.press("Enter")
        site.keyboard.press("Escape")
        expect(warning).to_have_count(0)
        assert all(url.endswith("/fixture") for url in requests)
        if host == "mail.google.com":
            site.locator("a").first.click()
            expect(warning).to_be_visible()
            site.keyboard.press("Tab")
            site.keyboard.press("Tab")
            with ctx.expect_page() as opened:
                site.keyboard.press("Enter")
            assistant = opened.value
            expect(assistant.locator("#assistant-status")).to_contain_text("Answered locally")
            assert "sbi-kyc" not in assistant.url
            assistant.close()
            site.bring_to_front()
        if host.startswith("messages"):
            site.locator("a").first.click()
            expect(warning).to_be_visible()
            site.keyboard.press("Shift+Tab")
            site.keyboard.press("Enter")
            expect(warning).to_be_visible()
            site.keyboard.press("Enter")
            site.wait_for_url("https://sbi-kyc.example/login")
            assert requests[-1] == site.url
            requests.clear()  # the confirmed synthetic navigation ends this case
        popup.evaluate("()=>chrome.storage.local.set({siteOrigins:[]})")
        expect(site.locator("#cg-shield-selection-host")).to_have_count(0)
        wait_registration(popup, 0)
        print(host, "synthetic selection, warning and site removal OK")
        site.close()
    assert "OTP" not in popup.evaluate("async()=>JSON.stringify(await chrome.storage.local.get())")
    ctx.close()


def wait_registration(page, count):
    for _ in range(50):
        if page.evaluate("async()=> (await chrome.scripting.getRegisteredContentScripts()).length") == count:
            return
        page.wait_for_timeout(100)
    raise AssertionError("Unexpected number of registered scripts")


if __name__ == "__main__":
    Path("verification").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder, sync_playwright() as driver:
        check(driver, Path(folder))
