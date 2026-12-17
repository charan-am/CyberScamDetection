package com.charanam.cyberscamdetection;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Honest, dependency-free offline rules for the Android app.
 *
 * <p>This is not the machine-learning model and it never produces a fraud
 * probability. It exists so the app still offers useful, clearly-labelled
 * structural checks when the backend is unavailable or when the user chooses
 * "Local rules only", and so CG Notification Shield can check new notifications
 * entirely on the device. The SMS model runs only on the server.</p>
 *
 * <p>The rule identifiers, warning levels and wording follow
 * {@code shared/protection-rules.v1.json} (engine version
 * {@code cg-local-rules-1.1.0}) so Android, the browser extension and the
 * Python backend give the same answer for the same synthetic message. No
 * method in this class opens a connection, reads a file or logs its input.</p>
 */
public final class LocalRules {

    public static final String SPEC_VERSION = "1.0.0";
    public static final String ENGINE_VERSION = "cg-local-rules-1.1.0";
    public static final int MAX_TEXT_CHARS = 4000;

    public static final String STATUS_HIGH =
            "Suspicious indicators detected. Exercise caution.";
    public static final String STATUS_MEDIUM =
            "Some suspicious indicators detected. Verify before acting.";
    public static final String STATUS_CLEAN =
            "No suspicious indicators detected by this check. This is not proof of safety.";

    private static final List<String> LIMITATIONS = Collections.unmodifiableList(Arrays.asList(
            "Rule-based indicators are not proof that a message is fraudulent and do not prove a message is safe.",
            "The trained English SMS model is not used by these on-device rules and is not validated on WhatsApp, email or URL.",
            "Links are parsed as text only; they are never opened or fetched, reputation is not checked and HTTPS does not prove trust.",
            "English patterns only in the local rules; other languages are not validated."));

