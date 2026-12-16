package com.charanam.cyberscamdetection;

import java.lang.reflect.Field;
import java.util.Map;

/**
 * Desktop JVM checks for the pure CG Notification Shield decision logic:
 * consent, pause, package filtering, recursion guard, empty text, warning
 * threshold, duplicate suppression, cooldown, hourly limits and bounded memory.
 */
public final class NotificationShieldSmoke {

    private static int failures;

    public static void main(String[] args) throws Exception {
        checkPackageGate();
        checkTextAndThreshold();
        checkAlertGate();
        checkGateKeepsNoText();
        System.out.println(failures == 0
                ? "NOTIFICATION SHIELD SMOKE OK"
                : "NOTIFICATION SHIELD SMOKE FAILED: " + failures);
        if (failures != 0) {
            System.exit(1);
        }
    }

    private static void checkPackageGate() {
        String own = "com.charanam.cyberscamdetection";
        String chat = "com.whatsapp";
        expect("disabled".equals(NotificationShieldPolicy.packageRejection(
                false, false, own, chat, true)), "off by default rejects");
        expect("paused".equals(NotificationShieldPolicy.packageRejection(
                true, true, own, chat, true)), "paused rejects");
        expect("own_notification".equals(NotificationShieldPolicy.packageRejection(
                true, false, own, own, true)), "own warning is ignored (recursion guard)");
        expect("package_not_approved".equals(NotificationShieldPolicy.packageRejection(
                true, false, own, "com.example.other", false)), "unapproved package rejected");
        expect(NotificationShieldPolicy.packageRejection(
                true, false, own, chat, true) == null, "approved package allowed");
        expect("paused".equals(NotificationShieldPolicy.packageRejection(
                true, true, own, own, false)), "pause is checked before package content");
    }

    private static void checkTextAndThreshold() {
        expect(NotificationShieldPolicy.textTooShort("   "), "empty text rejected");
        expect(NotificationShieldPolicy.textTooShort("short"), "short text rejected");
        expect(!NotificationShieldPolicy.textTooShort("Please share your OTP now"),
                "normal text accepted");
        expect(NotificationShieldPolicy.isWarningWorthy(1, 0), "one high finding warns");
        expect(NotificationShieldPolicy.isWarningWorthy(0, 2), "two medium findings warn");
        expect(!NotificationShieldPolicy.isWarningWorthy(0, 1), "one medium finding is quiet");
        expect(!NotificationShieldPolicy.isWarningWorthy(0, 0), "clean stays quiet");
    }

    private static void checkAlertGate() {
        String chat = "com.whatsapp";
        String msgA = "Please share your OTP now to verify the account";
        String msgB = "Your account will be blocked. Complete KYC update now";
        long t = 1_000_000L;

        NotificationShieldPolicy.AlertGate gate =
                new NotificationShieldPolicy.AlertGate(600_000L, 6_000L, 20, 200);
        expect(gate.allow(chat, msgA, t), "first alert allowed");
        expect(!gate.allow(chat, msgA, t + 1_000L), "same message suppressed");
        expect(!gate.allow(chat, msgB, t + 2_000L), "cooldown suppresses rapid second alert");
        expect(!gate.allow(chat, msgA, t + 7_000L), "unchanged duplicate still suppressed");
        expect(gate.allow(chat, msgB, t + 7_000L), "different message after cooldown allowed");
        expect(gate.allow(chat, msgA, t + 610_000L), "message allowed again after dedupe window");

        NotificationShieldPolicy.AlertGate hourly =
                new NotificationShieldPolicy.AlertGate(600_000L, 6_000L, 3, 200);
        expect(hourly.allow(chat, "message one long enough", t), "hourly 1 allowed");
        expect(hourly.allow(chat, "message two long enough", t + 6_000L), "hourly 2 allowed");
        expect(hourly.allow(chat, "message three long enough", t + 12_000L), "hourly 3 allowed");
        expect(!hourly.allow(chat, "message four long enough", t + 18_000L),
                "hourly cap suppresses fourth");
        expect(hourly.allow(chat, "message four long enough", t + 4_000_000L),
                "after an hour the budget resets");

        NotificationShieldPolicy.AlertGate bounded =
                new NotificationShieldPolicy.AlertGate(600_000L, 1L, 1_000, 2);
        expect(bounded.allow(chat, "alpha message long enough", t), "bounded 1");
        expect(bounded.allow(chat, "bravo message long enough", t + 10L), "bounded 2");
        expect(bounded.allow(chat, "charlie message long enough", t + 20L), "bounded 3");
        expect(bounded.allow(chat, "alpha message long enough", t + 30L),
                "oldest dedupe key evicted when map is bounded");
    }

    @SuppressWarnings("unchecked")
    private static void checkGateKeepsNoText() throws Exception {
        NotificationShieldPolicy.AlertGate gate =
                new NotificationShieldPolicy.AlertGate(600_000L, 6_000L, 20, 200);
        String secret = "Your OTP is 483920 and card 4111 1111 1111 1111";
        expect(gate.allow("com.whatsapp", secret, 1_000_000L), "gate accepted synthetic sample");
        Field recentField = NotificationShieldPolicy.AlertGate.class
                .getDeclaredField("recent");
        recentField.setAccessible(true);
        Map<String, Long> recent = (Map<String, Long>) recentField.get(gate);
        boolean leaked = false;
        for (String key : recent.keySet()) {
            if (key.contains(secret) || key.contains("483920") || key.contains("4111")) {
                leaked = true;
            }
        }
        expect(!leaked, "dedupe map keeps only package + hash, never message text");
    }

    private static void expect(boolean condition, String description) {
        if (!condition) {
            failures++;
            System.out.println("  FAIL: " + description);
        }
    }

    private NotificationShieldSmoke() {
    }
}
