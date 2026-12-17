/*
 * Local, rule-based analysis for the CG Shield browser extension (V3.4).
 *
 * There is no network code in this file and no machine-learning model. The SMS
 * model shipped with the Streamlit app is trained on English SMS only, so the
 * extension must not pretend to score WhatsApp messages, e-mail or URLs.
 *
 * The rule identifiers and status wording follow shared/protection-rules.v1.json.
 * Every function is pure and defensive: it never throws on hostile input.
 */

const SPEC_VERSION = "1.0.0";
const ENGINE_VERSION = "cg-local-rules-1.1.0";
const MAX_TEXT_CHARS = 4000;

const CHANNELS = ["sms", "whatsapp", "email", "other", "url"];
const CHANNEL_LABELS = {
  sms: "SMS",
  whatsapp: "WhatsApp",
  email: "E-mail",
  other: "Other text",
  url: "Link",
};

const STATUS_LABELS = {
  high: "Suspicious indicators detected. Exercise caution.",
  medium: "Some suspicious indicators detected. Verify before acting.",
  clean: "No suspicious indicators detected by this check. This is not proof of safety.",
};

const LIMITATIONS = [
  "Rule-based indicators are not proof that a message is fraudulent and do not prove a message is safe.",
  "The trained English SMS model is not used by this local rule engine and is not validated on WhatsApp, email or URL.",
  "Links are parsed as text only; reputation is not checked and HTTPS does not prove trust.",
  "English patterns only in the local engine; other languages are not validated.",
];

const RULE_ADVICE = {
  otp_request: "Do not share the OTP, PIN, password or any account access code with anyone. Genuine organisations do not ask for these.",
  credential_request: "Never enter or share your password, PIN, CVV, card number or account credentials after following a link or message.",
  urgency: "Urgency is used to stop you checking. Pause and verify the sender through an official channel you already trust.",
  prize: "A genuine prize does not need a processing fee, tax, OTP or bank details first. Do not pay to receive a prize.",
  advance_fee: "Paying a fee to release money, a prize, a loan or a parcel is a classic advance-fee fraud.",
  authority_pressure: "Real agencies do not demand payment or OTPs over a call or messaging app. Verify on an official number.",
  job_offer: "Genuine employers do not ask candidates to pay a registration, training or deposit fee. Do not pay to get a job.",
  investment: "Guaranteed high returns do not exist. Check whether the entity is registered with SEBI or the relevant regulator.",
  banking_kyc: "Open your bank's official app or call the number printed on your card. Do not use a link in the message.",
  upi_payment: "A collect request can take money out when approved. Check the payee inside your own UPI app; receiving money never needs a PIN or QR scan.",
  qr_request: "Scanning a payment QR sends money out; it does not receive money. Refunds never need a QR scan.",
  customer_care: "Real support does not ask for screen sharing, remote access or an OTP. Use the number printed in your own app.",
  loan: "Genuine lenders do not charge an advance fee to release a loan. Check the lender on the RBI register.",
  marketplace: "A buyer does not need your OTP or a QR scan to pay you. Keep the sale inside the marketplace app.",
  government_scheme: "Check schemes only on the official portal. A fee to receive a benefit is a warning sign.",
  romance_emergency: "Verify the person through a channel you already trust before paying. A photo or video call can be reused.",
  parcel: "Track a parcel only in the courier's official app. Do not pay a fee from a message link.",
  money_amount: "A precise figure adds false credibility. Treat any payment request as unverified.",
  link: "Do not open an unexpected link. Open the official app or type the organisation's known address yourself.",
};

const RULE_LIMITATIONS = {
  otp_request: "Matching checks for a request verb near a sensitive code word and ignores clear negated advice; it cannot prove who sent the message.",
  credential_request: "Checks for credential words with an action verb and ignores clear negated advice; it cannot verify a sender.",
  link: "The link is parsed as text only, is never opened or fetched, and its reputation is not checked.",
};

const CANONICAL_ALIASES = {
  urgency: "urgent_payment",
  job_offer: "job",
  authority_pressure: "digital_arrest",
  embedded_credentials: "credentials_in_url",
  ip_address: "ip_literal",
};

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