    private static final Pattern NEGATION = Pattern.compile(
            "\\b(?:do not|don't|never|without|no need to|not required to)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern OTP = Pattern.compile(
            "\\b(otp|one[-\\s]?time\\s+(?:password|code|pin)|verification\\s+code|auth(?:entication)?\\s+code)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern CREDENTIAL_TERMS = Pattern.compile(
            "\\b(?:password|login|log\\s+in|username|user\\s+id|cvv|card\\s+number|pin|aadhaar\\s+number|pan\\s+number)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern CREDENTIAL_ACTION = Pattern.compile(
            "\\b(?:enter|submit|share|send|provide|confirm|update|verify)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern URGENCY = Pattern.compile(
            "\\b(urgent(?:ly)?|immediately|within\\s+\\d+\\s*(?:hours?|minutes?)|last\\s+chance|final\\s+notice|account\\s+(?:will\\s+be\\s+)?(?:blocked|suspended|closed))\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PRIZE = Pattern.compile(
            "\\b(won|winner|lottery|lucky\\s+draw|prize|reward|gift\\s+card|cashback)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PRIZE_TRIGGER = Pattern.compile(
            "\\b(?:claim|fee|processing\\s+fee|link|whatsapp|courier)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FEE = Pattern.compile(
            "\\b(processing\\s+fee|registration\\s+fee|delivery\\s+fee|customs\\s+(?:duty|fee)|security\\s+deposit|advance\\s+payment|joining\\s+fee)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FEE_TRIGGER = Pattern.compile(
            "\\b(?:pay|paying|paid|send|transfer|deposit|claim|release|clear|urgent|urgently|immediately|link|otp|whatsapp|telegram)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern AUTHORITY = Pattern.compile(
            "\\b(cbi|police|cyber\\s+cell|customs|income\\s+tax|trai|rbi|enforcement\\s+directorate|digital\\s+arrest|court\\s+notice)\\b",
            Pattern.CASE_INSENSITIVE);
    /* A bare authority name is neutral. The authority rule also needs a
     * pressure or secrecy cue so ordinary "customs duty" delivery messages
     * do not fire it. */
    private static final Pattern AUTHORITY_PRESSURE = Pattern.compile(
            "\\b(arrest|arrested|warrant|case\\s+(?:has\\s+been\\s+)?(?:filed|registered)|legal\\s+action|fir|court|officer|notice|summons|penalty|fine|video\\s+call|skype|stay\\s+on\\s+the\\s+(?:call|line)|do\\s+not\\s+(?:tell|inform|disconnect)|confidential|non[- ]?bailable|money\\s+laundering|narcotics)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern JOB = Pattern.compile(
            "\\b(work\\s+from\\s+home|part[-\\s]?time\\s+job|daily\\s+(?:income|payout)|earn\\s+(?:rs\\.?|inr|\\u20b9)|no\\s+experience|data\\s+entry|like\\s+and\\s+earn|task[-\\s]?based)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern JOB_TRIGGER = Pattern.compile(
            "\\b(?:fee|registration|deposit|pay|telegram|whatsapp|earn)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern INVEST = Pattern.compile(
            "\\b(investment|trading\\s+tip|guaranteed\\s+return|double\\s+your\\s+money|crypto\\s+profit|forex\\s+signal|forex\\s+trading|risk[-\\s]?free)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern KYC = Pattern.compile(
            "\\b(kyc|know\\s+your\\s+customer|re[-\\s]?activate|update\\s+your\\s+(?:account|details)|pan\\s+card\\s+link)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern UPI = Pattern.compile(
            "\\b(upi|gpay|google\\s+pay|phonepe|paytm|collect\\s+request|payment\\s+request|upi\\s+id|vpa)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern UPI_PUSH = Pattern.compile(
            "\\b(collect\\s+request|payment\\s+request|approve\\s+(?:the|this)?\\s*(?:request|payment)|scan\\s+(?:this|the)\\s+qr|send\\s+money|pay\\s+(?:now|to|the)|requesting\\s+money)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern QR = Pattern.compile(
            "\\b(qr|qr\\s+code)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern QR_RECEIVE = Pattern.compile(
            "\\b(receive|refund|cashback|reward|verify|verification)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern SCAN = Pattern.compile(
            "\\b(scan|scanning)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern CUSTOMER_CARE = Pattern.compile(
            "\\b(customer\\s+care|customer\\s+support|helpline|toll[-\\s]?free|support\\s+executive)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern REMOTE_ACCESS = Pattern.compile(
            "\\b(anydesk|teamviewer|screen\\s+sharing|remote\\s+access|quick\\s+support)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern CARE_RECOVERY = Pattern.compile(
            "\\b(refund|blocked|suspended|install|download)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern LOAN = Pattern.compile(
            "\\b(pre[-\\s]?approved\\s+loan|instant\\s+loan|personal\\s+loan|loan\\s+approved|loan\\s+disbursal|cibil\\s+score)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern LOAN_TRIGGER = Pattern.compile(
            "\\b(processing|advance|deposit|whatsapp|telegram|link|fee)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern MARKETPLACE = Pattern.compile(
            "\\b(olx|quikr|facebook\\s+marketplace|marketplace|buyer|seller|army\\s+officer|order\\s+id)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern MARKETPLACE_TRIGGER = Pattern.compile(
            "\\b(advance|token|courier|screenshot|qr|otp)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern GOV_SCHEME = Pattern.compile(
            "\\b(pm\\s*kisan|pm-kisan|ayushman|ujjwala|ration\\s+card|government\\s+scheme|subsidy|yojana|scholarship|beneficiary)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern ROMANCE = Pattern.compile(
            "\\b(i\\s+love\\s+you|my\\s+dear|soulmate|my\\s+love|met\\s+online)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern EMERGENCY = Pattern.compile(
            "\\b(emergency|hospital|accident|surgery|customs|gift|stranded|visa)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern MONEY_WORDS = Pattern.compile(
            "\\b(money|transfer|send|gift\\s+card|crypto|bitcoin|western\\s+union)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PARCEL = Pattern.compile(
            "\\b(parcel|courier|shipment|consignment|delivery\\s+failed|delivery\\s+attempt|india\\s+post|speed\\s+post)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PARCEL_TRIGGER = Pattern.compile(
            "\\b(customs|duty|fee|charge|pay|payment|address|link|held|seized|blocked|failed|reschedule)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern ROUTINE_ACTIVITY = Pattern.compile(
            "\\b(debited|credited|withdrawn|spent|balance|txn|transaction)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern ROUTINE_ANCHOR = Pattern.compile(
            "\\b(a/c|account|card|bank)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern URL = Pattern.compile(
            "(?:https?://|www\\.)[^\\s<>\"']+", Pattern.CASE_INSENSITIVE);
    private static final Pattern AMOUNT = Pattern.compile(
            "(?:rs\\.?|inr|\\u20b9)\\s?\\d[\\d,]*(?:\\.\\d{1,2})?", Pattern.CASE_INSENSITIVE);
    private static final Pattern CONTROL = Pattern.compile(
            "[\\u0000-\\u0008\\u000b\\u000c\\u000e-\\u001f\\u007f]");
    private static final Pattern LONG_DIGITS = Pattern.compile(
            "(?<!\\d)(?:\\d[ -]?){9,18}\\d(?!\\d)");
    private static final Pattern SHORT_CODE = Pattern.compile(
            "(?i)(\\b(?:otp|code|pin|cvv|password)\\b[^\\d]{0,24})(\\d{4,8})(?!\\d)");

