"""Build the local review kit, load the exact store archive and capture real UI."""
import json
import os
import shutil
import tempfile
from pathlib import Path
from zipfile import ZipFile

from PIL import Image
from playwright.sync_api import expect, sync_playwright

from check_extension import launch
from package_extension import EXT, ROOT, build_zip, sha256_file


def main():
    version = json.loads((EXT / "manifest.json").read_bytes())["version"]
    kit = ROOT / "verification" / f"chrome-store-{version}"
    kit.mkdir(parents=True, exist_ok=True)
    archive = kit / f"CG-Smart-Protection-{version}.zip"
    build_zip(archive, "manifest.json", version, store=True)
    shutil.copyfile(ROOT / "docs/chrome-store/Submission.md", kit / "Submission.md")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, sync_playwright() as driver:
        directory = Path(temp) / "upload"
        with ZipFile(archive) as z:
            z.extractall(directory)
        manifest = json.loads((directory / "manifest.json").read_bytes())
        assert "key" not in manifest and len(manifest["description"]) <= 132
        shutil.copyfile(directory / "manifest.json", kit / "manifest.json")
        shutil.copytree(directory / "icons", kit / "icons", dirs_exist_ok=True)
        for size, path in manifest["icons"].items():
            with Image.open(directory / path) as icon:
                assert icon.size == (int(size), int(size))
        with Image.open(directory / manifest["icons"]["128"]) as logo:
            tile = Image.new("RGB", (440, 280), "#2563eb")
            tile.paste(logo, (156, 76), logo.convert("RGBA"))
            tile.save(kit / "promo-440x280.png")
        ctx = launch(driver, Path(temp) / "profile", directory)
        worker = next(iter(ctx.service_workers), None) or ctx.wait_for_event("serviceworker")
        prefix = worker.url.rsplit("/", 1)[0]
        page = ctx.new_page()
        page.set_viewport_size({"width":1280, "height":800})
        page.goto(prefix + "/welcome.html")
        page.screenshot(path=kit / "01-welcome.png")
        page.click("#practice")
        expect(page.locator("#cg-shield-warning-host")).to_be_visible()
        page.screenshot(path=kit / "02-practice.png")
        page.keyboard.press("Escape")
        page.goto(prefix + "/sidepanel.html")
        page.fill("#assistant-question", "Should I open this link?")
        page.press("#assistant-question", "Enter")
        expect(page.locator("#assistant-status")).to_contain_text("Answered locally")
        page.screenshot(path=kit / "03-guidance.png")
        page.goto(prefix + "/popup.html")
        page.set_viewport_size({"width":370,"height":600})
        page.locator("body").screenshot(path=kit / "popup-reference.png")
        page.click("#manual summary")
        page.fill("#message-text", "Please share your OTP now")
        page.click("#check-message")
        expect(page.locator("#finding-list")).to_contain_text("OTP")
        print("Chrome 1000 paired local checks, ms:", page.evaluate("""async () => {
          const {analyseText,analyseUrl}=await import('./analyzer.mjs');
          const text='Please share your OTP now. ' + 'message '.repeat(496);
          const times=[];
          for(let i=0;i<1000;i++){
            const start=performance.now();
            analyseText(text);
            analyseUrl('https://sbi-kyc.example/login');
            times.push(performance.now()-start);
          }
          times.sort((a,b)=>a-b);
          return {p50:times[499],p95:times[949],max:times[999]};
        }"""))
        base = os.getenv("CG_WEB", "https://cg-shield.vercel.app")
        assert page.goto(base + "/extension-privacy", wait_until="networkidle").ok
        expect(page.locator("main")).to_contain_text("Privacy & Permissions")
        (kit / "Privacy.txt").write_text(page.locator("main").inner_text(), encoding="utf8")
        ctx.close()
    digest = sha256_file(archive)
    (kit / "SHA256SUMS.txt").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(kit, digest)


if __name__ == "__main__":
    main()