const NEGATION_RE = /\b(?:do not|don't|never|without|no need to|not required to)\b/i;
const OTP_RE = /\b(otp|one[-\s]?time\s+(?:password|code|pin)|verification\s+code|auth(?:entication)?\s+code)\b/i;
const CREDENTIAL_TERMS_RE =
  /\b(?:password|login|log\s+in|username|user\s+id|cvv|card\s+number|pin|aadhaar\s+number|pan\s+number)\b/i;
const CREDENTIAL_ACTION_RE = /\b(?:enter|submit|share|send|provide|confirm|update|verify)\b/i;
const URGENCY_RE =
  /\b(urgent(?:ly)?|immediately|within\s+\d+\s*(?:hours?|minutes?)|last\s+chance|final\s+notice|account\s+(?:will\s+be\s+)?(?:blocked|suspended|closed))\b/i;
const PRIZE_RE = /\b(won|winner|lottery|lucky\s+draw|prize|reward|gift\s+card|cashback)\b/i;
const PRIZE_TRIGGER_RE = /\b(?:claim|fee|processing\s+fee|link|whatsapp|courier)\b/i;
const FEE_RE =
  /\b(processing\s+fee|registration\s+fee|delivery\s+fee|customs\s+(?:duty|fee)|security\s+deposit|advance\s+payment|joining\s+fee)\b/i;
const FEE_TRIGGER_RE =
  /\b(?:pay|paying|paid|send|transfer|deposit|claim|release|clear|urgent|urgently|immediately|link|otp|whatsapp|telegram)\b/i;
const AUTHORITY_RE =
  /\b(cbi|police|cyber\s+cell|customs|income\s+tax|trai|rbi|enforcement\s+directorate|digital\s+arrest|court\s+notice)\b/i;
/* A bare authority name is not a scam. The authority rule also needs a
 * pressure or secrecy cue, which keeps ordinary "customs duty" delivery
 * messages out of the warning set. */
const AUTHORITY_PRESSURE_RE =
  /\b(arrest|arrested|warrant|case\s+(?:has\s+been\s+)?(?:filed|registered)|legal\s+action|fir|court|officer|notice|summons|penalty|fine|video\s+call|skype|stay\s+on\s+the\s+(?:call|line)|do\s+not\s+(?:tell|inform|disconnect)|confidential|non[- ]?bailable|money\s+laundering|narcotics)\b/i;
const JOB_RE =
  /\b(work\s+from\s+home|part[-\s]?time\s+job|daily\s+(?:income|payout)|earn\s+(?:rs\.?|inr|₹)|no\s+experience|data\s+entry|like\s+and\s+earn|task[-\s]?based)\b/i;
const JOB_TRIGGER_RE = /\b(?:fee|registration|deposit|pay|telegram|whatsapp|earn)\b/i;
const INVEST_RE =
  /\b(investment|trading\s+tip|guaranteed\s+return|double\s+your\s+money|crypto\s+profit|forex\s+signal|forex\s+trading|risk[-\s]?free)\b/i;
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

function normalizeChannel(value) {
  return CHANNELS.includes(value) ? value : "other";
}

function canonicalCode(code) {
  return CANONICAL_ALIASES[code] || code;
}

function canonicalCodes(findings) {
  const seen = new Set();
  for (const item of findings || []) {
    if (item && typeof item.code === "string") {
      seen.add(canonicalCode(item.code));
    }
  }
  return [...seen];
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

function maskUrls(text) {
  return text.replace(URL_RE, (match) => " ".repeat(match.length));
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

function hasUnnegatedMatch(pattern, text) {
  const flags = pattern.flags.includes("g") ? pattern.flags : pattern.flags + "g";
  const matcher = new RegExp(pattern.source, flags);
  let match;
  while ((match = matcher.exec(text)) !== null) {
    const prefix = text.slice(Math.max(0, match.index - 30), match.index);
    if (!NEGATION_RE.test(prefix)) {
      return true;
    }
    if (match[0].length === 0) {
      matcher.lastIndex += 1;
    }
  }
  return false;
}

/* An authority name alone is neutral; impersonation needs pressure or secrecy. */
function authorityPressure(text) {
  return hasUnnegatedMatch(AUTHORITY_RE, text) && hasUnnegatedMatch(AUTHORITY_PRESSURE_RE, text);
}

function urlCounts(findings) {
  let high = 0;
  let medium = 0;
  let total = 0;
  for (const item of findings) {
    if (!item || item.code === "empty" || item.code === "unparseable") continue;
    if (item.severity === "high") high += 1;
    if (item.severity === "medium") medium += 1;
    if (["high", "medium", "low"].includes(item.severity)) total += 1;
  }
  return { high, medium, total };
}

/*
 * Combined warning policy from shared/protection-rules.v1.json:
 * one high finding, or two medium findings, or one medium plus another
 * finding, or three findings in total. Informational-only findings never
 * trigger a warning, and one weak indicator is never enough.
 */
function urlShouldWarn(findings) {
  const { high, medium, total } = urlCounts(findings);
  return high >= 1 || medium >= 2 || (medium >= 1 && total >= 2) || total >= 3;
}

function brandLabelMentions(host, registeredDomain) {
  const labels = host.split(".").filter(Boolean);
  const registeredFirst = registeredDomain.split(".")[0] || "";
  for (const brand of BRANDS) {
    if (registeredFirst === brand) continue;
    for (const label of labels) {
      const tokens = label.split(/[^a-z0-9]+/).filter(Boolean);
      if (tokens.includes(brand) || (brand.length >= 5 &&
          tokens.some(token => token.replaceAll("0", "o").replaceAll("3", "e") === brand))) {
        return brand;
      }
    }
  }
  return "";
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
          canonical: "empty",
          label: "No address was supplied",
          severity: "info",
          detail: "Paste a link to check its structure. Nothing was opened.",
          advice: "",
          channel: "url",
          limitation: "Nothing was checked because no address was supplied.",
        },
      ],
      summary: "Nothing was checked.",
      statusLabel: "Nothing was checked.",
      warningLevel: "clean",
      warning: false,
      channel: "url",
      specVersion: SPEC_VERSION,
      engineVersion: ENGINE_VERSION,
      modelUsed: false,
      networkUsed: false,
    };
  }

  if (!parsed) {
    findings.push({
      code: "unparseable",
      canonical: "unparseable",
      label: "This is not a well-formed web address",
      severity: "medium",
      detail: "A malformed address cannot be assessed. Do not open it to find out.",
      advice: "Do not open a malformed link. Ask the sender for the full address or use the official app.",
      channel: "url",
      limitation: "The address could not be parsed, so no structural checks were applied.",
    });
    return {
      kind: "url",
      valid: false,
      checkedValue: false,
      findings,
      summary: "The address could not be parsed; treat it as untrusted.",
      statusLabel: "Some suspicious indicators detected. Verify before acting.",
      warningLevel: "medium",
      warning: true,
      channel: "url",
      specVersion: SPEC_VERSION,
      engineVersion: ENGINE_VERSION,
      modelUsed: false,
      networkUsed: false,
    };
  }

  const protocol = parsed.protocol.toLowerCase();
  const host = parsed.hostname.toLowerCase();
  const labels = host.split(".").filter(Boolean);
  const registeredDomain = registeredDomainOf(labels);
  const add = (code, label, severity, detail, advice) =>
    findings.push({
      code,
      canonical: canonicalCode(code),
      label,
      severity,
      detail,
      advice: advice || "Do not sign in or pay through this link. Open the official app or type the known address yourself.",
      channel: "url",
      limitation: "Structural URL indicator only. The link was not opened, resolved or reputation-checked, and HTTPS does not prove trust.",
    });

  if (protocol !== "http:" && protocol !== "https:") {
    add(
      "non_web_scheme",
      "Not a normal web link",
      "medium",
      `The scheme is ${protocol.replace(":", "")}. Unexpected schemes can launch another app.`,
    );
  }

  if (parsed.username || parsed.password) {
    add(
      "credentials_in_url",
      "The address embeds a username or password",
      "high",
      "Everything before the @ is not the real site. The host that follows is the one that would load.",
    );
  }

  if (host.startsWith("[") || /^\d{1,3}(?:\.\d{1,3}){3}$/.test(host)) {
    add(
      "ip_literal",
      "A raw IP address is used instead of a domain name",
      "medium",
      "Banks and government services publish named domains, not bare IP addresses.",
    );
  }

  if (host.includes("xn--")) {
    add(
      "punycode",
      "The domain uses an encoded international name",
      "high",
      "Punycode can render as look-alike letters. Read the decoded domain before trusting it.",
    );
  }

  if (parsed.port && parsed.port !== "80" && parsed.port !== "443") {
    add(
      "unusual_port",
      "The link uses port " + parsed.port,
      "medium",
      "Consumer banking and government sites normally use the default HTTPS port.",
    );
  }

  if (labels.length > 4) {
    add(
      "many_subdomains",
      "The address stacks many subdomains",
      "low",
      `The registered domain is ${registeredDomain}. Text before it can be chosen freely.`,
    );
  }

  if (host.length > 60) {
    add(
      "long_host",
      "The hostname is unusually long",
      "low",
      "Long hosts make it hard to see the real domain on a phone screen.",
    );
  }

  const brandInSubdomain = brandLabelMentions(host, registeredDomain);
  if (brandInSubdomain) {
    add(
      "brand_lookalike",
      `The address mentions “${brandInSubdomain}” outside its real domain`,
      "high",
      `The registered domain here is ${registeredDomain}. A brand name in a subdomain or hyphenated host does not make it official.`,
    );
  }

  if (SHORTENERS.includes(registeredDomain) || SHORTENERS.includes(host)) {
    add(
      "shortened",
      "This is a link shortener",
      "medium",
      "The destination is hidden until it is opened. Ask the sender for the full address instead.",
    );
  }

  const loweredPath = `${parsed.pathname}${parsed.search}`.toLowerCase();
  const pathWords = SUSPICIOUS_WORDS.filter((word) => loweredPath.includes(word));
  if (pathWords.length >= 2) {
    add(
      "sensitive_path",
      "The path asks for account or verification actions",
      "low",
      "Words in the path do not prove who owns the site. Check the registered domain instead.",
    );
  }

  if (parsed.search.length > 180) {
    add(
      "long_query",
      "The link carries a long query string",
      "low",
      "Long parameters often carry tracking or redirect data. They can also hide the real destination.",
    );
  }

  if ((value.match(/%[0-9a-f]{2}/gi) || []).length >= 3) {
    add(
      "encoded",
      "The link contains heavy percent-encoding",
      "medium",
      "Encoding can disguise the destination and the page path.",
    );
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

  const warning = urlShouldWarn(findings);
  const warningLevel = high > 0 ? "high" : warning ? "medium" : "clean";
  let statusLabel;
  if (warningLevel === "high") {
    statusLabel = STATUS_LABELS.high;
  } else if (warningLevel === "medium") {
    statusLabel = STATUS_LABELS.medium;
  } else if (findings.length > 0) {
    statusLabel = "Some weak structural indicators were found. Verify the domain independently.";
  } else {
    statusLabel = STATUS_LABELS.clean;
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
    statusLabel,
    warningLevel,
    warning,
    channel: "url",
    specVersion: SPEC_VERSION,
    engineVersion: ENGINE_VERSION,
    safetyAdvice: warning
      ? [
          "Do not sign in or pay through this link.",
          "Open the official app or type the organisation's known address yourself.",
        ]
      : ["Still open the official app or type the known address yourself before signing in."],
    limitations: [
      "Structural URL indicators only; the link was never opened, resolved or fetched.",
      "No reputation service was called and HTTPS does not prove that a site is genuine.",
    ],
    modelUsed: false,
    networkUsed: false,
  };
}

