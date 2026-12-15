package com.charanam.cyberscamdetection;

import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * Handles the two non-navigation actions on a CG Smart Alert:
 * dismiss this warning, or pause automatic protection.
 */
public final class NotificationActionReceiver extends BroadcastReceiver {

    public static final String ACTION_PAUSE = "com.charanam.cyberscamdetection.PAUSE_PROTECTION";
    public static final String ACTION_DISMISS = "com.charanam.cyberscamdetection.DISMISS_WARNING";
    public static final String EXTRA_NOTIFICATION_ID = "notification_id";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null || intent.getAction() == null) {
            return;
        }
        int id = intent.getIntExtra(EXTRA_NOTIFICATION_ID, -1);
        NotificationManager manager =
                (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
        if (ACTION_PAUSE.equals(intent.getAction())) {
            SmartAlerts.setPaused(context, true);
            if (manager != null && id != -1) {
                manager.cancel(id);
            }
        } else if (ACTION_DISMISS.equals(intent.getAction())) {
            if (manager != null && id != -1) {
                manager.cancel(id);
            }
        }
    }
}
