package com.charanam.cyberscamdetection;

import android.app.NotificationManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * Handles the Dismiss action on a CG Notification Shield warning.
 *
 * <p>Dismissing only removes that one CG warning notification. It does not
 * touch the original message notification, does not change any shield setting
 * and does not read, open or delete anything else.</p>
 */
public final class NotificationActionReceiver extends BroadcastReceiver {

    public static final String ACTION_DISMISS = "com.charanam.cyberscamdetection.DISMISS_WARNING";
    public static final String EXTRA_NOTIFICATION_ID = "notification_id";

    @Override
    public void onReceive(Context context, Intent intent) {
        if (intent == null || !ACTION_DISMISS.equals(intent.getAction())) {
            return;
        }
        int id = intent.getIntExtra(EXTRA_NOTIFICATION_ID, -1);
        if (id == -1) {
            return;
        }
        NotificationManager manager =
                (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager != null) {
            manager.cancel(id);
        }
    }
}
