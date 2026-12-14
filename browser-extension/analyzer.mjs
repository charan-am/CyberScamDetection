/*
 * Local, rule-based analysis for the browser extension.
 *
 * There is no network code in this file and no machine-learning model. The SMS
 * model shipped with the Streamlit app is trained on English SMS only, so the
 * extension must not pretend to score WhatsApp messages, e-mail or URLs.
 *
 * Every function is pure and defensive: it never throws on hostile input.
 */

const BRANDS = [
  "sbi",
  "statebank",
  "hdfc",
  "icici",
  "axis",
  "kotak",
  "paytm",
  "phonepe",
  "gpay",
  "googlepay",
  "amazon",
  "flipkart",
  "netflix",
  "irctc",
  "epfo",
  "incometax",
  "uidai",
  "rbi",
  "npci",
];

const SHORTENERS = [
  "bit.ly",
  "tinyurl.com",
  "t.co",
  "goo.gl",
  "ow.ly",
  "is.gd",
  "buff.ly",
  "rebrand.ly",
  "cutt.ly",
  "shorturl.at",
];

const SUSPICIOUS_WORDS = [
  "login",
  "signin",
  "verify",
  "verification",
  "kyc",
  "update",
  "secure",
  "account",
  "wallet",
  "refund",
  "reward",
  "gift",
  "prize",
  "lottery",
  "winner",
  "urgent",
  "blocked",
  "suspend",
];

const OTP_RE = /\b(otp|one[-\s]?time\s+(?:password|code|pin)|verification\s+code|auth(?:entication)?\s+code)\b/i;
const PIN_RE = /\b(?:upi\s+)?pin\b|\bmpin\b|\bpassword\b/i;
const URGENCY_RE =
  /\b(urgent(?:ly)?|immediately|within\s+\d+\s*(?:hours?|minutes?)|last\s+chance|final\s+notice|account\s+(?:will\s+be\s+)?(?:blocked|suspended|closed))\b/i;
const PRIZE_RE =
  /\b(won|winner|lottery|lucky\s+draw|prize|reward|gift\s+card|cashback)\b/i;
const FEE_RE =
  /\b(processing\s+fee|registration\s+fee|delivery\s+fee|customs\s+(?:duty|fee)|security\s+deposit|advance\s+payment)\b/i;
const AUTHORITY_RE =
  /\b(cbi|police|cyber\s+cell|customs|income\s+tax|trai|rbi|enforcement\s+directorate|digital\s+arrest|court\s+notice)\b/i;
const JOB_RE =
  /\b(work\s+from\s+home|part[-\s]?time\s+job|daily\s+(?:income|payout)|earn\s+(?:rs\.?|inr|₹)|no\s+experience)\b/i;
const INVEST_RE =
  /\b(investment|trading\s+tip|guaranteed\s+return|double\s+your\s+money|crypto\s+profit|forex\s+signal)\b/i;
const KYC_RE =
  /\b(kyc|know\s+your\s+customer|re[-\s]?activate|update\s+your\s+(?:account|details)|pan\s+card\s+link)\b/i;
const UPI_RE =
  /\b(upi|gpay|google\s+pay|phonepe|paytm|collect\s+request|payment\s+request|upi\s+id|vpa)\b/i;
const UPI_PUSH_RE =
  /\b(collect\s+request|payment\s+request|approve\s+(?:the|this)?\s*(?:request|payment)|scan\s+(?:this|the)\s+qr|send\s+money|pay\s+(?:now|to|the)|requesting\s+money)\b/i;
const QR_RE = /\b(qr|qr\s+code)\b/i;
const QR_RECEIVE_RE = /\b(receive|refund|cashback|reward|verify|verification)\b/i;
const SCAN_RE = /\b(scan|scanning)\b/i;
const CUSTOMER_CARE_RE =
  /\b(customer\s+care|customer\s+support|helpline|toll[-\s]?free|support\s+executive)\b/i;
const REMOTE_ACCESS_RE =
  /\b(anydesk|teamviewer|screen\s+sharing|remote\s+access|quick\s+support)\b/i;
const CARE_RECOVERY_RE = /\b(refund|blocked|suspended|install|download)\b/i;
const LOAN_RE =
  /\b(pre[-\s]?approved\s+loan|instant\s+loan|personal\s+loan|loan\s+approved|loan\s+disbursal|cibil\s+score)\b/i;
