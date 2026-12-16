package com.charanam.cyberscamdetection;

import java.util.ArrayDeque;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Pure, Android-free decision helpers for CG Notification Shield.
 *
 * <p>Keeping these rules in plain Java lets the desktop JVM smoke test verify
 * consent, package filtering, recursion prevention (ignoring our own package),
 * the warning threshold, duplicate suppression and rate limiting without a
 * device. The helpers never perform I/O and never keep message text: the
 * duplicate key is the package name plus the message hash code only.</p>
 */
final class NotificationShieldPolicy {

    static final int MIN_TEXT_CHARS = 12;
    static final int NOTIFICATION_MIN_HIGH = 1;
    static final int NOTIFICATION_MIN_MEDIUM = 2;

    private NotificationShieldPolicy() {
    }

    /**
     * Checks that must happen before any notification content is read.
     * Returns null when the notification may be inspected, otherwise a short
     * machine-readable reason.
     */
    static String packageRejection(boolean enabled, boolean paused, String ownPackage,
            String pkg, boolean approved) {
        if (!enabled) {
            return "disabled";
        }
        if (paused) {
            return "paused";
        }
        if (pkg == null || pkg.isEmpty() || pkg.equals(ownPackage)) {
            return "own_notification";
        }
        if (!approved) {
            return "package_not_approved";
        }
        return null;
    }

    static boolean textTooShort(String text) {
        return text == null || text.trim().length() < MIN_TEXT_CHARS;
    }

    /** Notification threshold from shared/protection-rules.v1.json. */
    static boolean isWarningWorthy(int high, int medium) {
        return high >= NOTIFICATION_MIN_HIGH || medium >= NOTIFICATION_MIN_MEDIUM;
    }

    /**
     * In-memory duplicate suppression and rate limiting. Only a package name
     * plus a hash code is kept, never the checked text.
     */
    static final class AlertGate {
        private static final long HOUR_MS = 60 * 60 * 1000L;
        private final long dedupeWindowMs;
        private final long minIntervalMs;
        private final int maxPerHour;
        private final int maxKeys;
        private final Map<String, Long> recent = new LinkedHashMap<>();
        private final ArrayDeque<Long> sentAt = new ArrayDeque<>();
        private boolean hasSent = false;
        private long lastAlertAt = 0L;

        AlertGate(long dedupeWindowMs, long minIntervalMs, int maxPerHour, int maxKeys) {
            this.dedupeWindowMs = dedupeWindowMs;
            this.minIntervalMs = minIntervalMs;
            this.maxPerHour = maxPerHour;
            this.maxKeys = maxKeys;
        }

        synchronized boolean allow(String pkg, String text, long now) {
            Iterator<Map.Entry<String, Long>> iterator = recent.entrySet().iterator();
            while (iterator.hasNext()) {
                Map.Entry<String, Long> entry = iterator.next();
                if (now - entry.getValue() > dedupeWindowMs) {
                    iterator.remove();
                }
            }
            String key = pkg + "|" + (text == null ? 0 : text.hashCode());
            Long previous = recent.get(key);
            if (previous != null && now - previous < dedupeWindowMs) {
                return false; // duplicate unchanged message
            }
            while (!sentAt.isEmpty() && now - sentAt.peekFirst() > HOUR_MS) {
                sentAt.pollFirst();
            }
            if (hasSent && now - lastAlertAt < minIntervalMs) {
                return false; // cooldown between alerts
            }
            if (sentAt.size() >= maxPerHour) {
                return false; // hourly budget reached
            }
            while (recent.size() >= maxKeys && !recent.isEmpty()) {
                Iterator<String> oldest = recent.keySet().iterator();
                oldest.next();
                oldest.remove();
            }
            recent.put(key, now);
            sentAt.addLast(now);
            lastAlertAt = now;
            hasSent = true;
            return true;
        }
    }
}
