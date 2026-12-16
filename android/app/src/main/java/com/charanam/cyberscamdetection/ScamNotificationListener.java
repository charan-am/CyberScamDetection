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

import java.util.ArrayList;
import java.util.List;

/**
 * CG Notification Shield: an experimental, opt-in on-device check for new
 * message notifications.
 *
 * <p>Only notifications posted by apps the user explicitly approved are read,
 * and only while the shield is turned on and not paused. The package name is
 * checked before any notification content is touched. Notifications marked
 * secret, sensitive or group summaries are skipped, and existing notification
 * history is never enumerated. Text is processed
 * in memory with the same fixed local rules used by Share &amp; Analyze, then
 * discarded: there is no storage of message content, no network call, no
 * logging and no telemetry. The original notification is never changed,
 * dismissed, opened or blocked; the shield posts a separate warning that the
 * user can dismiss without touching any other notification.</p>
 */
public final class ScamNotificationListener extends NotificationListenerService {

    static final String CHANNEL_ID = "cg_notification_shield";
    private static final int MAX_TEXT = 4000;

    /** In-memory only: duplicate suppression and rate limiting. */
    private static final NotificationShieldPolicy.AlertGate GATE =
            new NotificationShieldPolicy.AlertGate(
                    10 * 60 * 1000L, 6 * 1000L, 20, 200);

    @Override
    public void onListenerConnected() {
        super.onListenerConnected();
        ensureChannel(this);
    }

    @Override
    public void onNotificationPosted(StatusBarNotification sbn) {
        if (sbn == null) {
            return;
        }
        String pkg = sbn.getPackageName();
        // Consent, pause state, loop guard (own warning) and the approved
        // package allow-list are checked before any content or extras are read.
        String packageRejection = NotificationShieldPolicy.packageRejection(
                NotificationShield.enabled(this),
                NotificationShield.paused(this),
                getPackageName(),
                pkg,
                NotificationShield.isApprovedPackage(this, pkg));
        if (packageRejection != null) {
            return;
        }

        Notification notification = sbn.getNotification();
        if (notification == null || notification.visibility == Notification.VISIBILITY_SECRET) {
            return; // Respect content the user chose to hide, including OTPs.
        }
        if ((notification.flags & Notification.FLAG_GROUP_SUMMARY) != 0) {
            return; // Group summaries repeat content from the individual notifications.
        }
        Bundle extras = notification.extras;
        if (extras == null) {
            return;
        }
        if (extras.getBoolean("android.isSensitive", false)
                || extras.getBoolean("android.isRedacted", false)) {
            return; // Do not process notifications explicitly marked sensitive.
        }

        String text = collectText(extras).trim();
        if (NotificationShieldPolicy.textTooShort(text)) {
            return; // Too little context: fall back to manual Share & Analyze.
        }
        if (text.length() > MAX_TEXT) {
            text = text.substring(0, MAX_TEXT);
        }

        if (!SEEN.allow(pkg, text, android.os.SystemClock.elapsedRealtime())) return;
        String channelKind = guessChannel(pkg);
        LocalRules.Result result = LocalRules.checkText(text, channelKind);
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

        // Notification policy in shared/protection-rules.v1.json:
        // one high or at least two medium findings.
        if (!NotificationShieldPolicy.isWarningWorthy(high, medium)) {
            return;
        }
        if (!GATE.allow(pkg, text, android.os.SystemClock.elapsedRealtime())) {
            return; // duplicate unchanged message, cooldown or hourly limit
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
        postWarning(result.findings.get(0).code, reason);
    }

    private String collectText(Bundle extras) {
        StringBuilder builder = new StringBuilder();
        append(builder, extras.getCharSequence(Notification.EXTRA_TEXT));
        append(builder, extras.getCharSequence(Notification.EXTRA_BIG_TEXT));
        return builder.toString();
    }

    private void append(StringBuilder builder, CharSequence value) {
        if (value == null) {
            return;
        }
        String text = value.subSequence(0, Math.min(value.length(), MAX_TEXT)).toString().trim();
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

    private static final NotificationShieldPolicy.AlertGate SEEN =
            new NotificationShieldPolicy.AlertGate(600_000L, 0, 10000, 200);

    private void postWarning(String rule, String reason) {
        if (Build.VERSION.SDK_INT >= 33
                && checkSelfPermission("android.permission.POST_NOTIFICATIONS")
                != PackageManager.PERMISSION_GRANTED) {
            return;
        }
        ensureChannel(this);
        int id = android.view.View.generateViewId();

        Intent open = new Intent(this, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        open.putExtra(NotificationShield.EXTRA_ALERT_RULE, rule);
        PendingIntent content = PendingIntent.getActivity(
                this, id, open,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        Intent whyIntent = new Intent(open);
        whyIntent.setAction("com.charanam.cyberscamdetection.WHY");
        whyIntent.putExtra(NotificationShield.EXTRA_ALERT_WHY, true);
        PendingIntent why = PendingIntent.getActivity(
                this, id + 1, whyIntent,
                PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);

        PendingIntent dismiss = PendingIntent.getBroadcast(
                this, id + 2,
                new Intent(this, NotificationActionReceiver.class)
                        .setAction(NotificationActionReceiver.ACTION_DISMISS)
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
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_view), content).build())
                .addAction(new Notification.Action.Builder(
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_why), why).build())
                .addAction(new Notification.Action.Builder(
                        R.drawable.ic_stat_cg, getString(R.string.alert_action_dismiss), dismiss).build());

        // Lock-screen public version: no message, OTP, account or sender preview.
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