const LOAN_TRIGGER_RE = /\b(processing|advance|deposit|whatsapp|telegram|link|fee)\b/i;
const MARKETPLACE_RE =
  /\b(olx|quikr|facebook\s+marketplace|marketplace|buyer|seller|army\s+officer|order\s+id)\b/i;
const MARKETPLACE_TRIGGER_RE = /\b(advance|token|courier|screenshot|qr|otp)\b/i;
const GOV_SCHEME_RE =
  /\b(pm\s*kisan|pm-kisan|ayushman|ujjwala|ration\s+card|government\s+scheme|subsidy|yojana|scholarship|beneficiary)\b/i;
const ROMANCE_RE = /\b(i\s+love\s+you|my\s+dear|soulmate|my\s+love|met\s+online)\b/i;
const EMERGENCY_RE = /\b(emergency|hospital|accident|surgery|customs|gift|stranded|visa)\b/i;
const MONEY_WORDS_RE =
  /\b(money|transfer|send|gift\s+card|crypto|bitcoin|western\s+union)\b/i;
const PARCEL_RE =
  /\b(parcel|courier|shipment|consignment|delivery\s+failed|delivery\s+attempt|india\s+post|speed\s+post)\b/i;
const PARCEL_TRIGGER_RE =
  /\b(customs|duty|fee|charge|pay|payment|address|link|held|seized|blocked|failed|reschedule)\b/i;
const ROUTINE_ACTIVITY_RE = /\b(debited|credited|withdrawn|spent|balance|txn|transaction)\b/i;
const ROUTINE_ANCHOR_RE = /\b(a\/c|account|card|bank)\b/i;

const URL_RE = /(?:https?:\/\/|www\.)[^\s<>"']+/gi;
const AMOUNT_RE = /(?:rs\.?|inr|₹)\s?\d[\d,]*(?:\.\d{1,2})?/gi;

/* A tiny public-suffix approximation for the markets this project serves.
 * It only needs to keep the real registrable domain visible; it is not a
 * general-purpose suffix list. */
const MULTI_PART_SUFFIXES = [
  "co.in",
  "org.in",
  "net.in",
  "gov.in",
  "ac.in",
  "nic.in",
  "co.uk",
  "org.uk",
  "com.au",
  "co.jp",
  "co.za",
];

function registeredDomainOf(labels) {
  const count = labels.length;
  if (count >= 3 && MULTI_PART_SUFFIXES.includes(labels.slice(-2).join("."))) {
    return labels.slice(-3).join(".");
  }
  return count >= 2 ? labels.slice(-2).join(".") : labels.join(".");
}

function cleanText(value) {
  if (typeof value !== "string") return "";
  return value.replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, " ").trim();
}

function extractUrls(text) {
  const cleaned = cleanText(text);
  const matches = cleaned.match(URL_RE) || [];
  return [...new Set(matches.map((item) => item.replace(/[.,;:!?)\]}]+$/, "")))].slice(0, 10);
}

function parseUrl(raw) {
  const value = cleanText(raw);
  if (!value) return null;
  const withScheme = /^[a-z][a-z0-9+.-]*:\/\//i.test(value) ? value : "https://" + value;
  try {
    const parsed = new URL(withScheme);
    return parsed;
  } catch {
    return null;
  }
}

function displayHost(raw) {
  const parsed = parseUrl(raw);
  if (!parsed) return "";
  return parsed.hostname.toLowerCase().slice(0, 120);
}

