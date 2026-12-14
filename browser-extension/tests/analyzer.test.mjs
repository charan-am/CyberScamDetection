import test from "node:test";
import assert from "node:assert/strict";

import {
  analyseText,
  analyseUrl,
  displayHost,
  extractUrls,
  parseUrl,
} from "../analyzer.mjs";
import {
  buildHostedPayload,
  describeHostedRequest,
  formatHostedResponse,
  validateHostedEndpoint,
} from "../hosted.mjs";

test("URL: a hyphenated brand look-alike is flagged", () => {
  const report = analyseUrl("https://sbi-kyc-verify.example/login");
  assert.equal(report.valid, true);
  assert.equal(report.modelUsed, false);
  assert.equal(report.networkUsed, false);
  assert.equal(report.registeredDomain, "sbi-kyc-verify.example");
  assert.ok(report.findings.some((item) => item.code === "brand_lookalike"));
  assert.match(report.summary, /structural warning/i);
});

test("URL: the real brand domain is not flagged as a look-alike", () => {
  const report = analyseUrl("https://www.sbi.co.in/personal-banking");
  assert.ok(!report.findings.some((item) => item.code === "brand_lookalike"));
});

test("URL: HTTPS is never reported as a trust signal", () => {
  const report = analyseUrl("https://example.com/");
  assert.equal(report.https, true);
  assert.ok(!report.findings.some((item) => /safe|trusted/i.test(item.label)));
  assert.match(report.summary, /not a guarantee/i);
});

test("URL: raw IP literals and odd ports are flagged", () => {
  const report = analyseUrl("http://203.0.113.9:8080/login");
  const codes = report.findings.map((item) => item.code);
  assert.ok(codes.includes("ip_literal"));
  assert.ok(codes.includes("unusual_port"));
});

test("URL: punycode, credentials and heavy encoding are flagged", () => {
  const report = analyseUrl(
    "https://user:pass@xn--pple-43d.com/%252e%252e%252faccount",
  );
  const codes = report.findings.map((item) => item.code);
  assert.ok(codes.includes("credentials_in_url"));
  assert.ok(codes.includes("punycode"));
  assert.ok(codes.includes("encoded"));
});

test("URL: shorteners and excessive subdomains are flagged", () => {
  const report = analyseUrl("https://a.b.c.d.bit.ly/xyz");
  const codes = report.findings.map((item) => item.code);
  assert.ok(codes.includes("shortened"));
  assert.ok(codes.includes("many_subdomains"));
});

test("URL: a non-web scheme is flagged", () => {
  const report = analyseUrl("javascript://alert(1)");
  assert.ok(report.findings.some((item) => item.code === "non_web_scheme"));
});

test("URL: malformed and empty addresses are handled honestly", () => {
  const empty = analyseUrl("");
  assert.equal(empty.valid, false);
  assert.equal(empty.findings[0].code, "empty");

  const broken = analyseUrl("http://");
  assert.equal(broken.valid, false);
  assert.equal(broken.findings[0].code, "unparseable");
});

test("URL: hostile input is cleaned and never throws", () => {
  const report = analyseUrl("\u0000\u0007https://example.com/\u001b[31m");
  assert.equal(report.valid, true);
  assert.equal(report.host, "example.com");
});

test("URL: query strings are never echoed in findings", () => {
  const report = analyseUrl("https://example.com/?token=SECRET-9917");
  assert.ok(!JSON.stringify(report.findings).includes("SECRET-9917"));
});

test("text: OTP, urgency, prize and fee rules fire", () => {
  const report = analyseText(
    "URGENT: You won Rs 25,00,000. Pay a processing fee of Rs 6,500 and share your OTP within 24 hours.",
  );
  const codes = report.findings.map((item) => item.code);
  for (const code of ["otp_request", "urgency", "prize", "advance_fee", "money_amount"]) {
    assert.ok(codes.includes(code), code);
  }
  assert.equal(report.modelUsed, false);
  assert.match(report.summary, /strong warning signs/i);
});

test("text: authority, job, investment and KYC patterns are detected", () => {
  const cases = [
    ["A CBI officer says a digital arrest order is open.", "authority_pressure"],
    ["Work from home and earn Rs 5,000 daily, no experience.", "job_offer"],
    ["Guaranteed return on this forex trading tip.", "investment"],
    ["Complete your KYC to reactivate your account.", "banking_kyc"],
  ];
  for (const [text, code] of cases) {
    assert.ok(
      analyseText(text).findings.some((item) => item.code === code),
      code,
    );
  }
});

test("text: only the link host is retained as evidence", () => {
  const report = analyseText("Login at https://example.com/verify?token=SECRET-9917 now");
  const link = report.findings.find((item) => item.code === "link");
  assert.equal(link.evidence, "example.com");
  assert.deepEqual(report.urlHosts, ["example.com"]);
  assert.ok(!JSON.stringify(report).includes("SECRET-9917"));
});

test("text: findings are sorted by severity", () => {
  const report = analyseText("Urgent: share your OTP with the CBI officer");
  const ranks = report.findings.map((item) =>
    ({ high: 3, medium: 2, low: 1, info: 0 })[item.severity],
  );
  assert.deepEqual(ranks, [...ranks].sort((a, b) => b - a));
});