    private static final List<String> BRANDS = Arrays.asList(
            "sbi", "statebank", "hdfc", "icici", "axis", "kotak", "paytm",
            "phonepe", "gpay", "googlepay", "amazon", "flipkart", "netflix",
            "irctc", "epfo", "incometax", "uidai", "rbi", "npci");
    private static final List<String> SHORTENERS = Arrays.asList(
            "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
            "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at");
    private static final List<String> MULTI_SUFFIXES = Arrays.asList(
            "co.in", "org.in", "net.in", "gov.in", "ac.in", "nic.in",
            "co.uk", "org.uk", "com.au", "co.jp", "co.za");
    private static final List<String> SENSITIVE_PATH_WORDS = Arrays.asList(
            "login", "signin", "verify", "verification", "kyc", "update",
            "secure", "account", "wallet", "refund", "reward", "gift",
            "prize", "lottery", "winner", "urgent", "blocked", "suspend");

    private LocalRules() {
    }

    public static final class Finding {
        public final String code;
        public final String label;
        public final String detail;
        public final String advice;
        public final String evidence;
        public final String severity;

        Finding(String code, String label, String detail, String advice,
                String evidence, String severity) {
            this.code = code;
            this.label = label;
            this.detail = detail == null ? "" : detail;
            this.advice = advice == null ? "" : advice;
            this.evidence = evidence == null ? "" : evidence;
            this.severity = severity;
        }
    }

    public static final class Result {
        public final boolean url;
        public final boolean valid;
        public final boolean warning;
        public final String warningLevel;
        public final String statusLabel;
        public final String summary;
        public final String host;
        public final String registeredDomain;
        public final String channel;
        public final List<Finding> findings;
        public final List<String> limitations;

        Result(boolean url, boolean valid, boolean warning, String warningLevel,
                String statusLabel, String summary, String host, String registeredDomain,
                String channel, List<Finding> findings, List<String> limitations) {
            this.url = url;
            this.valid = valid;
            this.warning = warning;
            this.warningLevel = warningLevel;
            this.statusLabel = statusLabel;
            this.summary = summary;
            this.host = host;
            this.registeredDomain = registeredDomain;
            this.channel = channel;
            this.findings = findings;
            this.limitations = limitations;
        }
    }

    /** Redacted preview text plus how many sensitive numbers were replaced. */
    public static final class Redaction {
        public final String text;
        public final int count;

        Redaction(String text, int count) {
            this.text = text;
            this.count = count;
        }
    }

    /**
     * Replace likely OTPs, card numbers and long account numbers with a marker.
     * This is deliberately conservative and runs only when the user taps the
     * redaction button; it never inspects anything the user did not share.
     */
    public static Redaction redactSensitive(String raw) {
        if (raw == null) {
            return new Redaction("", 0);
        }
        String text = raw;
        int count = 0;

        Matcher digits = LONG_DIGITS.matcher(text);
        StringBuffer buffer = new StringBuffer();
        while (digits.find()) {
            digits.appendReplacement(buffer, "[redacted]");
            count++;
        }
        digits.appendTail(buffer);
        text = buffer.toString();

        Matcher code = SHORT_CODE.matcher(text);
        buffer = new StringBuffer();
        while (code.find()) {
            code.appendReplacement(buffer,
                    Matcher.quoteReplacement(code.group(1) + "[redacted]"));
            count++;
        }
        code.appendTail(buffer);
        return new Redaction(buffer.toString(), count);
    }

    public static Result checkText(String raw) {
        return checkText(raw, "other");
    }