function analyseUrl(raw) {
  const value = cleanText(raw);
  const findings = [];
  const parsed = parseUrl(value);

  if (!value) {
    return {
      kind: "url",
      valid: false,
      checkedValue: false,
      findings: [
        {
          code: "empty",
          label: "No address was supplied",
          severity: "info",
          detail: "Paste a link to check its structure. Nothing was opened.",
        },
      ],
      summary: "Nothing was checked.",
      modelUsed: false,
      networkUsed: false,
    };
  }

  if (!parsed) {
    findings.push({
      code: "unparseable",
      label: "This is not a well-formed web address",
      severity: "medium",
      detail: "A malformed address cannot be assessed. Do not open it to find out.",
    });
    return {
      kind: "url",
      valid: false,
      checkedValue: false,
      findings,
      summary: "The address could not be parsed; treat it as untrusted.",
      modelUsed: false,
      networkUsed: false,
    };
  }

  const protocol = parsed.protocol.toLowerCase();
  const host = parsed.hostname.toLowerCase();
  const labels = host.split(".").filter(Boolean);
  const registeredDomain = registeredDomainOf(labels);

  if (protocol !== "http:" && protocol !== "https:") {
    findings.push({
      code: "non_web_scheme",
      label: "Not a normal web link",
      severity: "medium",
      detail: `The scheme is ${protocol.replace(":", "")}. Unexpected schemes can launch another app.`,
    });
  }

  if (parsed.username || parsed.password) {
    findings.push({
      code: "credentials_in_url",
      label: "The address embeds a username or password",
      severity: "high",
      detail: "Everything before the @ is not the real site. The host that follows is the one that would load.",
    });
  }

  if (host.startsWith("[") || /^\d{1,3}(?:\.\d{1,3}){3}$/.test(host)) {
    findings.push({
      code: "ip_literal",
      label: "A raw IP address is used instead of a domain name",
      severity: "medium",
      detail: "Banks and government services publish named domains, not bare IP addresses.",
    });
  }

  if (host.includes("xn--")) {
    findings.push({
      code: "punycode",
      label: "The domain uses an encoded international name",
      severity: "high",
      detail: "Punycode can render as look-alike letters. Read the decoded domain before trusting it.",
    });
  }

  if (parsed.port && parsed.port !== "80" && parsed.port !== "443") {
    findings.push({
      code: "unusual_port",
      label: `The link uses port ${parsed.port}`,
      severity: "medium",
      detail: "Consumer banking and government sites normally use the default HTTPS port.",
    });
  }

  if (labels.length > 4) {
    findings.push({
      code: "many_subdomains",
      label: "The address stacks many subdomains",
      severity: "low",
      detail: `The registered domain is ${registeredDomain}. Text before it can be chosen freely.`,
    });
  }

  if (host.length > 60) {
    findings.push({
      code: "long_host",
      label: "The hostname is unusually long",
      severity: "low",
      detail: "Long hosts make it hard to see the real domain on a phone screen.",
    });
  }

  const brandInSubdomain = BRANDS.find((brand) => {
    if (registeredDomain.split(".")[0] === brand) return false;
    return host.includes(brand);
  });
  if (brandInSubdomain) {
    findings.push({
      code: "brand_lookalike",
      label: `The address mentions “${brandInSubdomain}” outside its real domain`,
      severity: "high",
      detail: `The registered domain here is ${registeredDomain}. A brand name in a subdomain or hyphenated host does not make it official.`,
    });
  }

  if (SHORTENERS.includes(registeredDomain) || SHORTENERS.includes(host)) {
    findings.push({
      code: "shortened",
      label: "This is a link shortener",
      severity: "medium",
      detail: "The destination is hidden until it is opened. Ask the sender for the full address instead.",
    });
  }

  const loweredPath = `${parsed.pathname}${parsed.search}`.toLowerCase();
  const pathWords = SUSPICIOUS_WORDS.filter((word) => loweredPath.includes(word));
  if (pathWords.length >= 2) {
    findings.push({
      code: "sensitive_path",
      label: "The path asks for account or verification actions",
      severity: "low",
      detail: "Words in the path do not prove who owns the site. Check the registered domain instead.",
    });
  }

  if (parsed.search.length > 180) {
    findings.push({
      code: "long_query",
      label: "The link carries a long query string",
      severity: "low",
      detail: "Long parameters often carry tracking or redirect data. They can also hide the real destination.",
    });
  }

  if ((value.match(/%[0-9a-f]{2}/gi) || []).length >= 3) {
    findings.push({
      code: "encoded",
      label: "The link contains heavy percent-encoding",
      severity: "medium",
      detail: "Encoding can disguise the destination and the page path.",
    });
  }

  // HTTPS is deliberately never reported as a positive trust signal.
  const high = findings.filter((item) => item.severity === "high").length;
  const medium = findings.filter((item) => item.severity === "medium").length;
  let summary;
  if (high > 0) {
    summary = "At least one strong structural warning was found. Do not sign in or pay through this link.";
  } else if (medium > 0 || findings.length > 0) {
    summary = "Some structural warnings were found. Verify the registered domain through an official channel.";
  } else {
    summary = "No structural warning was found. This is not a guarantee that the site is safe.";
  }

  return {
    kind: "url",
    valid: true,
    checkedValue: true,
    host,
    registeredDomain,
    https: protocol === "https:",
    findings,
    summary,
    modelUsed: false,
    networkUsed: false,
  };
}