test("text: harmless bank, interview and salary alerts are not flagged", () => {
  const routine = [
    "Rs 2,500 debited from A/c XX1234 on 01-01. Available balance Rs 10,000.",
    "Your salary of Rs 50,000 was credited to your account. Thank you.",
    "Interview scheduled tomorrow at 10 AM for the software engineer role. Please carry your resume.",
  ];
  for (const text of routine) {
    const report = analyseText(text);
    assert.equal(report.valid, true);
    assert.deepEqual(report.findings, [], text);
    assert.match(report.summary, /not proof/i);
  }
});

test("text: UPI collect, QR, customer care, loan, marketplace, scheme, romance and parcel rules", () => {
  const cases = [
    ["You have a pending collect request on GPay. Approve the UPI request.", "upi_payment"],
    ["Scan this QR code to receive your refund of Rs 500.", "qr_request"],
    [
      "Amazon customer care helpline: install AnyDesk for support and get your refund.",
      "customer_care",
    ],
    [
      "Pre-approved personal loan approved. Pay the processing fee for disbursal.",
      "loan",
    ],
    [
      "OLX buyer here. Scan this QR for the courier charge and send a screenshot.",
      "marketplace",
    ],
    [
      "PM Kisan government scheme: pay the registration fee and share OTP to apply.",
      "government_scheme",
    ],
    [
      "My dear, I love you. I am stranded and need money for a hospital emergency.",
      "romance_emergency",
    ],
    [
      "Your courier parcel is held at customs. Pay the duty charge to release it.",
      "parcel",
    ],
  ];
  for (const [text, code] of cases) {
    assert.ok(
      analyseText(text).findings.some((item) => item.code === code),
      `${code} for ${text}`,
    );
  }
});

test("hosted: only a public HTTPS endpoint is accepted", () => {
  assert.equal(validateHostedEndpoint("").ok, false);
  assert.equal(validateHostedEndpoint("http://api.example.com/v3/scan").ok, false);
  assert.equal(validateHostedEndpoint("https://127.0.0.1/v3/scan").ok, false);
  assert.equal(validateHostedEndpoint("https://localhost/v3/scan").ok, false);
  assert.equal(
    validateHostedEndpoint("https://user:pass@api.example.com/v3/scan").ok,
    false,
  );
  const good = validateHostedEndpoint("https://api.example.com");
  assert.equal(good.ok, true);
  assert.match(good.endpoint, /\/v3\/scan$/);
});

test("hosted: the preview shows the exact bounded body", () => {
  const built = buildHostedPayload("whatsapp", "x".repeat(5000));
  assert.equal(built.truncated, true);
  assert.equal(built.payload.text.length, 4000);
  assert.equal(built.payload.consent_reputation, false);
  const preview = describeHostedRequest(
    "https://api.example.com/v3/scan",
    built.payload,
  );
  assert.ok(preview.startsWith("POST https://api.example.com/v3/scan"));
  assert.ok(preview.includes('"kind": "whatsapp"'));
  assert.ok(preview.includes("Cookies and credentials: omitted"));
});

test("hosted: response formatting never invents a probability", () => {
  const formatted = formatHostedResponse({
    indicators: [
      { label: "Asks for an OTP", detail: "No bank asks.", severity: "high", evidence: ["otp"] },
    ],
    safety_actions: ["Do not share the code."],
    uncertainty: { summary: "Rules only." },
  });
  assert.equal(formatted.findings.length, 1);
  assert.equal(formatted.findings[0].label, "Asks for an OTP");
  assert.equal(formatted.actions[0], "Do not share the code.");
  assert.ok(!JSON.stringify(formatted).includes("probability"));
  assert.equal(formatHostedResponse(null).findings.length, 0);
});

test("text: benign and empty messages never claim safety", () => {
  const benign = analyseText("I will be home late tonight, please start dinner.");
  assert.equal(benign.valid, true);
  assert.equal(benign.findings.length, 0);
  assert.match(benign.summary, /not proof/i);

  const empty = analyseText("   ");
  assert.equal(empty.valid, false);
  assert.equal(empty.findings.length, 0);
});

test("text: control characters are stripped before matching", () => {
  const report = analyseText("my OTP\u0000 was stolen");
  assert.ok(report.findings.some((item) => item.code === "otp_request"));
});

test("text: no output ever carries a probability or a model result", () => {
  for (const report of [
    analyseText("share your OTP"),
    analyseUrl("https://example.com/login"),
  ]) {
    assert.equal(report.modelUsed, false);
    assert.equal(report.networkUsed, false);
    assert.ok(!("probability" in report));
    assert.ok(!("score" in report));
  }
});

test("helpers: URL extraction and host display are bounded", () => {
  const urls = extractUrls(
    "A https://example.com/a and https://example.com/a and www.test.in/b.",
  );
  assert.equal(urls.length, 2);
  assert.equal(displayHost("example.com/a"), "example.com");
  assert.equal(parseUrl("not a url"), null);
  assert.equal(displayHost(""), "");
});
