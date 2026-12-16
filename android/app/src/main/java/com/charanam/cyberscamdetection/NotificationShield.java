package com.charanam.cyberscamdetection;

import android.content.Context;
import android.content.SharedPreferences;

import java.util.LinkedHashSet;
import java.util.Set;

/**
 * Settings for the optional, experimental CG Notification Shield.
 *
 * <p>Only two things are stored: whether the user completed the opt-in and
 * which apps they approved. Notification text is never written to disk, logged
 * or sent anywhere. The shield is off by default, the user must grant
 * notification access in Android Settings, and every check can be paused or
 * turned off again from the app at any time.</p>
 */
final class NotificationShield {

    static final String PREFS = "cg_notification_shield_settings";
    static final String PREF_ENABLED = "shield_enabled";
    static final String PREF_PAUSED = "shield_paused";
    static final String PREF_APPS = "shield_apps";

    static final String EXTRA_ALERT_RULE = "cg_alert_rule";
    static final String EXTRA_ALERT_WHY = "cg_alert_show_why";

    /** Common messaging packages. The user must still tick each one. */
    static final String[][] CANDIDATES = {
            {"WhatsApp", "com.whatsapp"},
            {"Google Messages", "com.google.android.apps.messaging"},
            {"SMS (system)", "com.android.mms"},
            {"Messages (Android Open Source)", "com.android.messaging"},
            {"Gmail", "com.google.android.gm"},
            {"Telegram", "org.telegram.messenger"},
    };

    private NotificationShield() {
    }

    private static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    static boolean enabled(Context context) {
        return prefs(context).getBoolean(PREF_ENABLED, false);
    }

    static void setEnabled(Context context, boolean value) {
        prefs(context).edit().putBoolean(PREF_ENABLED, value).apply();
        if (!value) {
            setPaused(context, false);
        }
    }

    static boolean paused(Context context) {
        return prefs(context).getBoolean(PREF_PAUSED, false);
    }

    static void setPaused(Context context, boolean value) {
        prefs(context).edit().putBoolean(PREF_PAUSED, value).apply();
    }

    static Set<String> selectedApps(Context context) {
        String stored = prefs(context).getString(PREF_APPS, "");
        Set<String> result = new LinkedHashSet<>();
        if (stored == null || stored.trim().isEmpty()) {
            return result;
        }
        for (String item : stored.split(",")) {
            String value = item.trim();
            if (!value.isEmpty()) {
                result.add(value);
            }
        }
        return result;
    }

    static void setAppSelected(Context context, String packageName, boolean selected) {
        if (packageName == null || packageName.isEmpty()) {
            return;
        }
        Set<String> apps = selectedApps(context);
        if (selected) {
            apps.add(packageName);
        } else {
            apps.remove(packageName);
        }
        StringBuilder joined = new StringBuilder();
        for (String app : apps) {
            if (joined.length() > 0) {
                joined.append(',');
            }
            joined.append(app);
        }
        prefs(context).edit().putString(PREF_APPS, joined.toString()).apply();
    }

    /** Package allow-list check, performed before any notification content is read. */
    static boolean isApprovedPackage(Context context, String packageName) {
        return packageName != null && selectedApps(context).contains(packageName);
    }

    static boolean isActiveFor(Context context, String packageName) {
        return enabled(context)
                && !paused(context)
                && isApprovedPackage(context, packageName);
    }

    static String candidateLabels() {
        StringBuilder builder = new StringBuilder();
        for (String[] row : CANDIDATES) {
            if (builder.length() > 0) {
                builder.append(", ");
            }
            builder.append(row[0]);
        }
        return builder.toString();
    }
}