function severityRank(severity) {
  return { high: 3, medium: 2, low: 1, info: 0 }[severity] || 0;
}

function analyseText(raw, options) {
  const channel = normalizeChannel(options && options.channel);
  const cleaned = cleanText(raw);
  const bounded = cleaned.length > MAX_TEXT_CHARS ? cleaned.slice(0, MAX_TEXT_CHARS) : cleaned;
  const findings = [];
  const urls = extractUrls(bounded);
  /* Words inside a link (for example a "/login" path) must not be read as a
   * request in the message body, so rule matching runs on the text with the
   * links blanked out. The links themselves are analysed separately. */
  const text = maskUrls(bounded);
  const base = {
    kind: "text",
    channel,
    channelLabel: CHANNEL_LABELS[channel] || CHANNEL_LABELS.other,
    specVersion: SPEC_VERSION,
    engineVersion: ENGINE_VERSION,
    modelUsed: false,
    networkUsed: false,
    limitations: LIMITATIONS,
  };

  if (!text) {
    return {
      ...base,
      valid: false,
      findings: [],
      urlHosts: [],
      summary: "Paste a message to check it.",
      statusLabel: "Nothing was checked.",
      warningLevel: "clean",
      safetyAdvice: ["Paste a message to check it."],
    };
  }

  const add = (code, label, severity, detail, evidence) =>
    findings.push({
      code,
      canonical: canonicalCode(code),
      label,
      severity,
      detail,
      evidence: evidence || "",
      advice: RULE_ADVICE[code] || RULE_ADVICE[canonicalCode(code)] || "Pause and verify the sender through an official channel you already trust.",
      limitation: RULE_LIMITATIONS[code] || "Rule-based pattern match only; it cannot verify the sender or prove fraud.",
      channel,
    });

  const amounts = text.match(AMOUNT_RE) || [];
  const otpRequest = hasUnnegatedMatch(OTP_RE, text) &&
    hasUnnegatedMatch(/\b(share|send|reply|tell|give|provide|enter|submit|forward|confirm|stolen)\b/i, text);
  const credentialRequest =
    !otpRequest &&
    hasUnnegatedMatch(CREDENTIAL_TERMS_RE, text) &&
    hasUnnegatedMatch(CREDENTIAL_ACTION_RE, text);
  const feeRequest = hasUnnegatedMatch(FEE_RE, text) && hasUnnegatedMatch(FEE_TRIGGER_RE, text);
  const prizeMatch = hasUnnegatedMatch(PRIZE_RE, text);
  const prizeRequest = prizeMatch && (amounts.length > 0 || PRIZE_TRIGGER_RE.test(text));
  const jobMatch = hasUnnegatedMatch(JOB_RE, text);
  const jobRequest = jobMatch && (amounts.length > 0 || JOB_TRIGGER_RE.test(text));

  const routineAlert =
    ROUTINE_ACTIVITY_RE.test(text) &&
    ROUTINE_ANCHOR_RE.test(text) &&
    !urls.length &&
    !otpRequest &&
    !credentialRequest &&
    !feeRequest &&
    !prizeRequest &&
    !authorityPressure(text) &&
    !hasUnnegatedMatch(CUSTOMER_CARE_RE, text) &&
    !QR_RE.test(text) &&
    !REMOTE_ACCESS_RE.test(text) &&
    !jobRequest &&
    !hasUnnegatedMatch(INVEST_RE, text) &&
    !hasUnnegatedMatch(LOAN_RE, text) &&
    !hasUnnegatedMatch(GOV_SCHEME_RE, text) &&
    !hasUnnegatedMatch(ROMANCE_RE, text);

  if (routineAlert) {
    return {
      ...base,
      valid: true,
      findings: [],
      urlHosts: [],
      summary:
        "This looks like a routine bank or transaction alert, and no scam rule fired. That is not proof that the message is safe.",
      statusLabel: STATUS_LABELS.clean,
      warningLevel: "clean",
      safetyAdvice: [
        "No known pattern matched. Still verify the sender before acting and never share an OTP, PIN, CVV or password.",
      ],
    };
  }

  if (otpRequest) {
    add(
      "otp_request",
      "Asks for an OTP, verification code or PIN",
      "high",
      "No genuine bank, delivery company or government office needs your OTP. Sharing it can authorise a transfer.",
    );
  }

  if (credentialRequest) {
    add(
      "credential_request",
      "Asks for a password, PIN or login credential",
      "high",
      "Legitimate services never ask for your password, PIN or login details over a message or call.",
    );
  }

  if (hasUnnegatedMatch(URGENCY_RE, text)) {
    add(
      "urgency",
      "Uses urgency or a deadline",
      "medium",
      "Urgency is used to stop you checking through an independent channel.",
    );
  }

  if (prizeRequest) {
    add(
      "prize",
      "Claims you won a prize, lottery or reward",
      "medium",
      "A prize that requires payment or personal details first is a common advance-fee pattern.",
    );
  }

  if (feeRequest) {
    add(
      "advance_fee",
      "Asks for an advance or processing fee",
      "high",
      "Paying a fee to release money or a parcel is a classic advance-fee fraud.",
    );
  }

  if (authorityPressure(text)) {
    add(
      "authority_pressure",
      "Invokes police, customs, tax or another authority under pressure",
      "medium",
      "Real agencies do not demand payment or OTPs over a call or messaging app. Verify on an official number.",
    );
  }

  if (jobRequest) {
    add(
      "job_offer",
      "Promises easy income or a work-from-home job",
      "medium",
      "Genuine employers do not ask candidates to pay a joining or training fee.",
    );
  }

  if (hasUnnegatedMatch(INVEST_RE, text)) {
    add(
      "investment",
      "Promises investment returns or trading tips",
      "medium",
      "Guaranteed high returns are a warning sign. Check the entity on SEBI's register.",
    );
  }

  if (hasUnnegatedMatch(KYC_RE, text)) {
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

  if (LOAN_RE.test(text) && (feeRequest || LOAN_TRIGGER_RE.test(text))) {
    add(
      "loan",
      "Offers a pre-approved or instant loan and asks for a fee",
      "medium",
      "Genuine lenders do not charge an advance fee to release a loan. Check the lender on the RBI register.",
    );
  }

  if (MARKETPLACE_RE.test(text) && (QR_RE.test(text) || otpRequest || MARKETPLACE_TRIGGER_RE.test(text))) {
    add(
      "marketplace",
      "Uses a marketplace buyer or seller pretext with a QR, OTP or advance payment",
      "medium",
      "A buyer does not need your OTP or a QR scan to pay you. Keep the sale inside the platform.",
    );
  }

  if (GOV_SCHEME_RE.test(text) && (feeRequest || otpRequest || urls.length)) {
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

  if (PARCEL_RE.test(text) && PARCEL_TRIGGER_RE.test(text) && !MARKETPLACE_RE.test(text)) {
    add(
      "parcel",
      "Uses a parcel or courier pretext with a fee or link",
      "medium",
      "Track a parcel only in the courier's official app. Do not pay a fee from a message link.",
    );
  }

  if (amounts.length && (feeRequest || prizeRequest)) {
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
  const warningLevel = strong > 0 ? "high" : medium > 0 ? "medium" : "clean";
  const statusLabel =
    warningLevel === "high"
      ? STATUS_LABELS.high
      : warningLevel === "medium"
        ? STATUS_LABELS.medium
        : STATUS_LABELS.clean;

  const safetyAdvice = [];
  if (strong > 0 || medium > 0) {
    for (const item of findings) {
      if (item.advice && !safetyAdvice.includes(item.advice) && item.severity !== "info") {
        safetyAdvice.push(item.advice);
      }
      if (safetyAdvice.length >= 3) break;
    }
  } else {
    safetyAdvice.push(
      "No known pattern matched, but verify the sender before acting. Never share an OTP, PIN, CVV or password.",
    );
  }

  return {
    ...base,
    valid: true,
    findings,
    urlHosts: urls.map((item) => displayHost(item)).filter(Boolean),
    summary,
    statusLabel,
    warningLevel,
    safetyAdvice,
  };
}

export {
  SPEC_VERSION,
  ENGINE_VERSION,
  MAX_TEXT_CHARS,
  CHANNELS,
  CHANNEL_LABELS,
  STATUS_LABELS,
  LIMITATIONS,
  RULE_ADVICE,
  CANONICAL_ALIASES,
  analyseText,
  analyseUrl,
  canonicalCode,
  canonicalCodes,
  cleanText,
  displayHost,
  extractUrls,
  parseUrl,
  severityRank,
  urlShouldWarn,
};
