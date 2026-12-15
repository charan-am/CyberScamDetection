package com.charanam.cyberscamdetection;

import android.content.Context;
import android.content.SharedPreferences;

import java.util.LinkedHashSet;
import java.util.Set;

/**
 * Settings for the optional, experimental CG Smart Alerts notification check.
 *
 * <p>Only two things are stored: whether the user opted in and which apps they
 * selected. Notification text is never written to disk, logged or sent
 * anywhere. The feature is off by default and every automatic alert can be
 * paused from the notification itself.</p>
 */
final class SmartAlerts {

    static final String PREFS = "cyberguardian_settings";
    static final String PREF_ENABLED = "smart_alerts_enabled";
    static final String PREF_PAUSED = "smart_alerts_paused";
    static final String PREF_APPS = "smart_alerts_apps";

    static final String EXTRA_ALERT_TEXT = "cg_alert_text";
    static final String EXTRA_ALERT_CHANNEL = "cg_alert_channel";
    static final String EXTRA_ALERT_SOURCE = "cg_alert_source";

    /** Common messaging packages. The user must still tick each one. */
    static final String[][] CANDIDATES = {
            {"WhatsApp", "com.whatsapp"},
            {"Google Messages", "com.google.android.apps.messaging"},
            {"SMS (system)", "com.android.mms"},
            {"Gmail", "com.google.android.gm"},
            {"Telegram", "org.telegram.messenger"},
    };

    private SmartAlerts() {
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

    static boolean isActiveFor(Context context, String packageName) {
        return enabled(context)
                && !paused(context)
                && selectedApps(context).contains(packageName);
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