    public static Result checkText(String raw, String channelKind) {
        String channel = channelKind == null || channelKind.trim().isEmpty()
                ? "other" : channelKind.trim();
        String text = clean(raw);
        List<Finding> findings = new ArrayList<>();
        if (text.isEmpty()) {
            return new Result(false, false, false, "clean", "Nothing was checked.",
                    "Paste a message to check it.", null, null, channel, findings, LIMITATIONS);
        }
        String limited = text.length() > MAX_TEXT_CHARS
                ? text.substring(0, MAX_TEXT_CHARS) : text;

        List<String> urls = extractUrls(limited);
        /* Words inside a link (for example a "/login" path) must not be read
         * as a request in the message body, so rule matching runs on the text
         * with the links blanked out. The links themselves are checked by
         * checkUrl(). */
        String masked = maskUrls(limited);
        List<String> amounts = findAll(AMOUNT, masked);

        boolean otpRequest = hasUnnegatedMatch(OTP, masked)
                && hasUnnegatedMatch(OTP_ACTION, masked);
        boolean credentialRequest = !otpRequest
                && hasUnnegatedMatch(CREDENTIAL_TERMS, masked)
                && hasUnnegatedMatch(CREDENTIAL_ACTION, masked);
        boolean feeRequest = hasUnnegatedMatch(FEE, masked)
                && hasUnnegatedMatch(FEE_TRIGGER, masked);
        boolean prizeMatch = hasUnnegatedMatch(PRIZE, masked);
        boolean prizeRequest = prizeMatch
                && (!amounts.isEmpty() || PRIZE_TRIGGER.matcher(masked).find());
        boolean jobMatch = hasUnnegatedMatch(JOB, masked);
        boolean jobRequest = jobMatch
                && (!amounts.isEmpty() || JOB_TRIGGER.matcher(masked).find());
        boolean authorityPressure = hasUnnegatedMatch(AUTHORITY, masked)
                && hasUnnegatedMatch(AUTHORITY_PRESSURE, masked);

        boolean routineAlert = ROUTINE_ACTIVITY.matcher(masked).find()
                && ROUTINE_ANCHOR.matcher(masked).find()
                && urls.isEmpty()
                && !otpRequest
                && !credentialRequest
                && !feeRequest
                && !prizeRequest
                && !authorityPressure
                && !hasUnnegatedMatch(CUSTOMER_CARE, masked)
                && !QR.matcher(masked).find()
                && !REMOTE_ACCESS.matcher(masked).find()
                && !jobRequest
                && !hasUnnegatedMatch(INVEST, masked)
                && !hasUnnegatedMatch(LOAN, masked)
                && !hasUnnegatedMatch(GOV_SCHEME, masked)
                && !hasUnnegatedMatch(ROMANCE, masked);
        if (routineAlert) {
            return new Result(false, true, false, "clean", STATUS_CLEAN,
                    "This looks like a routine bank or transaction alert, and no scam rule fired. "
                            + "That is not proof that the message is safe.",
                    null, null, channel, findings, LIMITATIONS);
        }

        if (otpRequest) {
            add(findings, "otp_request", "Asks for an OTP, verification code or PIN", "high",
                    "No genuine bank, delivery company or government office needs your OTP. "
                            + "Sharing it can authorise a transfer.",
                    ruleAdvice("otp_request"), "");
        }
        if (credentialRequest) {
            add(findings, "credential_request", "Asks for a password, PIN or login credential", "high",
                    "Legitimate services never ask for your password, PIN or login details "
                            + "over a message or call.",
                    ruleAdvice("credential_request"), "");
        }
        if (hasUnnegatedMatch(URGENCY, masked)) {
            add(findings, "urgent_payment", "Uses urgency or a deadline", "medium",
                    "Urgency is used to stop you checking through an independent channel.",
                    ruleAdvice("urgent_payment"), "");
        }
        if (prizeRequest) {
            add(findings, "prize", "Claims you won a prize, lottery or reward", "medium",
                    "A prize that requires payment or personal details first is a common "
                            + "advance-fee pattern.",
                    ruleAdvice("prize"), "");
        }
        if (feeRequest) {
            add(findings, "advance_fee", "Asks for an advance or processing fee", "high",
                    "Paying a fee to release money or a parcel is a classic advance-fee fraud.",
                    ruleAdvice("advance_fee"), "");
        }
        if (authorityPressure) {
            add(findings, "digital_arrest",
                    "Invokes police, customs, tax or another authority under pressure", "medium",
                    "Real agencies do not demand payment or OTPs over a call or messaging app. "
                            + "Verify on an official number.",
                    ruleAdvice("digital_arrest"), "");
        }
        if (jobRequest) {
            add(findings, "job", "Promises easy income or a work-from-home job", "medium",
                    "Genuine employers do not ask candidates to pay a registration, training "
                            + "or deposit fee. Do not pay to get a job.",
                    ruleAdvice("job"), "");
        }
        if (hasUnnegatedMatch(INVEST, masked)) {
            add(findings, "investment", "Promises investment returns or trading tips", "medium",
                    "Guaranteed high returns do not exist. Check whether the entity is registered "
                            + "with SEBI or the relevant regulator.",
                    ruleAdvice("investment"), "");
        }
        if (hasUnnegatedMatch(KYC, masked)) {
            add(findings, "banking_kyc", "Mentions KYC, reactivation or account details", "low",
                    "Use the bank's own app or the number printed on your card. "
                            + "Do not use a link from the message.",
                    ruleAdvice("banking_kyc"), "");
        }
        if (UPI.matcher(masked).find() && UPI_PUSH.matcher(masked).find()) {
            add(findings, "upi_payment",
                    "Pushes a UPI payment, collect request or QR payment", "high",
                    "A collect request takes money out when approved. Check the payee inside "
                            + "your own UPI app, not from this message.",
                    ruleAdvice("upi_payment"), firstMatch(UPI, masked));
        }
        if (QR.matcher(masked).find() && SCAN.matcher(masked).find()
                && QR_RECEIVE.matcher(masked).find()) {
            add(findings, "qr_request",
                    "Asks you to scan a QR code to receive or verify something", "high",
                    "Scanning a payment QR sends money out; it does not receive money. "
                            + "Refunds never need a QR scan.",
                    ruleAdvice("qr_request"), firstMatch(QR, masked));
        }
        if (CUSTOMER_CARE.matcher(masked).find()
                && (REMOTE_ACCESS.matcher(masked).find()
                        || CARE_RECOVERY.matcher(masked).find())) {
            add(findings, "customer_care",
                    "Uses a customer-care pretext with a remote-access or refund step", "high",
                    "Real support does not ask for screen sharing, remote access or an OTP. "
                            + "Use the number printed in your own app.",
                    ruleAdvice("customer_care"), firstMatch(CUSTOMER_CARE, masked));
        }
        if (LOAN.matcher(masked).find() && (feeRequest || LOAN_TRIGGER.matcher(masked).find())) {
            add(findings, "loan",
                    "Offers a pre-approved or instant loan and asks for a fee", "medium",
                    "Genuine lenders do not charge an advance fee to release a loan. "
                            + "Check the lender on the RBI register.",
                    ruleAdvice("loan"), firstMatch(LOAN, masked));
        }
        if (MARKETPLACE.matcher(masked).find()
                && (QR.matcher(masked).find() || otpRequest
                        || MARKETPLACE_TRIGGER.matcher(masked).find())) {
            add(findings, "marketplace",
                    "Uses a marketplace buyer or seller pretext with a QR, OTP or advance payment",
                    "medium",
                    "A buyer does not need your OTP or a QR scan to pay you. "
                            + "Keep the sale inside the platform.",
                    ruleAdvice("marketplace"), firstMatch(MARKETPLACE, masked));
        }
        if (GOV_SCHEME.matcher(masked).find()
                && (feeRequest || otpRequest || !urls.isEmpty())) {
            add(findings, "government_scheme",
                    "Uses a government scheme or subsidy pretext with a fee, OTP or link", "medium",
                    "Check schemes only on the official portal. A fee to receive a benefit is a warning sign.",
                    ruleAdvice("government_scheme"), firstMatch(GOV_SCHEME, masked));
        }
        if (ROMANCE.matcher(masked).find() && EMERGENCY.matcher(masked).find()
                && (MONEY_WORDS.matcher(masked).find() || !amounts.isEmpty())) {
            add(findings, "romance_emergency",
                    "Combines an online relationship with an emergency money request", "high",
                    "Verify the person through a channel you already trust before paying. "
                            + "A photo or video call can be reused.",
                    ruleAdvice("romance_emergency"), firstMatch(ROMANCE, masked));
        }
        if (PARCEL.matcher(masked).find() && PARCEL_TRIGGER.matcher(masked).find()
                && !MARKETPLACE.matcher(masked).find()) {
            add(findings, "parcel",
                    "Uses a parcel or courier pretext with a fee or link", "medium",
                    "Track a parcel only in the courier's official app. "
                            + "Do not pay a fee from a message link.",
                    ruleAdvice("parcel"), firstMatch(PARCEL, masked));
        }
        if (!amounts.isEmpty() && (feeRequest || prizeRequest)) {
            String first = amounts.get(0).trim();
            add(findings, "money_amount", "A specific amount is attached to the request", "medium",
                    "A precise figure adds false credibility. Treat any payment request as unverified.",
                    ruleAdvice("money_amount"),
                    first.length() > 24 ? first.substring(0, 24) : first);
        }

        String host = urls.isEmpty() ? "" : firstHost(urls.get(0));
        if (!urls.isEmpty()) {
            add(findings, "link", "Contains a web link", "info",
                    "The link is not opened here. Host: "
                            + (host.isEmpty() ? "unparseable" : host)
                            + ". Check the registered domain separately.",
                    ruleAdvice("link"), host);
        }

        int high = count(findings, "high");
        int medium = count(findings, "medium");
        String summary;
        if (high > 0) {
            summary = "Strong warning signs were found. Do not share codes or money; "
                    + "verify through an official channel.";
        } else if (medium > 0) {
            summary = "Some warning signs were found. Pause and verify independently before acting.";
        } else if (!findings.isEmpty()) {
            summary = "Only weak or informational signs were found. "
                    + "No rule can prove a message is safe.";
        } else {
            summary = "No known rule fired. This is not proof that the message is genuine.";
        }
        String level = high > 0 ? "high" : medium > 0 ? "medium" : "clean";
        String status = high > 0 ? STATUS_HIGH : medium > 0 ? STATUS_MEDIUM : STATUS_CLEAN;
        boolean warning = high > 0 || medium > 0;
        sort(findings);
        return new Result(false, true, warning, level, status, summary,
                null, null, channel, findings, LIMITATIONS);
    }

