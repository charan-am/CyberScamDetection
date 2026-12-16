import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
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
  assert.equal(web.version, "3.3.0");
  assert.equal(extension.version, "3.3.0");
  assert.match(gradle, /versionName = "3\.3\.0"/);
  assert.match(gradle, /versionCode = 6/);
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
