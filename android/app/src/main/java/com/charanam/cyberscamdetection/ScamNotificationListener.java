package com.charanam.cyberscamdetection;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Experimental, opt-in automatic notification check.
 *
 * <p>Only notifications posted by apps the user explicitly selected are read,
 * and only while the feature is enabled and not paused. Text is processed in
 * memory with the same fixed local rules used by Share &amp; Analyze, then
 * discarded. There is no storage, no network call, no chat-history import, no
 * OTP collection and no attempt to bypass hidden content. The original
 * notification is never changed, dismissed or blocked.</p>
 */
public final class ScamNotificationListener extends NotificationListenerService {

    static final String CHANNEL_ID = "cg_smart_alerts";
    private static final long DEDUPE_WINDOW_MS = 10 * 60 * 1000L;
    private static final long MIN_INTERVAL_MS = 6 * 1000L;
    private static final int MAX_PER_HOUR = 20;
    private static final int MAX_TEXT = 4000;

    private static final Map<String, Long> RECENT = new LinkedHashMap<>();
    private static final ArrayDeque<Long> SENT_AT = new ArrayDeque<>();
    private static long lastAlertAt = 0L;

    @Override
    public void onListenerConnected() {
        super.onListenerConnected();
        ensureChannel(this);
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) {
        if (sbn == null || sbn.getNotification() == null) {
            return;
        }
        String pkg = sbn.getPackageName();
        if (pkg == null || pkg.equals(getPackageName())) {
            return; // Loop guard: never inspect our own warning.
        }
        if (!SmartAlerts.isActiveFor(this, pkg)) {
            return;
        }

        Notification notification = sbn.getNotification();
        if (notification.visibility == Notification.VISIBILITY_SECRET) {
            return; // Respect content the user chose to hide, including OTPs.
        }
        Bundle extras = notification.extras;
        if (extras == null) {
            return;
        }
        if (extras.getBoolean("android.isSensitive", false)) {
            return; // Do not process notifications explicitly marked sensitive.
        }

        String text = collectText(extras).trim();
        if (text.length() < 12) {
            return; // Too little context: fall back to manual Share & Analyze.
        }
        if (text.length() > MAX_TEXT) {
            text = text.substring(0, MAX_TEXT);
        }

        LocalRules.Result result = LocalRules.checkText(text);
        int high = 0;
        int medium = 0;
        List<String> reasons = new ArrayList<>();
        for (LocalRules.Finding finding : result.findings) {
            if ("high".equals(finding.severity)) {
                high++;
                if (reasons.size() < 2) {
                    reasons.add(finding.label);
                }
            } else if ("medium".equals(finding.severity)) {
                medium++;
                if (reasons.size() < 2) {
                    reasons.add(finding.label);
                }
            }
        }

        // Conservative threshold: one strong or at least two medium findings.
        if (high < 1 && medium < 2) {
            return;
        }
        if (!allowNow()) {
            return;
        }
        String key = pkg + "|" + text.hashCode();
        if (isDuplicate(key)) {
            return;
        }

        StringBuilder reasonBuilder = new StringBuilder();
        for (String item : reasons) {
            if (reasonBuilder.length() > 0) {
                reasonBuilder.append(" · ");
            }
            reasonBuilder.append(item);
        }
        String reason = reasonBuilder.length() == 0
                ? getString(R.string.alert_reason_generic)
                : reasonBuilder.toString();
        String channel = guessChannel(pkg);
        postWarning(pkg, text, reason, channel);
    }

    private String collectText(Bundle extras) {
        StringBuilder builder = new StringBuilder();
        append(builder, extras.getCharSequence(Notification.EXTRA_TITLE));
        append(builder, extras.getCharSequence(Notification.EXTRA_TEXT));
        append(builder, extras.getCharSequence(Notification.EXTRA_BIG_TEXT));
        append(builder, extras.getCharSequence(Notification.EXTRA_SUB_TEXT));
        return builder.toString();
    }

    private void append(StringBuilder builder, CharSequence value) {
        if (value == null) {
            return;
        }
        String text = value.toString().trim();
        if (text.isEmpty() || builder.indexOf(text) >= 0) {
            return;
        }
        if (builder.length() > 0) {
            builder.append(". ");
        }
        builder.append(text);
    }

    private static String guessChannel(String pkg) {
        String lower = pkg.toLowerCase();
        if (lower.contains("whatsapp") || lower.contains("telegram")) {
            return "whatsapp";
        }
        if (lower.contains("gm") || lower.contains("mail") || lower.contains("outlook")) {
            return "email";
        }
        return "sms";
    }

