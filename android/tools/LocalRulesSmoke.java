package com.charanam.cyberscamdetection;

/** Desktop smoke test for the exact offline rules compiled into the APK. */
public final class LocalRulesSmoke {

    private static int failures;

    public static void main(String[] args) {
        checkText();
        checkUrl();
        checkExpandedRules();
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
        expect(has(otp, "urgent_payment"), "urgency rule");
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

    private static void checkExpandedRules() {
        expect(has(LocalRules.checkText(
                "You have a pending collect request on GPay. Approve the UPI request."),
                "upi_payment"), "UPI collect rule");
        expect(has(LocalRules.checkText(
                "Scan this QR code to receive your refund of Rs 500."),
                "qr_request"), "QR receive rule");
        expect(has(LocalRules.checkText(
                "Amazon customer care helpline: install AnyDesk for support and get your refund."),
                "customer_care"), "customer-care rule");
        expect(has(LocalRules.checkText(
                "Pre-approved personal loan approved. Pay the processing fee for disbursal."),
                "loan"), "loan rule");
        expect(has(LocalRules.checkText(
                "OLX buyer here. Scan this QR for the courier charge and send a screenshot."),
                "marketplace"), "marketplace rule");
        expect(has(LocalRules.checkText(
                "PM Kisan government scheme: pay the registration fee and share OTP to apply."),
                "government_scheme"), "government-scheme rule");
        expect(has(LocalRules.checkText(
                "My dear, I love you. I am stranded and need money for a hospital emergency."),
                "romance_emergency"), "romance-emergency rule");
        expect(has(LocalRules.checkText(
                "Your courier parcel is held at customs. Pay the duty charge to release it."),
                "parcel"), "parcel rule");

        LocalRules.Result routine = LocalRules.checkText(
                "Rs 2,500 debited from A/c XX1234 on 01-01. Available balance Rs 10,000.");
        expect(routine.findings.isEmpty(), "routine debit alert is not a scam");
        LocalRules.Result job = LocalRules.checkText(
                "Interview scheduled tomorrow at 10 AM for the software engineer role. "
                        + "Please carry your resume.");
        expect(job.findings.isEmpty(), "genuine interview invite is not flagged");
        LocalRules.Result salary = LocalRules.checkText(
                "Your salary of Rs 50,000 was credited to your account. Thank you.");
        expect(salary.findings.isEmpty(), "genuine salary credit is not flagged");

        LocalRules.Redaction redacted = LocalRules.redactSensitive(
                "Your OTP is 483920 and card 4111 1111 1111 1111");
        expect(redacted.count >= 2, "redaction replaces code and card number");
        expect(!redacted.text.contains("483920"), "OTP is not retained");
        expect(!redacted.text.contains("4111"), "card number is not retained");
        expect(redacted.text.contains("[redacted]"), "redaction marker is visible");
        expect(LocalRules.redactSensitive("Hello there").count == 0,
                "plain text needs no redaction");

        System.out.println("  expanded rules and redaction OK");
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