    public static Result checkUrl(String raw) {
        String value = clean(raw);
        List<Finding> findings = new ArrayList<>();
        if (value.isEmpty()) {
            add(findings, "empty", "No address was supplied", "info",
                    "Paste a link to check its structure. Nothing was opened.",
                    "Paste a web address to check its structure.", "");
            return new Result(true, false, false, "clean", "Nothing was checked.",
                    "Nothing was checked.", null, null, "url", findings, LIMITATIONS);
        }

        String withScheme = value.matches("^[a-zA-Z][a-zA-Z0-9+.-]*://.*")
                ? value
                : "https://" + value;
        URI uri;
        try {
            uri = new URI(withScheme);
        } catch (URISyntaxException exc) {
            uri = null;
        }
        String host = uri == null || uri.getHost() == null
                ? "" : uri.getHost().toLowerCase(Locale.US);
        if (uri == null || host.isEmpty()) {
            add(findings, "unparseable", "This is not a well-formed web address", "medium",
                    "A malformed address cannot be assessed. Do not open it to find out.",
                    "Do not open a malformed link. Ask the sender for the full address or use the official app.",
                    "");
            return new Result(true, false, true, "medium", STATUS_MEDIUM,
                    "The address could not be parsed; treat it as untrusted.",
                    null, null, "url", findings, LIMITATIONS);
        }

        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase(Locale.US);
        String[] labels = nonEmptyLabels(host);
        String registeredDomain = registeredDomain(labels);

        if (!scheme.equals("http") && !scheme.equals("https")) {
            add(findings, "non_web_scheme", "Not a normal web link", "medium",
                    "The scheme is " + scheme + ". Unexpected schemes can launch another app.",
                    "Open the organisation's official app or website instead of this link.", "");
        }
        if (uri.getRawUserInfo() != null && !uri.getRawUserInfo().isEmpty()) {
            add(findings, "credentials_in_url",
                    "The address embeds a username or password", "high",
                    "Everything before the @ is not the real site. The host that follows is the one that would load.",
                    "Do not sign in through a link that embeds a username or password. "
                            + "Type the known address yourself.",
                    "");
        }
        if (host.startsWith("[") || host.matches("^\\d{1,3}(\\.\\d{1,3}){3}$")) {
            add(findings, "ip_literal",
                    "A raw IP address is used instead of a domain name", "medium",
                    "Banks and government services publish named domains, not bare IP addresses.",
                    "Prefer the organisation's official named website.", "");
        }
        if (host.contains("xn--")) {
            add(findings, "punycode",
                    "The domain uses an encoded international name", "high",
                    "Punycode can render as look-alike letters. Read the decoded domain before trusting it.",
                    "Do not sign in or pay through this link without checking the real domain.", "");
        }
        if (uri.getPort() != -1 && uri.getPort() != 80 && uri.getPort() != 443) {
            add(findings, "unusual_port",
                    "The link uses port " + uri.getPort(), "medium",
                    "Consumer banking and government sites normally use the default HTTPS port.",
                    "Be cautious with links that use an unusual port.", "");
        }
        if (labels.length > 4) {
            add(findings, "many_subdomains", "The address stacks many subdomains", "low",
                    "The registered domain is " + registeredDomain
                            + ". Text before it can be chosen freely.",
                    "Check the registered domain, not the words placed before it.", "");
        }
        if (host.length() > 60) {
            add(findings, "long_host", "The hostname is unusually long", "low",
                    "Long hosts make it hard to see the real domain on a phone screen.",
                    "Check the registered domain, not the whole address.", "");
        }

        String brand = brandInHost(host, registeredDomain);
        if (brand != null) {
            add(findings, "brand_lookalike",
                    "The address mentions \u201c" + brand + "\u201d outside its real domain", "high",
                    "The registered domain here is " + registeredDomain
                            + ". A brand name in a subdomain or hyphenated host does not make it official.",
                    "Use the organisation's official app or type its known address yourself.", "");
        }
        if (SHORTENERS.contains(host) || SHORTENERS.contains(registeredDomain)) {
            add(findings, "shortened", "This is a link shortener", "medium",
                    "The destination is hidden until it is opened. Ask the sender for the full address instead.",
                    "Ask the sender for the full address before opening it.", "");
        }

        String path = (uri.getPath() == null ? "" : uri.getPath())
                + (uri.getQuery() == null ? "" : "?" + uri.getQuery());
        int pathWords = 0;
        String loweredPath = path.toLowerCase(Locale.US);
        for (String word : SENSITIVE_PATH_WORDS) {
            if (loweredPath.contains(word)) {
                pathWords++;
            }
        }
        if (pathWords >= 2) {
            add(findings, "sensitive_path",
                    "The path asks for account or verification actions", "low",
                    "Words in the path do not prove who owns the site. Check the registered domain instead.",
                    "Check the registered domain instead of words in the path.", "");
        }
        if (uri.getQuery() != null && ("?" + uri.getQuery()).length() > 180) {
            add(findings, "long_query", "The link carries a long query string", "low",
                    "Long parameters often carry tracking or redirect data. They can also hide the real destination.",
                    "Be cautious with long tracking or redirect strings.", "");
        }
        int encoded = 0;
        for (int i = 0; i + 2 < value.length(); i++) {
            if (value.charAt(i) == '%' && isHex(value.charAt(i + 1)) && isHex(value.charAt(i + 2))) {
                encoded++;
            }
        }
        if (encoded >= 3) {
            add(findings, "encoded", "The link contains heavy percent-encoding", "medium",
                    "Encoding can disguise the destination and the page path.",
                    "Do not open an encoded link from an unexpected message.", "");
        }

        int high = count(findings, "high");
        int medium = count(findings, "medium");
        int total = 0;
        for (Finding finding : findings) {
            if (isStructuralSeverity(finding.severity)) {
                total++;
            }
        }
        // Warning policy from shared/protection-rules.v1.json.
        boolean warning = high >= 1 || medium >= 2 || (medium >= 1 && total >= 2) || total >= 3;
        String level = high > 0 ? "high" : warning ? "medium" : "clean";
        String status;
        if ("high".equals(level)) {
            status = STATUS_HIGH;
        } else if ("medium".equals(level)) {
            status = STATUS_MEDIUM;
        } else if (!findings.isEmpty()) {
            status = "Some weak structural indicators were found. Verify the domain independently.";
        } else {
            status = STATUS_CLEAN;
        }
        String summary;
        if (high > 0) {
            summary = "At least one strong structural warning was found. "
                    + "Do not sign in or pay through this link.";
        } else if (!findings.isEmpty()) {
            summary = "Some structural warnings were found. "
                    + "Verify the registered domain through an official channel.";
        } else {
            summary = "No structural warning was found. "
                    + "This is not a guarantee that the site is safe.";
        }
        sort(findings);
        return new Result(true, true, warning, level, status, summary,
                host, registeredDomain, "url", findings, LIMITATIONS);
    }