    private static synchronized boolean isDuplicate(String key) {
        long now = System.currentTimeMillis();
        Iterator<Map.Entry<String, Long>> iterator = RECENT.entrySet().iterator();
        while (iterator.hasNext()) {
            Map.Entry<String, Long> entry = iterator.next();
            if (now - entry.getValue() > DEDUPE_WINDOW_MS) {
                iterator.remove();
            }
        }
        Long previous = RECENT.get(key);
        if (previous != null && now - previous < DEDUPE_WINDOW_MS) {
            return true;
        }
        RECENT.put(key, now);
        return false;
    }

    private static synchronized boolean allowNow() {
        long now = System.currentTimeMillis();
        if (now - lastAlertAt < MIN_INTERVAL_MS) {
            return false;
        }
        while (!SENT_AT.isEmpty() && now - SENT_AT.peekFirst() > 60 * 60 * 1000L) {
            SENT_AT.pollFirst();
        }
        if (SENT_AT.size() >= MAX_PER_HOUR) {
            return false;
        }
        lastAlertAt = now;
        SENT_AT.addLast(now);
        return true;
    }

    static void ensureChannel(Context context) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) {
            return;
        }
        NotificationManager manager =
                (NotificationManager) context.getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager == null) {
            return;
        }
        NotificationChannel channel = new NotificationChannel(
                CHANNEL_ID,
                context.getString(R.string.alert_channel_name),
                NotificationManager.IMPORTANCE_HIGH);
        channel.setDescription(context.getString(R.string.alert_channel_description));
        channel.setLockscreenVisibility(Notification.VISIBILITY_PRIVATE);
        channel.enableVibration(true);
        manager.createNotificationChannel(channel);
    }

    private void postWarning(String pkg, String text, String reason, String channelKind) {
        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission("android.permission.POST_NOTIFICATIONS")
                != PackageManager.PERMISSION_GRANTED) {
            return;
        }
        ensureChannel(this);
        int id = 1000 + Math.abs((pkg + text).hashCode() % 90000);

        Intent open = new Intent(this, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        open.putExtra(SmartAlerts.EXTRA_ALERT_TEXT, text);
        open.putExtra(SmartAlerts.EXTRA_ALERT_CHANNEL, channelKind);
        open.putExtra(SmartAlerts.EXTRA_ALERT_SOURCE, pkg);
        PendingIntent content = PendingIntent.getActivity(
                this, id, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        PendingIntent dismiss = PendingIntent.getBroadcast(
                this, id + 1,
                new Intent(this, NotificationActionReceiver.class)
                        .setAction(NotificationActionReceiver.ACTION_DISMISS)
                        .putExtra(NotificationActionReceiver.EXTRA_NOTIFICATION_ID, id),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        PendingIntent pause = PendingIntent.getBroadcast(
                this, id + 2,
                new Intent(this, NotificationActionReceiver.class)
                        .setAction(NotificationActionReceiver.ACTION_PAUSE)
                        .putExtra(NotificationActionReceiver.EXTRA_NOTIFICATION_ID, id),
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        Notification.Builder builder = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(this, CHANNEL_ID)
                : new Notification.Builder(this);
        builder.setSmallIcon(R.drawable.ic_stat_cg)
                .setContentTitle(getString(R.string.alert_title))
                .setContentText(reason)
                .setStyle(new Notification.BigTextStyle().bigText(reason))
                .setContentIntent(content)
                .setAutoCancel(true)
                .setOnlyAlertOnce(true)
                .setCategory(Notification.CATEGORY_MESSAGE)
                .setVisibility(Notification.VISIBILITY_PRIVATE)
                .addAction(new Notification.Action.Builder(
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_advice), content).build())
                .addAction(new Notification.Action.Builder(
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_dismiss), dismiss).build())
                .addAction(new Notification.Action.Builder(
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_pause), pause).build());

        Notification.Builder publicBuilder = Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                ? new Notification.Builder(this, CHANNEL_ID)
                : new Notification.Builder(this);
        Notification publicVersion = publicBuilder
                .setSmallIcon(R.drawable.ic_stat_cg)
                .setContentTitle(getString(R.string.alert_public_title))
                .setContentText(getString(R.string.alert_public_text))
                .build();
        builder.setPublicVersion(publicVersion);

        NotificationManager manager =
                (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager != null) {
            manager.notify(id, builder.build());
        }
    }
}
