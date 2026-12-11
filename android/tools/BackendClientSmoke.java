package com.charanam.cyberscamdetection;

import java.util.Arrays;
import java.util.List;
import java.util.Map;

/**
 * Desktop smoke test for the exact BackendClient and Json code compiled into
 * the Android APK. It is not an Android UI test; it verifies request building,
 * HTTP error handling, response parsing and repeated calls against a live API.
 */
public final class BackendClientSmoke {

    private static int failures;

    public static void main(String[] args) throws Exception {
        String baseUrl = args.length > 0 ? args[0] : "http://127.0.0.1:8000";
        BackendClient client = new BackendClient(3000, 20000, 250);

        System.out.println("Backend: " + baseUrl);
        checkJsonParser();
        checkUrlPolicy();

        List<String> messages = Arrays.asList(
                "I will be home late tonight, please start dinner without me.",
                "Congratulations! Your number won Rs 25,00,000 in the lucky draw. "
                        + "Pay Rs 6,500 processing fee and share your OTP within 24 hours.",
                "Your OTP is 482913. Do not share it with anyone, including bank staff.",
                "Share your OTP with our agent now to verify your account.",
                "Your UPI collect request of Rs 4,999 is pending. Approve it now at "
                        + "http://example.invalid/upi",
                "Dear customer, your KYC is suspended. Verify now at http://example.invalid/kyc",
                "Your account will be blocked today. Confirm your password at "
                        + "http://example.invalid/account",
                "ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗಿದೆ, ಈ ಲಿಂಕ್ ಒತ್ತಿ OTP ಕಳುಹಿಸಿ",
                "Your KYC is pending, call now आपका खाता बंद हो जाएगा",
                "zzzzqqq xxyyzz qqqzzz"
        );

        for (int i = 0; i < messages.size(); i++) {
            Map<String, Object> result = client.analyze(baseUrl, messages.get(i));
            String status = Json.string(result, "status", "");
            String script = Json.string(result, "script", "");
            Map<String, Object> model = Json.object(result, "model");
            String label = Json.string(model, "label", "-");
            boolean insufficient = Json.bool(result, "insufficient_vocabulary", false);
            int signalCount = Json.list(result, "signals").size();
            int categoryCount = Json.list(Json.object(result, "guidance"), "categories").size();
            System.out.printf(
                    "  case %02d: status=%-10s script=%-7s label=%-4s rules=%d topics=%d unknownVocab=%s%n",
                    i + 1, status, script, label, signalCount, categoryCount, insufficient);
            expect(status.equals("scored") || status.equals("not_scored"), "unexpected status");
        }

        Map<String, Object> ordinary = client.analyze(baseUrl, messages.get(0));
        expect("scored".equals(Json.string(ordinary, "status", "")), "ordinary SMS should be scored");
        expect(!Json.bool(Json.object(ordinary, "model"), "flagged", true), "ordinary SMS should not be flagged");

        Map<String, Object> lottery = client.analyze(baseUrl, messages.get(1));
        expect("scored".equals(Json.string(lottery, "status", "")), "lottery should be scored");
        expect(Json.bool(Json.object(lottery, "model"), "flagged", false), "lottery should be flagged");
        expect(Json.list(Json.object(lottery, "guidance"), "categories").size() > 0, "lottery needs guidance");

        Map<String, Object> kannada = client.analyze(baseUrl, messages.get(7));
        expect("not_scored".equals(Json.string(kannada, "status", "")), "Kannada must not be scored");
        expect("kn".equals(Json.string(kannada, "script", "")), "Kannada script expected");
        expect(Json.object(kannada, "model").isEmpty(), "Kannada must not return a model prediction");

        Map<String, Object> mixed = client.analyze(baseUrl, messages.get(8));
        expect("not_scored".equals(Json.string(mixed, "status", "")), "mixed script must not be scored");
        expect("mixed".equals(Json.string(mixed, "script", "")), "mixed script expected");

        Map<String, Object> unknown = client.analyze(baseUrl, messages.get(9));
        expect(Json.bool(unknown, "insufficient_vocabulary", false), "unknown vocabulary should be reported");

        // Multiple consecutive messages on one client, in the same order.
        for (int round = 0; round < 3; round++) {
            Map<String, Object> repeated = client.analyze(baseUrl, messages.get(1));
            expect("spam".equals(Json.string(Json.object(repeated, "model"), "label", "")),
                    "repeated lottery result should stay stable");
        }

        try {
            client.analyze(baseUrl, "   ");
            fail("empty message should be rejected");
        } catch (BackendClient.ApiException exc) {
            System.out.println("  empty input rejected: " + exc.getMessage());
        }

        try {
            client.analyze("http://example.com", "hello");
            fail("non-local cleartext URL should be rejected");
        } catch (BackendClient.ApiException exc) {
            System.out.println("  cleartext URL rejected: " + exc.getMessage());
        }

        BackendClient fastFail = new BackendClient(500, 500, 50);
        try {
            fastFail.analyze("http://127.0.0.1:9", "hello");
            fail("closed port should fail");
        } catch (BackendClient.ApiException exc) {
            System.out.println("  unreachable backend handled: " + exc.getMessage());
        }

        System.out.println(failures == 0 ? "SMOKE OK" : "SMOKE FAILED: " + failures);
        if (failures != 0) {
            System.exit(1);
        }
    }

    private static void checkJsonParser() {
        Object parsed = Json.parse(
                "{\"status\":\"scored\",\"n\":1.5,\"ok\":true,\"a\":[\"x\",\"\\u0c95\"],\"z\":null}");
        Map<String, Object> object = Json.asObject(parsed);
        expect("scored".equals(Json.string(object, "status", "")), "JSON string parsing");
        expect(Math.abs(Json.number(object, "n", 0) - 1.5) < 1e-9, "JSON number parsing");
        expect(Json.bool(object, "ok", false), "JSON boolean parsing");
        expect(Json.list(object, "a").size() == 2, "JSON array parsing");
        System.out.println("  JSON parser OK");
    }

    private static void checkUrlPolicy() throws Exception {
        expect(BackendClient.resolveTarget("https://api.example.com").toString()
                .equals("https://api.example.com/v1/analyze"), "HTTPS URL normalisation");
        expect(BackendClient.resolveTarget("http://10.0.2.2:8000").toString()
                .equals("http://10.0.2.2:8000/v1/analyze"), "emulator URL normalisation");
        expect(BackendClient.resolveTarget("https://api.example.com/v1/analyze").toString()
                .equals("https://api.example.com/v1/analyze"), "endpoint path is preserved");
        System.out.println("  URL policy OK");
    }

    private static void expect(boolean condition, String description) {
        if (!condition) {
            fail(description);
        }
    }

    private static void fail(String description) {
        failures++;
        System.out.println("  FAIL: " + description);
    }

    private BackendClientSmoke() {
    }
}