    private static final Pattern OTP_ACTION = Pattern.compile(
            "\\b(share|send|reply|tell|give|provide|enter|submit|forward|confirm|stolen)\\b",
            Pattern.CASE_INSENSITIVE);

    static String ruleAdvice(String code) {
        switch (code) {
            case "otp_request":
                return "Do not share the OTP, PIN, password or any account access code with anyone. "
                        + "Genuine organisations do not ask for these.";
            case "credential_request":
                return "Never enter or share your password, PIN, CVV, card number or account "
                        + "credentials after following a link or message.";
            case "urgent_payment":
                return "Urgency is used to stop you checking. Pause and verify the sender through "
                        + "an official channel you already trust.";
            case "prize":
                return "A genuine prize does not need a processing fee, tax, OTP or bank details "
                        + "first. Do not pay to receive a prize.";
            case "advance_fee":
                return "Paying a fee to release money, a prize, a loan or a parcel is a classic "
                        + "advance-fee fraud.";
            case "digital_arrest":
                return "Real agencies do not demand payment or OTPs over a call or messaging app. "
                        + "Verify on an official number.";
            case "job":
                return "Genuine employers do not ask candidates to pay a registration, training or "
                        + "deposit fee. Do not pay to get a job.";
            case "investment":
                return "Guaranteed high returns do not exist. Check whether the entity is "
                        + "registered with SEBI or the relevant regulator.";
            case "banking_kyc":
                return "Open your bank's official app or call the number printed on your card. "
                        + "Do not use a link in the message.";
            case "upi_payment":
                return "A collect request can take money out when approved. Check the payee inside "
                        + "your own UPI app; receiving money never needs a PIN or QR scan.";
            case "qr_request":
                return "Scanning a payment QR sends money out; it does not receive money. "
                        + "Refunds never need a QR scan.";
            case "customer_care":
                return "Real support does not ask for screen sharing, remote access or an OTP. "
                        + "Use the number printed in your own app.";
            case "loan":
                return "Genuine lenders do not charge an advance fee to release a loan. "
                        + "Check the lender on the RBI register.";
            case "marketplace":
                return "A buyer does not need your OTP or a QR scan to pay you. "
                        + "Keep the sale inside the marketplace app.";
            case "government_scheme":
                return "Check schemes only on the official portal. "
                        + "A fee to receive a benefit is a warning sign.";
            case "romance_emergency":
                return "Verify the person through a channel you already trust before paying. "
                        + "A photo or video call can be reused.";
            case "parcel":
                return "Track a parcel only in the courier's official app. "
                        + "Do not pay a fee from a message link.";
            case "money_amount":
                return "A precise figure adds false credibility. "
                        + "Treat any payment request as unverified.";
            case "link":
                return "Do not open an unexpected link. Open the official app or type the "
                        + "organisation's known address yourself.";
            default:
                return "Pause and verify the sender through an official channel you already trust.";
        }
    }

