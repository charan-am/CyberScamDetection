import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  SPEC_VERSION,
  ENGINE_VERSION,
  MAX_TEXT_CHARS,
  STATUS_LABELS,
  analyseText,
  analyseUrl,
  canonicalCodes,
  urlShouldWarn,
} from "../analyzer.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "..", "..");
const spec = JSON.parse(
  fs.readFileSync(path.join(repoRoot, "shared", "protection-rules.v1.json"), "utf8"),
);
const fixtures = JSON.parse(
  fs.readFileSync(path.join(repoRoot, "shared", "synthetic-fixtures.json"), "utf8"),
);

test("engine version and status wording match the shared rule spec", () => {
  assert.equal(SPEC_VERSION, spec.spec_version);
  assert.equal(ENGINE_VERSION, spec.engine_version);
  assert.equal(MAX_TEXT_CHARS <= spec.max_text_chars, true);
  assert.equal(STATUS_LABELS.high, spec.status_labels.high);
  assert.equal(STATUS_LABELS.medium, spec.status_labels.medium);
  assert.equal(STATUS_LABELS.clean, spec.status_labels.clean);
  assert.match(STATUS_LABELS.clean, /not proof of safety/i);
});

test("every synthetic text fixture produces the expected canonical indicators", () => {
  for (const item of fixtures.text) {
    const result = analyseText(item.text, { channel: item.channel });
    const got = canonicalCodes(result.findings).sort();
    const want = [...item.expectCanonical].sort();
    assert.deepEqual(got, want, `${item.id} (channel ${item.channel})`);
    assert.equal(result.modelUsed, false);
    assert.equal(result.networkUsed, false);
    assert.equal(result.channel, item.channel === "url" ? "other" : item.channel);
  }
});

test("every synthetic URL fixture produces the expected canonical findings and warning flag", () => {
  for (const item of fixtures.url) {
    const result = analyseUrl(item.url);
    const got = canonicalCodes(result.findings).sort();
    const want = [...item.expectCanonical].sort();
    assert.deepEqual(got, want, item.id);
    assert.equal(result.warning, item.warning, `${item.id} warning`);
    assert.equal(result.modelUsed, false);
    assert.equal(result.networkUsed, false);
    if (result.warning) {
      assert.ok(result.statusLabel.length > 0);
      assert.ok(result.host.length > 0);
    }
  }
});

test("a single weak URL indicator never warns and link path words never trigger text rules", () => {
  assert.equal(urlShouldWarn([{ code: "long_host", severity: "low" }]), false);
  assert.equal(urlShouldWarn([{ code: "sensitive_path", severity: "low" }]), false);
  assert.equal(
    urlShouldWarn([
      { code: "long_host", severity: "low" },
      { code: "sensitive_path", severity: "low" },
      { code: "long_query", severity: "low" },
    ]),
    true,
  );

  const result = analyseText(
    "Your account will be blocked. Complete KYC update now at https://sbi-kyc-verify.example/login",
    { channel: "whatsapp" },
  );
  const codes = canonicalCodes(result.findings);
  assert.equal(codes.includes("credential_request"), false);
  assert.equal(codes.includes("banking_kyc"), true);
  assert.equal(codes.includes("link"), true);
  assert.equal(codes.includes("urgent_payment"), true);
});

test("plain customs and courier wording without impersonation does not fire the authority rule", () => {
  const result = analyseText("Your parcel is at customs. Pay the duty charge to release it.", {
    channel: "sms",
  });
  const codes = canonicalCodes(result.findings);
  assert.equal(codes.includes("digital_arrest"), false);
  assert.equal(codes.includes("parcel"), true);
});

test("the same input always returns the same canonical result", () => {
  const first = canonicalCodes(
    analyseText("Scan this QR code to receive your refund of Rs 500.", { channel: "whatsapp" }).findings,
  );
  const second = canonicalCodes(
    analyseText("Scan this QR code to receive your refund of Rs 500.", { channel: "whatsapp" }).findings,
  );
  assert.deepEqual(first, second);
});
