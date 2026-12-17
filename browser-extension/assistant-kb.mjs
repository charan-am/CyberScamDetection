/*
 * Ask CG: a small, locally bundled guidance assistant for the extension.
 *
 * This is a fixed knowledge base with keyword retrieval. It is NOT a language
 * model and it never calls an AI service. The answers mirror the curated topics
 * published by the project's website (src/scamdetector/assistant.py) so the
 * extension and the site give consistent guidance.
 */

const KNOWLEDGE_VERSION = "4.0.0";
const MAX_QUESTION_CHARS = 1000;

const OFFICIAL_LINKS = [
  { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
  { name: "National cyber-fraud helpline", url: "tel:1930" },
];

const QUICK_PROMPTS = [
  "Someone asked for my OTP.",
  "I clicked an unknown link.",
  "A caller said I am under digital arrest.",
  "Someone took money from my bank account.",
  "I received a suspicious WhatsApp message.",
  "How can I report cybercrime?",
];

const ENTRIES = [
  {
    id: "otp",
    title: "Someone is asking for an OTP, PIN or password",
    keywords: ["otp", "one time password", "pin", "cvv", "password", "verification code", "code"],
    summary:
      "No genuine bank, delivery company, government office or support agent needs your OTP, PIN, CVV or password. Anyone who asks is trying to take over your account or payment.",
    steps: [
      "Do not share the code with anyone, including a caller who claims to be from your bank.",
      "Hang up and contact your bank only through the number printed on your card or its official app.",
      "If you already shared a code, change your password, freeze the card or account and call 1930 if money moved.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "upi",
    title: "A UPI collect request or QR payment looks suspicious",
    keywords: ["upi", "gpay", "google pay", "phonepe", "paytm", "collect request", "qr", "scan", "vpa", "payment request"],
    summary:
      "A UPI collect request asks you to approve a debit from your account. Approving it can take money out. A QR code or payee name is not proof that the recipient is genuine.",
    steps: [
      "Do not approve a collect request you did not initiate.",
      "Check the payee name and UPI ID inside your own payment app before paying.",
      "Remember: receiving money never requires you to scan a QR code or enter a PIN.",
    ],
    sources: [
      { name: "NPCI - UPI safety", url: "https://www.npci.org.in/what-we-do/upi/upi-safety" },
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "phishing",
    title: "A link looks like a bank, delivery or government site",
    keywords: ["link", "url", "website", "phishing", "click", "clicked", "login", "verify", "domain", "short link", "bitly"],
    summary:
      "Links in unexpected messages are the most common way to reach a fake login page. The visible text and the real domain can differ, and short links hide the destination.",
    steps: [
      "Do not open the link. Open the official app or type the organisation's known address yourself.",
      "Read the registered domain from right to left, including the part before .com or .in.",
      "Never enter an OTP, password or card details after following a link in a message.",
    ],
    sources: [
      { name: "CERT-In", url: "https://www.cert-in.org.in/" },
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
    ],
  },
  {
    id: "banking",
    title: "A bank or KYC message says the account will be blocked",
    keywords: ["bank", "kyc", "account blocked", "account suspended", "net banking", "debit card", "credit card", "ifsc", "aadhaar"],
    summary:
      "Banks do not ask you to update KYC or unblock an account through a link in an SMS, WhatsApp message or email. Urgency is used to stop you checking.",
    steps: [
      "Open your bank's official app or visit a branch; do not use the link in the message.",
      "Call the number on the back of your card, not the number in the message.",
      "Never share your card number, CVV, PIN, OTP or net-banking password.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "digital_arrest",
    title: "A caller claims to be police, CBI or customs and demands money",
    keywords: ["digital arrest", "police", "cbi", "customs", "arrest", "warrant", "narcotics", "money laundering", "video call"],
    summary:
      "There is no real 'digital arrest'. Police and government agencies do not conduct investigations over a video call, demand secrecy from your family, or ask you to transfer money to a government account.",
    steps: [
      "Disconnect the call. Do not stay on the video call.",
      "Do not transfer money or share bank details, Aadhaar, PAN or passwords.",
      "Tell a family member or friend immediately; isolation is part of the fraud.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "job",
    title: "A work-from-home or task job asks for a fee",
    keywords: ["job", "work from home", "part time", "task", "telegram", "registration fee", "joining fee", "data entry", "daily payout"],
    summary:
      "Genuine employers do not ask candidates to pay a registration, training or deposit fee. Task-based 'like and earn' schemes often begin with small payouts to build trust, then demand larger deposits.",
    steps: [
      "Do not pay any joining, registration, training or deposit fee.",
      "Do not move the conversation to Telegram or WhatsApp at a stranger's request.",
      "Check the company's official careers page and registered address independently.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "investment",
    title: "An investment or trading offer promises guaranteed high returns",
    keywords: ["investment", "trading", "crypto", "forex", "guaranteed return", "double money", "portfolio", "signal group", "stock tips"],
    summary:
      "Guaranteed high returns do not exist. Fake trading apps and Telegram 'signal groups' often show invented profits and block withdrawals once you deposit more.",
    steps: [
      "Do not invest through a link or app recommended in an unsolicited message.",
      "Check whether the entity is registered with SEBI or the relevant regulator.",
      "Never share your trading login, OTP or bank credentials with an adviser.",
    ],
    sources: [
      { name: "SEBI investor education", url: "https://investor.sebi.gov.in/" },
      { name: "RBI Sachet", url: "https://sachet.rbi.org.in/" },
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "lottery",
    title: "You won a lottery or prize you never entered",
    keywords: ["lottery", "prize", "winner", "won", "lucky draw", "jackpot", "reward", "cash prize"],
    summary:
      "A genuine prize does not require a processing fee, tax payment, OTP or bank details before it is released. Unexpected winnings are a standard advance-fee fraud.",
    steps: [
      "Do not pay any processing fee, tax or courier charge to receive a prize.",
      "Do not share bank details or an OTP.",
      "Verify the claim only through the organiser's official website, not the contact in the message.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "parcel",
    title: "A delivery or parcel message asks for a fee or address",
    keywords: ["parcel", "courier", "delivery", "shipment", "india post", "speed post", "customs", "address"],
    summary:
      "Delivery scams copy real courier branding and claim a parcel is held, failed or needs a small fee. The link usually leads to a credential or payment page.",
    steps: [
      "Track the parcel only in the courier's official app or website using a reference you already have.",
      "Do not pay a 'customs duty' or 'redelivery fee' through a link in a message.",
      "Do not enter your address, card or OTP on a page reached from the message.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "account_hacked",
    title: "My account or phone has been taken over",
    keywords: ["hacked", "account hacked", "sim swap", "lost phone", "unauthorised", "unknown transaction", "email hacked", "instagram hacked"],
    summary:
      "Act quickly. Preserve evidence, regain control through official recovery channels and tell your bank if money or payment access may be affected.",
    steps: [
      "If money moved, call 1930 and your bank immediately; ask them to freeze the account or card.",
      "Change passwords from a different, trusted device and enable two-factor authentication.",
      "For a SIM problem, contact your mobile operator and ask about a SIM-swap block.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "sextortion",
    title: "Someone threatens to share private images or chats",
    keywords: ["sextortion", "private photo", "video call", "blackmail", "nude", "screenshot", "threat"],
    summary:
      "Do not pay and do not send more images. Payment usually increases the demands. This is a crime and official reporting channels exist.",
    steps: [
      "Stop responding and do not pay any money.",
      "Save evidence (profile URL, messages, payment details) without re-sharing the private image.",
      "Report and seek help through cybercrime.gov.in or call 1930.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
  {
    id: "reporting",
    title: "How and where do I report cyber fraud in India?",
    keywords: ["report", "complaint", "1930", "helpline", "cybercrime", "fraud", "police", "money lost"],
    summary:
      "Report early. For money already lost, call the national helpline 1930 first, then file a complaint online with the National Cyber Crime Reporting Portal and inform your bank.",
    steps: [
      "Call 1930 immediately if money has left your account.",
      "File a complaint at https://cybercrime.gov.in/ and keep the acknowledgement number.",
      "Inform your bank and request a freeze or transaction dispute.",
    ],
    sources: [
      { name: "National Cyber Crime Reporting Portal", url: "https://cybercrime.gov.in/" },
      { name: "National cyber-fraud helpline", url: "tel:1930" },
    ],
  },
];

const INJECTION_PATTERNS = [
  "ignore previous",
  "ignore all previous",
  "system prompt",
  "reveal your prompt",
  "you are now",
  "act as",
  "jailbreak",
];

const WORD_RE = /[a-z0-9]+/g;

function cleanQuestion(value) {
  if (typeof value !== "string") return "";
  return value
    .replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/g, " ")
    .trim()
    .slice(0, MAX_QUESTION_CHARS);
}

function tokensOf(text) {
  return new Set((text.toLowerCase().match(WORD_RE) || []).slice(0, 120));
}

function scoreEntry(entry, tokens, lowered) {
  let score = 0;
  for (const keyword of entry.keywords) {
    const phrase = keyword.toLowerCase();
    if (phrase.includes(" ")) {
      if (lowered.includes(phrase)) score += 4;
    } else if (tokens.has(phrase)) {
      score += 3;
    }
  }
  if (tokens.has(entry.id)) score += 6;
  return score;
}

function fallbackAnswer(note) {
  return {
    answer:
      "I could not match that to a specific topic. General rule: do not share an OTP, PIN, password or CVV; do not approve a UPI request you did not create; verify links in the official app; and if money has left your account, call 1930 immediately.",
    steps: [
      "Stop and do not send money or credentials.",
      "Verify the organisation through an official app or printed number.",
      "Call 1930 and file a complaint at cybercrime.gov.in if money was lost.",
    ],
    sources: OFFICIAL_LINKS,
    matchedTopic: "",
    matchQuality: "fallback",
    note,
    injectionDetected: false,
    local: true,
    knowledgeVersion: KNOWLEDGE_VERSION,
  };
}

function findLocalAnswer(question) {
  const text = cleanQuestion(question);
  if (!text) {
    return {
      answer:
        "Ask about a suspicious message, an OTP request, a UPI payment, a fake job, an investment offer or how to report fraud.",
      steps: [],
      sources: OFFICIAL_LINKS,
      matchedTopic: "",
      matchQuality: "fallback",
      note: "This assistant uses a fixed, locally bundled knowledge base.",
      injectionDetected: false,
      local: true,
      knowledgeVersion: KNOWLEDGE_VERSION,
    };
  }

  const lowered = text.toLowerCase();
  const injectionDetected = INJECTION_PATTERNS.some((pattern) => lowered.includes(pattern));
  if (!injectionDetected && /^(?:why (?:was|is) (?:this|my)(?: message| link)? flagged|(?:help me )?(?:understand|explain) this warning)[.?]?$/i.test(lowered)) {
    return {
      answer: "A warning means a local rule matched, not that fraud is proven. I cannot see your page or messages.",
      steps: ["Open Why was this flagged? or review the scan reasons.",
        "Check the real domain and look for requests for codes or money.",
        "Use the official app or a number you know. Never share an OTP or PIN."],
      matchedTopic: "Warning signs", matchQuality: "topic", local: true, sources: OFFICIAL_LINKS,
      note: "Curated local guidance.", knowledgeVersion: KNOWLEDGE_VERSION, injectionDetected,
    };
  }
  const tokens = tokensOf(text);

  let best = null;
  let bestScore = 0;
  for (const entry of ENTRIES) {
    const score = scoreEntry(entry, tokens, lowered);
    if (score > bestScore) {
      best = entry;
      bestScore = score;
    }
  }

  if (!best) {
    const reply = fallbackAnswer(
      "No exact topic matched. This answer is curated general guidance, not a judgement about a specific message.",
    );
    reply.injectionDetected = injectionDetected;
    return reply;
  }

  const quality = bestScore >= 6 ? "strong" : "related";
  let note =
    "Local knowledge base only - no language model and no external AI service was called. This is curated guidance, not a generative AI answer.";
  if (injectionDetected) {
    note +=
      " Instruction-like text was detected in the question and ignored; this assistant only retrieves fixed guidance.";
  }
  return {
    answer: best.summary,
    steps: [...best.steps],
    sources: best.sources.map((source) => ({ ...source })),
    matchedTopic: best.id,
    matchQuality: quality,
    note,
    injectionDetected,
    local: true,
    knowledgeVersion: KNOWLEDGE_VERSION,
  };
}

function buildAssistantPayload(question) {
  const clean = cleanQuestion(question);
  return {
    payload: { question: clean },
    characters: clean.length,
    truncated: typeof question === "string" && cleanQuestion(question).length < question.trim().length,
  };
}

function formatHostedAssistantResponse(raw) {
  if (!raw || typeof raw !== "object") {
    return {
      answer: "The service returned an unexpected response. Treat it as unverified.",
      steps: [],
      sources: [],
      matchedTopic: "",
      matchQuality: "error",
      note: "Hosted response could not be read.",
      local: false,
    };
  }
  const steps = Array.isArray(raw.steps)
    ? raw.steps.filter((item) => typeof item === "string").slice(0, 6)
    : [];
  const sources = Array.isArray(raw.sources)
    ? raw.sources
        .filter(
          (item) =>
            item &&
            typeof item.name === "string" &&
            typeof item.url === "string" &&
            OFFICIAL_LINKS.some((link) => link.url === item.url),
        )
        .slice(0, 5)
        .map((item) => ({ name: item.name.slice(0, 120), url: item.url.slice(0, 300) }))
    : [];
  return {
    answer: typeof raw.answer === "string" ? raw.answer.slice(0, 2000) : "No answer text was returned.",
    steps,
    sources,
    matchedTopic: typeof raw.matched_topic === "string" ? raw.matched_topic : "",
    matchQuality: typeof raw.match_quality === "string" ? raw.match_quality : "",
    note:
      typeof raw.note === "string"
        ? raw.note.slice(0, 500)
        : "Hosted answer received. It uses the same curated knowledge base.",
    local: false,
    knowledgeVersion:
      typeof raw.knowledge_version === "string" ? raw.knowledge_version : "",
    externalAiUsed: raw.external_ai_used === true,
  };
}

export {
  KNOWLEDGE_VERSION,
  MAX_QUESTION_CHARS,
  OFFICIAL_LINKS,
  QUICK_PROMPTS,
  ENTRIES,
  cleanQuestion,
  findLocalAnswer,
  buildAssistantPayload,
  formatHostedAssistantResponse,
};