    private static List<String> extractUrls(String text) {
        Set<String> unique = new LinkedHashSet<>();
        Matcher matcher = URL.matcher(text);
        while (matcher.find() && unique.size() < 10) {
            String link = matcher.group();
            while (!link.isEmpty()
                    && ".,;:!?)]}".indexOf(link.charAt(link.length() - 1)) >= 0) {
                link = link.substring(0, link.length() - 1);
            }
            if (!link.isEmpty()) {
                unique.add(link);
            }
        }
        return new ArrayList<>(unique);
    }

    private static String maskUrls(String text) {
        Matcher matcher = URL.matcher(text);
        StringBuilder builder = new StringBuilder(text.length());
        int last = 0;
        while (matcher.find()) {
            builder.append(text, last, matcher.start());
            for (int i = matcher.start(); i < matcher.end(); i++) {
                builder.append(' ');
            }
            last = matcher.end();
        }
        builder.append(text, last, text.length());
        return builder.toString();
    }

    private static List<String> findAll(Pattern pattern, String text) {
        List<String> values = new ArrayList<>();
        Matcher matcher = pattern.matcher(text);
        while (matcher.find()) {
            values.add(matcher.group().trim());
        }
        return values;
    }

    /**
     * True when the pattern matches somewhere without a clear negation shortly
     * before it, so "never share your OTP" is advice rather than a request.
     */
    private static boolean hasUnnegatedMatch(Pattern pattern, String text) {
        Matcher matcher = pattern.matcher(text);
        while (matcher.find()) {
            int start = matcher.start();
            String prefix = text.substring(Math.max(0, start - 30), start);
            if (!NEGATION.matcher(prefix).find()) {
                return true;
            }
        }
        return false;
    }

