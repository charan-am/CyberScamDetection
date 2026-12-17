import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, statSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import test from "node:test";

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, "..");
const repo = resolve(root, "..");

function readJson(path) {
  return JSON.parse(readFileSync(path, "utf8"));
}

const statistics = readJson(resolve(root, "data/statistics.json"));
const advisories = readJson(resolve(root, "data/advisories.json"));
const videos = readJson(resolve(root, "data/videos.json"));

test("statistics use the verified official values", () => {
  const byId = Object.fromEntries(statistics.metrics.map((item) => [item.id, item]));
  assert.equal(byId.ncrp_complaints_2025.value, 2402579);
  assert.equal(byId.ncrp_complaints_2025.previous.value, 1918835);
  assert.equal(byId.ncrp_amount_2025.value, 22495);
  assert.equal(byId.ncrp_amount_2025.previous.value, 22848);
  assert.equal(byId.cfcfrms_saved.value, 11158);
  assert.equal(byId.cfcfrms_complaints.value, 3280000);
});

test("every trend arrow is computed from the two published values", () => {
  for (const metric of statistics.metrics) {
    if (!metric.previous || !metric.trend) continue;
    const expected = (Math.abs(metric.value - metric.previous.value) / metric.previous.value) * 100;
    assert.ok(Math.abs(expected - metric.trend.percent) < 0.1, metric.id);
    const direction = metric.value > metric.previous.value ? "up" : "down";
    assert.equal(metric.trend.direction, direction, metric.id);
  }
});

test("statistics and advisories only link to allow-listed official hosts", () => {
  for (const metric of statistics.metrics) {
    const url = new URL(metric.source.url);
    assert.equal(url.protocol, "https:");
    assert.equal(url.hostname, "www.pib.gov.in");
  }
  for (const item of advisories.items) {
    const url = new URL(item.url);
    assert.equal(url.protocol, "https:");
    assert.equal(url.hostname, "www.pib.gov.in");
    assert.ok(item.summary.length > 20);
    assert.ok(item.action.length > 20);
    assert.match(item.published, /^\d{4}-\d{2}-\d{2}$/);
  }
});

test("advisory ids are unique and the list is clearly not live", () => {
  const ids = advisories.items.map((item) => item.id);
  assert.equal(ids.length, new Set(ids).size);
  assert.match(advisories.note.toLowerCase(), /not a live/);
});

test("videos are official I4C MP4 files with a language basis", () => {
  assert.ok(videos.items.length >= 12);
  for (const item of videos.items) {
    assert.ok(["English", "Kannada", "Hindi"].includes(item.language), item.id);
    assert.match(item.src, /^https:\/\/i4c\.mha\.gov\.in\//);
    assert.match(item.src, /\.mp4$/i);
    assert.ok(item.language_basis.trim().length > 10, item.id);
    assert.ok(item.size_mb > 0);
    assert.equal(item.verified, true);
  }
  const languages = new Set(videos.items.map((item) => item.language));
  assert.deepEqual([...languages].sort(), ["English", "Hindi", "Kannada"]);
});

test("every video topic used by the data has a safety fallback", async () => {
  const source = readFileSync(resolve(root, "lib/videos.ts"), "utf8");
  for (const item of videos.items) {
    assert.ok(source.includes(`  ${item.topic}: {`) || source.includes(`  "${item.topic}": {`), item.topic);
  }
});

test("version metadata is consistent across web, extension and Android", () => {
  const web = readJson(resolve(root, "package.json"));
  const extension = readJson(resolve(repo, "browser-extension/manifest.json"));
  const gradle = readFileSync(resolve(repo, "android/app/build.gradle.kts"), "utf8");
  assert.equal(web.version, "4.0.0");
  assert.equal(extension.version, "4.1.0");
  assert.match(gradle, /versionName = "4\.0\.0"/);
  assert.match(gradle, /versionCode = 8/);
});

test("the four primary routes and their deep links still exist", () => {
  for (const route of ["page.tsx", "scan/page.tsx", "protection/page.tsx", "resources/page.tsx"]) {
    assert.ok(readFileSync(resolve(root, "app", route), "utf8").length > 200, route);
  }
  const header = readFileSync(resolve(root, "components/SiteHeader.tsx"), "utf8");
  for (const label of ['"/"', '"/scan"', '"/protection"', '"/resources"']) {
    assert.ok(header.includes(label), label);
  }
});

test("the Download Centre route and navigation entry exist", () => {
  const page = readFileSync(resolve(root, "app/download/page.tsx"), "utf8");
  assert.ok(page.includes("DownloadCentre"));
  const header = readFileSync(resolve(root, "components/SiteHeader.tsx"), "utf8");
  assert.ok(header.includes('"/download"'));
  const home = readFileSync(resolve(root, "app/page.tsx"), "utf8");
  assert.ok(home.includes('href="/download"'));
  assert.ok(home.includes("Download Extension"));
});

test("every release artifact exists and matches release.json size and SHA-256", () => {
  const release = readJson(resolve(root, "public/downloads/release.json"));
  assert.equal(release.version, "4.1.0");
  assert.equal(release.artifacts.android.version, "4.0.0");
  for (const module of ["analyzer.mjs", "assistant-kb.mjs"]) {
    assert.equal(readFileSync(resolve(root, "public/downloads", module), "utf8"),
      readFileSync(resolve(repo, "browser-extension", module), "utf8").replaceAll("\r\n", "\n"));
  }
  assert.ok(release.releaseLabel.toLowerCase().includes("developer preview"));
  const expected = ["chrome", "edge", "firefox", "brave", "android"];
  for (const key of expected) {
    const entry = release.artifacts[key];
    assert.ok(entry, key);
    const file = resolve(root, "public/downloads", entry.file);
    assert.ok(existsSync(file), entry.file);
    const bytes = readFileSync(file);
    assert.equal(statSync(file).size, entry.bytes, entry.file);
    assert.equal(createHash("sha256").update(bytes).digest("hex"), entry.sha256, entry.file);
    assert.ok(entry.bytes > 1000, entry.file);
  }
  const sums = readFileSync(resolve(root, "public/downloads/SHA256SUMS.txt"), "utf8");
  for (const key of expected) {
    const entry = release.artifacts[key];
    assert.ok(sums.includes(`${entry.sha256}  ${entry.file}`), entry.file);
  }
  assert.equal(release.artifacts.chrome.sha256, release.artifacts.edge.sha256);
  assert.equal(release.artifacts.chrome.sha256, release.artifacts.brave.sha256);
  assert.notEqual(release.artifacts.chrome.sha256, release.artifacts.firefox.sha256);
});
