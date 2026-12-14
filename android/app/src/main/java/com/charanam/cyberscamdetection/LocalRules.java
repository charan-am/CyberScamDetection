package com.charanam.cyberscamdetection;

import java.net.URI;
import java.net.URISyntaxException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.regex.Pattern;

/**
 * Honest, dependency-free offline rules for the Android app.
 *
 * <p>This is not the machine-learning model and it never produces a fraud
 * probability. It exists so the app still offers useful, clearly-labelled
 * structural checks when the backend is unavailable or when the user chooses
 * "Offline rules only". The SMS model runs only on the server.</p>
 */
public final class LocalRules {

    public static final int MAX_TEXT_CHARS = 5000;

    private static final Pattern OTP = Pattern.compile(
            "\\b(otp|one[-\\s]?time\\s+(password|code|pin)|verification\\s+code|authentication\\s+code)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern CREDENTIAL = Pattern.compile(
            "\\b(password|upi\\s+pin|mpin|pin\\s+number)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern URGENCY = Pattern.compile(
            "\\b(urgent(ly)?|immediately|within\\s+\\d+\\s+(hours?|minutes?)|last\\s+chance|final\\s+notice|account\\s+(will\\s+be\\s+)?(blocked|suspended|closed))\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PRIZE = Pattern.compile(
            "\\b(won|winner|lottery|lucky\\s+draw|prize|reward|gift\\s+card|cashback)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern FEE = Pattern.compile(
            "\\b(processing\\s+fee|registration\\s+fee|delivery\\s+fee|customs\\s+(duty|fee)|security\\s+deposit|advance\\s+payment)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern AUTHORITY = Pattern.compile(
            "\\b(cbi|police|cyber\\s+cell|customs|income\\s+tax|trai|rbi|enforcement\\s+directorate|digital\\s+arrest|court\\s+notice)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern JOB = Pattern.compile(
            "\\b(work\\s+from\\s+home|part[-\\s]?time\\s+job|daily\\s+(income|payout)|earn\\s+(rs\\.?|inr|\\u20b9)|no\\s+experience)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern INVEST = Pattern.compile(
            "\\b(investment|trading\\s+tip|guaranteed\\s+return|double\\s+your\\s+money|crypto\\s+profit|forex\\s+signal)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern KYC = Pattern.compile(
            "\\b(kyc|know\\s+your\\s+customer|re[-\\s]?activate|update\\s+your\\s+(account|details)|pan\\s+card\\s+link)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern UPI = Pattern.compile(
            "\\b(upi|gpay|google\\s+pay|phonepe|paytm|collect\\s+request|payment\\s+request|upi\\s+id|vpa)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern PAY_ACTION = Pattern.compile(
            "\\b(pay|payment|transfer|send\\s+money|scan|approve|collect|request)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern QR = Pattern.compile("\\b(qr|qr\\s+code)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern QR_RECEIVE = Pattern.compile(
            "\\b(receive|refund|cashback|reward|verify|verification)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern SCAN = Pattern.compile("\\b(scan|scanning)\\b", Pattern.CASE_INSENSITIVE);
    private static final Pattern CUSTOMER_CARE = Pattern.compile(
            "\\b(customer\\s+care|customer\\s+support|helpline|toll[-\\s]?free|support\\s+executive)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern REMOTE_ACCESS = Pattern.compile(
            "\\b(anydesk|teamviewer|screen\\s+sharing|remote\\s+access|quick\\s+support)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern LOAN = Pattern.compile(
            "\\b(pre[-\\s]?approved\\s+loan|instant\\s+loan|personal\\s+loan|loan\\s+approved|loan\\s+disbursal|cibil\\s+score)\\b",
            Pattern.CASE_INSENSITIVE);
    private static final Pattern MARKETPLACE = Pattern.compile(
            "\\b(olx|quikr|facebook\\s+marketplace|marketplace|buyer|seller|army\\s+officer|order\\s+id)\\b",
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
            "secure", "account", "wallet", "refund", "reward", "gift");

    private LocalRules() {
    }

    public static final class Finding {
        public final String code;
        public final String label;
        public final String detail;
        public final String evidence;
        public final String severity;

        Finding(String code, String label, String detail, String evidence, String severity) {
            this.code = code;
            this.label = label;
            this.detail = detail;
            this.evidence = evidence == null ? "" : evidence;
            this.severity = severity;
        }
    }

    public static final class Result {
        public final boolean url;
        public final boolean valid;
        public final String summary;
        public final String host;
        public final String registeredDomain;
        public final List<Finding> findings;

        Result(boolean url, boolean valid, String summary, String host,
                String registeredDomain, List<Finding> findings) {
            this.url = url;
            this.valid = valid;
            this.summary = summary;
            this.host = host;
            this.registeredDomain = registeredDomain;
            this.findings = findings;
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

        java.util.regex.Matcher digits = LONG_DIGITS.matcher(text);
        StringBuffer buffer = new StringBuffer();
        while (digits.find()) {
            digits.appendReplacement(buffer, "[redacted]");
            count++;
        }
        digits.appendTail(buffer);
        text = buffer.toString();

        java.util.regex.Matcher code = SHORT_CODE.matcher(text);
        buffer = new StringBuffer();
        while (code.find()) {
            code.appendReplacement(buffer,
                    java.util.regex.Matcher.quoteReplacement(code.group(1) + "[redacted]"));
            count++;
        }
        code.appendTail(buffer);
        return new Redaction(buffer.toString(), count);
    }

    public static Result checkText(String raw) {
        String text = clean(raw);
        List<Finding> findings = new ArrayList<>();
        if (text.isEmpty()) {
            return new Result(false, false, "Paste a message to check.", null, null, findings);
        }
        String limited = text.length() > MAX_TEXT_CHARS ? text.substring(0, MAX_TEXT_CHARS) : text;

        addIf(OTP, limited, findings, "otp_request",
                "Asks for an OTP, verification code or PIN", "high",
                "No genuine bank, delivery company or government office needs your OTP. "
                        + "Sharing it can authorise a transfer.");
        addIf(CREDENTIAL, limited, findings, "credential_request",
                "Asks for a password or PIN", "high",
                "Legitimate services never ask for your password or UPI PIN over a message or call.");
        addIf(URGENCY, limited, findings, "urgency",
                "Uses urgency or a deadline", "medium",
                "Urgency is used to stop you checking through an independent channel.");
        addIf(PRIZE, limited, findings, "prize",
                "Claims you won a prize, lottery or reward", "medium",
                "A prize that requires payment or personal details first is a common advance-fee pattern.");
        addIf(FEE, limited, findings, "advance_fee",
                "Asks for an advance or processing fee", "high",
                "Paying a fee to release money or a parcel is a classic advance-fee fraud.");
        addIf(AUTHORITY, limited, findings, "authority_pressure",
                "Invokes police, customs, tax or another authority", "medium",
                "Real agencies do not demand payment or OTPs over a call or messaging app.");
        addIf(JOB, limited, findings, "job_offer",
                "Promises easy income or a work-from-home job", "medium",
                "Genuine employers do not ask candidates to pay a joining or training fee.");
        addIf(INVEST, limited, findings, "investment",
                "Promises investment returns or trading tips", "medium",
                "Guaranteed high returns are a warning sign. Check the entity on SEBI's register.");
        addIf(KYC, limited, findings, "banking_kyc",
                "Mentions KYC, reactivation or account details", "low",
                "Use the bank's own app or the number printed on your card. Do not use a link from the message.");

        if (UPI.matcher(limited).find() && PAY_ACTION.matcher(limited).find()) {
            add(findings, "upi_payment",
                    "Pushes a UPI payment, collect request or QR payment", "high",
                    "A collect request takes money out when approved. Check the payee inside your own UPI app.",
                    firstMatch(UPI, limited));
        }
        if (QR.matcher(limited).find() && SCAN.matcher(limited).find()
                && QR_RECEIVE.matcher(limited).find()) {
            add(findings, "qr_request",
                    "Asks you to scan a QR code to receive or verify something", "high",
                    "Scanning a payment QR sends money out; it does not receive money.",
                    firstMatch(QR, limited));
        }
        if (CUSTOMER_CARE.matcher(limited).find()
                && (REMOTE_ACCESS.matcher(limited).find()
                        || Pattern.compile("\\b(refund|blocked|suspended|install|download)\\b",
                                Pattern.CASE_INSENSITIVE).matcher(limited).find())) {
            add(findings, "customer_care",
                    "Uses a customer-care pretext with a remote-access or refund step", "high",
                    "Real support does not ask for screen sharing, remote access or an OTP.",
                    firstMatch(CUSTOMER_CARE, limited));
        }
        if (LOAN.matcher(limited).find()
                && (FEE.matcher(limited).find()
                        || Pattern.compile("\\b(processing|advance|deposit|whatsapp|telegram|link)\\b",
                                Pattern.CASE_INSENSITIVE).matcher(limited).find())) {
            add(findings, "loan",
                    "Offers a pre-approved or instant loan and asks for a fee", "medium",
                    "Genuine lenders do not charge an advance fee to release a loan.",
                    firstMatch(LOAN, limited));
        }
        if (MARKETPLACE.matcher(limited).find()
                && (QR.matcher(limited).find() || OTP.matcher(limited).find()
                        || Pattern.compile("\\b(advance|token|courier|screenshot)\\b",
                                Pattern.CASE_INSENSITIVE).matcher(limited).find())) {
            add(findings, "marketplace",
                    "Uses a marketplace buyer/seller pretext with a QR, OTP or advance payment", "medium",
                    "A buyer does not need your OTP or a QR scan to pay you.",
                    firstMatch(MARKETPLACE, limited));
        }
        if (GOV_SCHEME.matcher(limited).find()
                && (FEE.matcher(limited).find() || OTP.matcher(limited).find()
                        || URL.matcher(limited).find())) {
            add(findings, "government_scheme",
                    "Uses a government scheme or subsidy pretext with a fee, OTP or link", "medium",
                    "Check schemes only on the official portal. A fee to receive a benefit is a warning sign.",
                    firstMatch(GOV_SCHEME, limited));
        }
        if (ROMANCE.matcher(limited).find() && EMERGENCY.matcher(limited).find()
                && (MONEY_WORDS.matcher(limited).find() || AMOUNT.matcher(limited).find())) {
            add(findings, "romance_emergency",
                    "Combines an online relationship with an emergency money request", "high",
                    "Verify the person through a channel you already trust before paying.",
                    firstMatch(ROMANCE, limited));
        }
        if (PARCEL.matcher(limited).find() && PARCEL_TRIGGER.matcher(limited).find()) {
            add(findings, "parcel",
                    "Uses a parcel or courier pretext with a fee or link", "medium",
                    "Track a parcel only in the courier's official app. Do not pay a fee from a message link.",
                    firstMatch(PARCEL, limited));
        }

        java.util.regex.Matcher amounts = AMOUNT.matcher(limited);
        if (amounts.find() && (FEE.matcher(limited).find() || PRIZE.matcher(limited).find())) {
            add(findings, "money_amount",
                    "A specific amount is attached to the request", "medium",
                    "A precise figure adds false credibility. Treat any payment request as unverified.",
                    amounts.group().trim());
        }

        String host = firstHost(limited);
        if (!host.isEmpty()) {
            add(findings, "link", "Contains a web link", "info",
                    "The link is not opened here. Check the registered domain separately.", host);
        }

        int high = count(findings, "high");
        int medium = count(findings, "medium");
        String summary = high > 0
                ? "Strong warning signs were found. Do not share codes or money; verify through an official channel."
                : medium > 0
                        ? "Some warning signs were found. Pause and verify independently before acting."
                        : findings.isEmpty()
                                ? "No known rule fired. This is not proof that the message is genuine."
                                : "Only weak or informational signs were found. No rule can prove a message is safe.";
        sort(findings);
        return new Result(false, true, summary, null, null, findings);
    }

    public static Result checkUrl(String raw) {
        String value = clean(raw);
        List<Finding> findings = new ArrayList<>();
        if (value.isEmpty()) {
            add(findings, "empty", "No address was supplied", "info",
                    "Paste a link to check its structure. Nothing was opened.", "");
            return new Result(true, false, "Nothing was checked.", null, null, findings);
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
        String host = uri == null || uri.getHost() == null ? "" : uri.getHost().toLowerCase(Locale.US);
        if (uri == null || host.isEmpty()) {
            add(findings, "unparseable", "This is not a well-formed web address", "medium",
                    "A malformed address cannot be assessed. Do not open it to find out.", "");
            return new Result(true, false,
                    "The address could not be parsed; treat it as untrusted.", null, null, findings);
        }

        String scheme = uri.getScheme() == null ? "" : uri.getScheme().toLowerCase(Locale.US);
        String[] labels = host.split("\\.");
        String registeredDomain = registeredDomain(labels);

        if (!scheme.equals("http") && !scheme.equals("https")) {
            add(findings, "non_web_scheme", "Not a normal web link", "medium",
                    "The scheme is " + scheme + ". Unexpected schemes can launch another app.", "");
        }
        if (uri.getUserInfo() != null) {
            add(findings, "credentials_in_url",
                    "The address embeds a username or password", "high",
                    "Everything before the @ is not the real site. The host that follows is the one that would load.",
                    "");
        }
        if (host.startsWith("[") || host.matches("^\\d{1,3}(\\.\\d{1,3}){3}$")) {
            add(findings, "ip_literal",
                    "A raw IP address is used instead of a domain name", "medium",
                    "Banks and government services publish named domains, not bare IP addresses.", "");
        }
        if (host.contains("xn--")) {
            add(findings, "punycode",
                    "The domain uses an encoded international name", "high",
                    "Punycode can render as look-alike letters. Read the decoded domain before trusting it.",
                    "");
        }
        if (uri.getPort() != -1 && uri.getPort() != 80 && uri.getPort() != 443) {
            add(findings, "unusual_port",
                    "The link uses port " + uri.getPort(), "medium",
                    "Consumer banking and government sites normally use the default HTTPS port.",
                    "");
        }
        if (labels.length > 4) {
            add(findings, "many_subdomains", "The address stacks many subdomains", "low",
                    "The registered domain is " + registeredDomain
                            + ". Text before it can be chosen freely.", "");
        }
        if (host.length() > 60) {
            add(findings, "long_host", "The hostname is unusually long", "low",
                    "Long hosts make it hard to see the real domain on a phone screen.", "");
        }

        String brand = null;
        for (String candidate : BRANDS) {
            if (!registeredDomain.split("\\.")[0].equals(candidate) && host.contains(candidate)) {
                brand = candidate;
                break;
            }
        }
        if (brand != null) {
            add(findings, "brand_lookalike",
                    "The address mentions \u201c" + brand + "\u201d outside its real domain", "high",
                    "The registered domain here is " + registeredDomain
                            + ". A brand name in a subdomain or hyphenated host does not make it official.",
                    "");
        }
        if (SHORTENERS.contains(host) || SHORTENERS.contains(registeredDomain)) {
            add(findings, "shortened", "This is a link shortener", "medium",
                    "The destination is hidden until it is opened. Ask the sender for the full address instead.",
                    "");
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
                    "");
        }
        if (uri.getQuery() != null && uri.getQuery().length() > 180) {
            add(findings, "long_query", "The link carries a long query string", "low",
                    "Long parameters often carry tracking or redirect data. They can also hide the real destination.",
                    "");
        }
        int encoded = 0;
        for (int i = 0; i + 2 < value.length(); i++) {
            if (value.charAt(i) == '%' && isHex(value.charAt(i + 1)) && isHex(value.charAt(i + 2))) {
                encoded++;
            }
        }
        if (encoded >= 3) {
            add(findings, "encoded", "The link contains heavy percent-encoding", "medium",
                    "Encoding can disguise the destination and the page path.", "");
        }

        int high = count(findings, "high");
        int medium = count(findings, "medium");
        String summary;
        if (high > 0) {
            summary = "At least one strong structural warning was found. Do not sign in or pay through this link.";
        } else if (!findings.isEmpty()) {
            summary = "Some structural warnings were found. Verify the registered domain through an official channel.";
        } else {
            summary = "No structural warning was found. This is not a guarantee that the site is safe.";
        }
        sort(findings);
        return new Result(true, true, summary, host, registeredDomain, findings);
    }

    private static void addIf(Pattern pattern, String text, List<Finding> findings,
            String code, String label, String severity, String detail) {
        if (pattern.matcher(text).find()) {
            findings.add(new Finding(code, label, detail, "", severity));
        }
    }

    private static String firstMatch(Pattern pattern, String text) {
        java.util.regex.Matcher matcher = pattern.matcher(text);
        return matcher.find() ? matcher.group() : "";
    }

    private static void add(List<Finding> findings, String code, String label,
            String severity, String detail, String evidence) {
        findings.add(new Finding(code, label, detail, evidence, severity));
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

    private static String firstHost(String text) {
        java.util.regex.Matcher matcher = URL.matcher(text);
        if (!matcher.find()) {
            return "";
        }
        String link = matcher.group();
        while (!link.isEmpty() && ".,;:!?)]}".indexOf(link.charAt(link.length() - 1)) >= 0) {
            link = link.substring(0, link.length() - 1);
        }
        String withScheme = link.matches("^[a-zA-Z][a-zA-Z0-9+.-]*://.*")
                ? link
                : "https://" + link;
        try {
            String host = new URI(withScheme).getHost();
            return host == null ? "" : host.toLowerCase(Locale.US);
        } catch (URISyntaxException exc) {
            return "";
        }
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
