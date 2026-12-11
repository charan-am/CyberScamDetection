package com.charanam.cyberscamdetection;

/** Desktop smoke test for the exact offline rules compiled into the APK. */
public final class LocalRulesSmoke {

    private static int failures;

    public static void main(String[] args) {
        checkText();
        checkUrl();
        checkSafety();
        System.out.println(failures == 0 ? "LOCAL RULES SMOKE OK" : "LOCAL RULES SMOKE FAILED: " + failures);
        if (failures != 0) {
            System.exit(1);
        }
    }

    private static void checkText() {
        LocalRules.Result otp = LocalRules.checkText(
                "URGENT: You won Rs 25,00,000. Pay a processing fee of Rs 6,500 "
                        + "and share your OTP within 24 hours.");
        expect(otp.valid, "text should be valid");
        expect(has(otp, "otp_request"), "OTP rule");
        expect(has(otp, "urgency"), "urgency rule");
        expect(has(otp, "prize"), "prize rule");
        expect(has(otp, "advance_fee"), "advance-fee rule");
        expect(has(otp, "money_amount"), "amount rule");

        LocalRules.Result benign = LocalRules.checkText(
                "I will be home late tonight, please start dinner.");
        expect(benign.valid, "benign text is valid");
        expect(benign.findings.isEmpty(), "benign text has no findings");
        expect(benign.summary.contains("not proof"), "benign text is not called safe");

        LocalRules.Result empty = LocalRules.checkText("   ");
        expect(!empty.valid, "empty text is invalid");
        expect(empty.findings.isEmpty(), "empty text has no findings");

        LocalRules.Result control = LocalRules.checkText("my OTP\u0000 was stolen");
        expect(has(control, "otp_request"), "control characters are stripped");

        LocalRules.Result link = LocalRules.checkText(
                "Login at https://example.com/verify?token=SECRET-9917 now");
        expect(has(link, "link"), "link rule");
        String evidence = null;
        for (LocalRules.Finding finding : link.findings) {
            if ("link".equals(finding.code)) {
                evidence = finding.evidence;
            }
        }
        expect("example.com".equals(evidence), "link evidence is host-only");
        expect(!containsSecret(link), "query string is not retained");

        System.out.println("  text rules OK");
    }

    private static void checkUrl() {
        LocalRules.Result lookalike = LocalRules.checkUrl("https://sbi-kyc-verify.example/login");
        expect(lookalike.valid, "lookalike URL is parsed");
        expect(has(lookalike, "brand_lookalike"), "brand look-alike rule");
        expect("sbi-kyc-verify.example".equals(lookalike.registeredDomain),
                "registered domain is shown");

        LocalRules.Result official = LocalRules.checkUrl("https://www.sbi.co.in/personal-banking");
        expect(!has(official, "brand_lookalike"), "real brand domain is not flagged");

        LocalRules.Result ip = LocalRules.checkUrl("http://203.0.113.9:8080/login");
        expect(has(ip, "ip_literal"), "IP literal rule");
        expect(has(ip, "unusual_port"), "port rule");

        LocalRules.Result encoded = LocalRules.checkUrl(
                "https://user:pass@xn--pple-43d.com/%252e%252e%252faccount");
        expect(has(encoded, "credentials_in_url"), "credentials rule");
        expect(has(encoded, "punycode"), "punycode rule");
        expect(has(encoded, "encoded"), "encoding rule");

        LocalRules.Result shortener = LocalRules.checkUrl("https://a.b.c.d.bit.ly/xyz");
        expect(has(shortener, "shortened"), "shortener rule");
        expect(has(shortener, "many_subdomains"), "subdomain rule");

        LocalRules.Result empty = LocalRules.checkUrl("  ");
        expect(!empty.valid, "empty URL is invalid");
        expect(has(empty, "empty"), "empty URL finding");

        LocalRules.Result malformed = LocalRules.checkUrl("http://");
        expect(!malformed.valid, "malformed URL is invalid");
        expect(has(malformed, "unparseable"), "malformed URL finding");

        LocalRules.Result secret = LocalRules.checkUrl("https://example.com/?token=SECRET-9917");
        expect(!containsSecret(secret), "URL query is not retained");

        System.out.println("  URL rules OK");
    }

    private static void checkSafety() {
        LocalRules.Result result = LocalRules.checkUrl("https://example.com/");
        expect(!has(result, "safe"), "no rule claims safety");
        expect(result.summary.contains("not a guarantee"), "clean URL is not called safe");
        System.out.println("  honest wording OK");
    }

    private static boolean has(LocalRules.Result result, String code) {
        for (LocalRules.Finding finding : result.findings) {
            if (code.equals(finding.code)) {
                return true;
            }
        }
        return false;
    }

    private static boolean containsSecret(LocalRules.Result result) {
        for (LocalRules.Finding finding : result.findings) {
            if (finding.label.contains("SECRET-9917")
                    || finding.detail.contains("SECRET-9917")
                    || finding.evidence.contains("SECRET-9917")) {
                return true;
            }
        }
        return result.summary.contains("SECRET-9917");
    }

    private static void expect(boolean condition, String description) {
        if (!condition) {
            failures++;
            System.out.println("  FAIL: " + description);
        }
    }

    private LocalRulesSmoke() {
    }
}