function severityRank(severity) {
  return { high: 3, medium: 2, low: 1, info: 0 }[severity] || 0;
}

function analyseText(raw) {
  const text = cleanText(raw);
  const findings = [];
  const urls = extractUrls(text);

  if (!text) {
    return {
      kind: "text",
      valid: false,
      findings: [],
      urlHosts: [],
      summary: "Paste a message to check it.",
      modelUsed: false,
      networkUsed: false,
    };
  }

  const add = (code, label, severity, detail, evidence) =>
    findings.push({ code, label, severity, detail, evidence: evidence || "" });

  const amounts = text.match(AMOUNT_RE) || [];

  const routineAlert =
    ROUTINE_ACTIVITY_RE.test(text) &&
    ROUTINE_ANCHOR_RE.test(text) &&
    !urls.length &&
    !OTP_RE.test(text) &&
    !PIN_RE.test(text) &&
    !FEE_RE.test(text) &&
    !PRIZE_RE.test(text) &&
    !AUTHORITY_RE.test(text) &&
    !CUSTOMER_CARE_RE.test(text) &&
    !QR_RE.test(text) &&
    !REMOTE_ACCESS_RE.test(text) &&
    !JOB_RE.test(text) &&
    !INVEST_RE.test(text) &&
    !LOAN_RE.test(text) &&
    !GOV_SCHEME_RE.test(text) &&
    !ROMANCE_RE.test(text);

  if (routineAlert) {
    return {
      kind: "text",
      valid: true,
      findings: [],
      urlHosts: [],
      summary:
        "This looks like a routine bank or transaction alert, and no scam rule fired. That is not proof that the message is safe.",
      modelUsed: false,
      networkUsed: false,
    };
  }

  if (OTP_RE.test(text)) {
    add(
      "otp_request",
      "Asks for an OTP, verification code or PIN",
      "high",
      "No genuine bank, delivery company or government office needs your OTP. Sharing it can authorise a transfer.",
    );
  }

  if (PIN_RE.test(text)) {
    add(
      "credential_request",
      "Asks for a password or PIN",
      "high",
      "Legitimate services never ask for your password or UPI PIN over a message or call.",
    );
  }

  if (URGENCY_RE.test(text)) {
    add(
      "urgency",
      "Uses urgency or a deadline",
      "medium",
      "Urgency is used to stop you checking through an independent channel.",
    );
  }

  if (PRIZE_RE.test(text)) {
    add(
      "prize",
      "Claims you won a prize, lottery or reward",
      "medium",
      "A prize that requires payment or personal details first is a common advance-fee pattern.",
    );
  }

  if (FEE_RE.test(text)) {
    add(
      "advance_fee",
      "Asks for an advance or processing fee",
      "high",
      "Paying a fee to release money or a parcel is a classic advance-fee fraud.",
    );
  }

  if (AUTHORITY_RE.test(text)) {
    add(
      "authority_pressure",
      "Invokes police, customs, tax or other authority",
      "medium",
      "Real agencies do not demand payment or OTPs over a call or messaging app. Verify on an official number.",
    );
  }

  if (JOB_RE.test(text)) {
    add(
      "job_offer",
      "Promises easy income or a work-from-home job",
      "medium",
      "Genuine employers do not ask candidates to pay a joining or training fee.",
    );
  }

  if (INVEST_RE.test(text)) {
    add(
      "investment",
      "Promises investment returns or trading tips",
      "medium",
      "Guaranteed high returns are a warning sign. Check the entity on SEBI's register.",
    );
  }

  if (KYC_RE.test(text)) {
    add(
      "banking_kyc",
      "Mentions KYC, reactivation or account details",
      "low",
      "Use the bank's own app or the number printed on your card. Do not use a link from the message.",
    );
  }

  if (UPI_RE.test(text) && UPI_PUSH_RE.test(text)) {
    add(
      "upi_payment",
      "Pushes a UPI payment, collect request or QR payment",
      "high",
      "A collect request takes money out when approved. Check the payee inside your own UPI app, not from this message.",
    );
  }

  if (QR_RE.test(text) && SCAN_RE.test(text) && QR_RECEIVE_RE.test(text)) {
    add(
      "qr_request",
      "Asks you to scan a QR code to receive or verify something",
      "high",
      "Scanning a payment QR sends money out; it does not receive money. Refunds never need a QR scan.",
    );
  }

  if (CUSTOMER_CARE_RE.test(text) && (REMOTE_ACCESS_RE.test(text) || CARE_RECOVERY_RE.test(text))) {
    add(
      "customer_care",
      "Uses a customer-care pretext with a remote-access or refund step",
      "high",
      "Real support does not ask for screen sharing, remote access or an OTP. Use the number printed in your own app.",
    );
  }

  if (LOAN_RE.test(text) && (FEE_RE.test(text) || LOAN_TRIGGER_RE.test(text))) {
    add(
      "loan",
      "Offers a pre-approved or instant loan and asks for a fee",
      "medium",
      "Genuine lenders do not charge an advance fee to release a loan. Check the lender on the RBI register.",
    );
  }

  if (MARKETPLACE_RE.test(text) && (QR_RE.test(text) || OTP_RE.test(text) || MARKETPLACE_TRIGGER_RE.test(text))) {
    add(
      "marketplace",
      "Uses a marketplace buyer or seller pretext with a QR, OTP or advance payment",
      "medium",
      "A buyer does not need your OTP or a QR scan to pay you. Keep the sale inside the platform.",
    );
  }

  if (GOV_SCHEME_RE.test(text) && (FEE_RE.test(text) || OTP_RE.test(text) || urls.length)) {
    add(
      "government_scheme",
      "Uses a government scheme or subsidy pretext with a fee, OTP or link",
      "medium",
      "Check schemes only on the official portal. A fee to receive a benefit is a warning sign.",
    );
  }

  if (ROMANCE_RE.test(text) && EMERGENCY_RE.test(text) && (MONEY_WORDS_RE.test(text) || amounts.length)) {
    add(
      "romance_emergency",
      "Combines an online relationship with an emergency money request",
      "high",
      "Verify the person through a channel you already trust before paying. A photo or video call can be reused.",
    );
  }

  if (PARCEL_RE.test(text) && PARCEL_TRIGGER_RE.test(text)) {
    add(
      "parcel",
      "Uses a parcel or courier pretext with a fee or link",
      "medium",
      "Track a parcel only in the courier's official app. Do not pay a fee from a message link.",
    );
  }

  if (amounts.length && (FEE_RE.test(text) || PRIZE_RE.test(text))) {
    add(
      "money_amount",
      "A specific amount is attached to the request",
      "medium",
      "A precise figure adds false credibility. Treat any payment request as unverified.",
      amounts[0].slice(0, 24),
    );
  }

  if (urls.length) {
    add(
      "link",
      "Contains a web link",
      "info",
      `The link is not opened here. Host: ${displayHost(urls[0]) || "unparseable"}. Check the registered domain separately.`,
      displayHost(urls[0]),
    );
  }

  const strong = findings.filter((item) => item.severity === "high").length;
  const medium = findings.filter((item) => item.severity === "medium").length;
  const summary =
    strong > 0
      ? "Strong warning signs were found. Do not share codes or money; verify through an official channel."
      : medium > 0
        ? "Some warning signs were found. Pause and verify independently before acting."
        : findings.length
          ? "Only weak or informational signs were found. No rule can prove a message is safe."
          : "No known rule fired. This is not proof that the message is genuine.";

  findings.sort((a, b) => severityRank(b.severity) - severityRank(a.severity));

  return {
    kind: "text",
    valid: true,
    findings,
    urlHosts: urls.map((item) => displayHost(item)).filter(Boolean),
    summary,
    modelUsed: false,
    networkUsed: false,
  };
}

export {
  analyseText,
  analyseUrl,
  cleanText,
  displayHost,
  extractUrls,
  parseUrl,
  severityRank,
};