    private static String firstMatch(Pattern pattern, String text) {
        Matcher matcher = pattern.matcher(text);
        return matcher.find() ? matcher.group() : "";
    }

    private static void add(List<Finding> findings, String code, String label,
            String severity, String detail, String advice, String evidence) {
        findings.add(new Finding(code, label, detail, advice, evidence, severity));
    }

    private static int count(List<Finding> findings, String severity) {
        int total = 0;
        for (Finding finding : findings) {
            if (severity.equals(finding.severity)) {
                total++;
            }
        }
        return total;
    }

    private static boolean isStructuralSeverity(String severity) {
        return "high".equals(severity) || "medium".equals(severity) || "low".equals(severity);
    }

    private static void sort(List<Finding> findings) {
        findings.sort(Comparator.comparingInt(
                finding -> -rank(finding.severity)));
    }

    private static int rank(String severity) {
        if ("high".equals(severity)) {
            return 3;
        }
        if ("medium".equals(severity)) {
            return 2;
        }
        return "low".equals(severity) ? 1 : 0;
    }

    private static String firstHost(String link) {
        String trimmed = link;
        while (!trimmed.isEmpty()
                && ".,;:!?)]}".indexOf(trimmed.charAt(trimmed.length() - 1)) >= 0) {
            trimmed = trimmed.substring(0, trimmed.length() - 1);
        }
        String withScheme = trimmed.matches("^[a-zA-Z][a-zA-Z0-9+.-]*://.*")
                ? trimmed
                : "https://" + trimmed;
        try {
            URI uri = new URI(withScheme);
            String host = uri.getHost();
            return host == null ? "" : host.toLowerCase(Locale.US);
        } catch (URISyntaxException exc) {
            return "";
        }
    }

    private static String[] nonEmptyLabels(String host) {
        String[] raw = host.split("\\.");
        List<String> labels = new ArrayList<>();
        for (String label : raw) {
            if (!label.isEmpty()) {
                labels.add(label);
            }
        }
        return labels.toArray(new String[0]);
    }

    private static String brandInHost(String host, String registeredDomain) {
        int dot = registeredDomain.indexOf('.');
        String registeredFirst = dot >= 0 ? registeredDomain.substring(0, dot) : registeredDomain;
        String[] labels = host.split("\\.");
        for (String brand : BRANDS) {
            if (registeredFirst.equals(brand)) {
                continue;
            }
            for (String label : labels) {
                if (label.isEmpty()) {
                    continue;
                }
                for (String token : label.split("[^a-z0-9]+")) {
                    if (token.equals(brand) || (brand.length() >= 5
                            && token.replace('0', 'o').replace('3', 'e').equals(brand))) {
                        return brand;
                    }
                }
            }
        }
        return null;
    }

    private static String registeredDomain(String[] labels) {
        int count = labels.length;
        if (count >= 3) {
            String lastTwo = labels[count - 2] + "." + labels[count - 1];
            if (MULTI_SUFFIXES.contains(lastTwo)) {
                return labels[count - 3] + "." + lastTwo;
            }
        }
        if (count >= 2) {
            return labels[count - 2] + "." + labels[count - 1];
        }
        return labels.length == 0 ? "" : labels[0];
    }

    private static boolean isHex(char value) {
        return (value >= '0' && value <= '9')
                || (value >= 'a' && value <= 'f')
                || (value >= 'A' && value <= 'F');
    }

    static String clean(String value) {
        if (value == null) {
            return "";
        }
        return CONTROL.matcher(value).replaceAll(" ").trim();
    }
}
