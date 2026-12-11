package com.charanam.cyberscamdetection;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Single-screen Android client for the CyberScamDetection backend.
 *
 * <p>It accepts shared text from other apps, lets the user review it, and only
 * then sends it to the configured analysis service. The message is held in
 * memory for the current screen only. It is never read from the SMS inbox,
 * written to storage, attached to an intent, or logged.</p>
 */
public final class MainActivity extends Activity {

    private static final int BACKGROUND = Color.rgb(10, 20, 32);
    private static final int SURFACE = Color.rgb(14, 33, 50);
    private static final int TEXT_PRIMARY = Color.rgb(234, 246, 255);
    private static final int TEXT_MUTED = Color.rgb(157, 180, 199);
    private static final int ACCENT = Color.rgb(89, 201, 232);
    private static final int WARNING = Color.rgb(255, 184, 77);
    private static final int ERROR = Color.rgb(255, 107, 107);
    private static final int SUCCESS = Color.rgb(53, 208, 127);

    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final BackendClient backendClient = new BackendClient();

    private EditText backendInput;
    private EditText messageInput;
    private Button analyseButton;
    private TextView statusView;
    private LinearLayout resultContainer;
    private int generation;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(buildLayout());
        applyShareIntent(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        applyShareIntent(intent);
    }

    @Override
    protected void onDestroy() {
        generation++;
        executor.shutdownNow();
        super.onDestroy();
    }

    private View buildLayout() {
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(BACKGROUND);
        scroll.setFillViewport(true);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(20), dp(24), dp(20), dp(32));
        scroll.addView(root, new ScrollView.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        TextView title = text("Cyber Scam Detection", 26, TEXT_PRIMARY, true);
        root.addView(title);

        TextView subtitle = text(
                "Share & Analyze — a second opinion on a suspicious SMS. "
                        + "The message is sent to the backend you configure below.",
                14, TEXT_MUTED, false);
        subtitle.setPadding(0, dp(6), 0, dp(18));
        root.addView(subtitle);

        root.addView(label("Backend service URL"));
        backendInput = new EditText(this);
        backendInput.setSingleLine(true);
        backendInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        backendInput.setText(getString(R.string.backend_url));
        backendInput.setTextColor(TEXT_PRIMARY);
        backendInput.setHintTextColor(TEXT_MUTED);
        backendInput.setHint("https://your-backend.example.com");
        root.addView(backendInput, matchWrap());

        TextView backendHelp = text(
                "Use https:// for a deployed backend. Plain http:// is accepted only for "
                        + "10.0.2.2 (emulator) or 127.0.0.1 with adb reverse.",
                12, TEXT_MUTED, false);
        backendHelp.setPadding(0, dp(2), 0, dp(12));
        root.addView(backendHelp);

        root.addView(label("Message to review"));
        messageInput = new EditText(this);
        messageInput.setGravity(Gravity.TOP | Gravity.START);
        messageInput.setMinLines(5);
        messageInput.setMaxLines(10);
        messageInput.setInputType(InputType.TYPE_CLASS_TEXT
                | InputType.TYPE_TEXT_FLAG_MULTI_LINE
                | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        messageInput.setTextColor(TEXT_PRIMARY);
        messageInput.setHintTextColor(TEXT_MUTED);
        messageInput.setHint("Paste or share the SMS here. Never paste a real OTP, PIN or card number.");
        root.addView(messageInput, matchWrap());

        TextView privacy = text(
                "Privacy: this app does not read your SMS inbox, does not save the message, "
                        + "and does not open links. It sends only the text you approve to the "
                        + "configured backend. Do not submit real OTPs, PINs, CVVs or account numbers.",
                12, TEXT_MUTED, false);
        privacy.setPadding(0, dp(8), 0, dp(14));
        root.addView(privacy);

        LinearLayout buttons = new LinearLayout(this);
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        analyseButton = new Button(this);
        analyseButton.setText("Analyze message");
        analyseButton.setOnClickListener(v -> analyse());
        buttons.addView(analyseButton, weighted());

        Button clearButton = new Button(this);
        clearButton.setText("Clear");
        clearButton.setOnClickListener(v -> clearMessage());
        buttons.addView(clearButton, weighted());
        root.addView(buttons, matchWrap());

        statusView = text("", 14, TEXT_MUTED, false);
        statusView.setPadding(0, dp(14), 0, dp(8));
        statusView.setVisibility(View.GONE);
        root.addView(statusView);

        resultContainer = new LinearLayout(this);
        resultContainer.setOrientation(LinearLayout.VERTICAL);
        root.addView(resultContainer, matchWrap());

        TextWatcher invalidator = new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {
            }

            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {
                invalidateResult();
            }

            @Override
            public void afterTextChanged(Editable s) {
            }
        };
        messageInput.addTextChangedListener(invalidator);
        backendInput.addTextChangedListener(invalidator);

        return scroll;
    }

    private void applyShareIntent(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) {
            return;
        }
        String type = intent.getType();
        if (type != null && !"text/plain".equals(type)) {
            return;
        }
        CharSequence shared = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
        if (shared == null || shared.toString().trim().isEmpty()) {
            return;
        }
        generation++;
        resultContainer.removeAllViews();
        messageInput.setText(shared.toString().trim());
        messageInput.setSelection(messageInput.getText().length());
        showStatus(
                "Message received from another app. Review it, then tap Analyze message.",
                TEXT_MUTED, false);
    }

    private void clearMessage() {
        generation++;
        messageInput.setText("");
        resultContainer.removeAllViews();
        statusView.setVisibility(View.GONE);
        messageInput.requestFocus();
    }

    private void invalidateResult() {
        generation++;
        resultContainer.removeAllViews();
        statusView.setVisibility(View.GONE);
    }

    private void analyse() {
        final String text = messageInput.getText().toString().trim();
        final String backendUrl = backendInput.getText().toString().trim();
        if (text.isEmpty()) {
            showStatus("Enter a message to analyse.", ERROR, true);
            return;
        }

        final int requestGeneration = ++generation;
        resultContainer.removeAllViews();
        showStatus("Analysing on the configured backend…", TEXT_MUTED, true);
        analyseButton.setEnabled(false);

        executor.execute(() -> {
            Map<String, Object> response = null;
            String failure = null;
            try {
                response = backendClient.analyze(backendUrl, text);
            } catch (BackendClient.ApiException exc) {
                failure = exc.getMessage();
            } catch (RuntimeException exc) {
                failure = "The analysis could not be completed. Check the backend URL.";
            }

            final Map<String, Object> finalResponse = response;
            final String finalFailure = failure;
            runOnUiThread(() -> {
                analyseButton.setEnabled(true);
                // Discard any response that belongs to an older message or URL.
                if (requestGeneration != generation) {
                    return;
                }
                if (!text.equals(messageInput.getText().toString().trim())) {
                    return;
                }
                if (!backendUrl.equals(backendInput.getText().toString().trim())) {
                    return;
                }
                if (finalResponse == null) {
                    showStatus(finalFailure == null ? "Analysis failed." : finalFailure, ERROR, true);
                    return;
                }
                statusView.setVisibility(View.GONE);
                renderResponse(finalResponse);
            });
        });
    }

    private void renderResponse(Map<String, Object> body) {
        resultContainer.removeAllViews();
        String status = Json.string(body, "status", "");
        String script = Json.string(body, "script", "unknown");
        List<Object> signals = Json.list(body, "signals");
        Map<String, Object> guidance = Json.object(body, "guidance");
        List<Object> categories = Json.list(guidance, "categories");

        if ("scored".equals(status)) {
            Map<String, Object> model = Json.object(body, "model");
            boolean flagged = Json.bool(model, "flagged", false);
            String label = Json.string(model, "label", "ham");
            double gaugeScore = Json.number(model, "gauge_score", 0.0);
            double gaugeThreshold = Json.number(model, "gauge_threshold", 0.0);
            double rawScore = Json.number(model, "raw_score", 0.0);
            double rawThreshold = Json.number(model, "threshold", 0.0);

            addCard(
                    "spam".equals(label) ? "Likely spam" : "No spam pattern detected",
                    "Model flag: " + (flagged ? "FLAGGED" : "not flagged"),
                    flagged ? ERROR : SUCCESS);

            addSection("Model signal");
            addBody(String.format(Locale.US,
                    "%.1f / 10 (raw model output %.2f) against a decision threshold of "
                            + "%.1f / 10 (raw %.2f). This is an uncalibrated display rescaling, "
                            + "not a probability that the message is a scam.",
                    gaugeScore, rawScore, gaugeThreshold, rawThreshold));

            if (Json.bool(body, "non_english_warning", false)) {
                addNote("This text looks like it may not be English. The model was trained on "
                        + "English SMS only, so treat this prediction as unreliable.", WARNING);
            }
            if (Json.bool(body, "insufficient_vocabulary", false)) {
                addNote("The model recognised none of this message's words. This result is "
                        + "very weak evidence and should not be relied on.", WARNING);
            }

            addSection("Why the model decided this");
            addBody("These terms moved the model's score most. They explain the model, "
                    + "not the sender's intent.");
            addContributions("Words pushing towards spam", Json.list(model, "top_positive"));
            addContributions("Words pushing towards ham", Json.list(model, "top_negative"));
        } else {
            addCard("Not scored", "Script routing: " + script, WARNING);
            addBody(Json.string(body, "reason", "This message was not scored."));
        }

        addSection("Rule-based warning indicators");
        if (signals.isEmpty()) {
            addBody("No common scam pattern was detected by the fixed rules. This does not "
                    + "mean the message is safe.");
        } else {
            for (Object item : signals) {
                if (item instanceof Map) {
                    @SuppressWarnings("unchecked")
                    Map<String, Object> signal = (Map<String, Object>) item;
                    addBullet(Json.string(signal, "label", "Pattern"),
                            Json.string(signal, "detail", ""));
                }
            }
        }

        addSection("Safety recommendations");
        if (categories.isEmpty()) {
            String neutral = Json.string(guidance, "neutral_advice", "");
            addBody(neutral.isEmpty()
                    ? "Never share an OTP, PIN, CVV or password. Verify links independently."
                    : neutral);
        } else {
            for (Object item : categories) {
                if (!(item instanceof Map)) {
                    continue;
                }
                @SuppressWarnings("unchecked")
                Map<String, Object> category = (Map<String, Object>) item;
                addSubheading(Json.string(category, "title", "Awareness topic"));
                addBody(Json.string(category, "summary", ""));
                addBulletList("Warning signs", Json.list(category, "warning_signs"));
                addBulletList("What to do", Json.list(category, "prevention"));
            }
        }

        addSection("Important limits");
        addBulletList(null, Json.list(body, "limitations"));
        String disclaimer = Json.string(body, "disclaimer", "");
        if (!disclaimer.isEmpty()) {
            addNote(disclaimer, TEXT_MUTED);
        }
        String privacy = Json.string(body, "privacy", "");
        if (!privacy.isEmpty()) {
            addNote(privacy, TEXT_MUTED);
        }
        addNote("This app never opens a link automatically and never reads your SMS inbox.", TEXT_MUTED);
    }

    private void addContributions(String title, List<Object> contributions) {
        addSubheading(title);
        if (contributions.isEmpty()) {
            addBody("No strong term was found.");
            return;
        }
        for (Object item : contributions) {
            if (item instanceof Map) {
                @SuppressWarnings("unchecked")
                Map<String, Object> contribution = (Map<String, Object>) item;
                String term = Json.string(contribution, "term", "");
                double weight = Json.number(contribution, "weight", 0.0);
                addBody(String.format(Locale.US, "• %s  (%+.2f)", term, weight));
            }
        }
    }

    private void addBulletList(String title, List<Object> values) {
        if (title != null) {
            addSubheading(title);
        }
        for (Object value : values) {
            if (value instanceof String) {
                addBody("• " + value);
            }
        }
    }

    private void addBullet(String title, String detail) {
        addBody("• " + title + (detail.isEmpty() ? "" : "\n  " + detail));
    }

    private void addCard(String heading, String subheading, int accent) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(16), dp(14), dp(16), dp(14));
        card.setBackgroundColor(SURFACE);
        LinearLayout.LayoutParams params = matchWrap();
        params.setMargins(0, dp(8), 0, dp(10));
        card.setLayoutParams(params);

        TextView headingView = text(heading, 22, TEXT_PRIMARY, true);
        card.addView(headingView);
        TextView sub = text(subheading, 13, accent, true);
        sub.setPadding(0, dp(3), 0, 0);
        card.addView(sub);
        resultContainer.addView(card);
    }

    private void addSection(String heading) {
        TextView view = text(heading, 17, ACCENT, true);
        view.setPadding(0, dp(16), 0, dp(6));
        resultContainer.addView(view);
    }

    private void addSubheading(String heading) {
        TextView view = text(heading, 15, TEXT_PRIMARY, true);
        view.setPadding(0, dp(10), 0, dp(4));
        resultContainer.addView(view);
    }

    private void addBody(String body) {
        TextView view = text(body, 14, TEXT_PRIMARY, false);
        view.setPadding(0, dp(2), 0, dp(4));
        view.setTextIsSelectable(true);
        view.setAutoLinkMask(0);
        resultContainer.addView(view);
    }

    private void addNote(String note, int color) {
        TextView view = text(note, 12, color, false);
        view.setPadding(dp(10), dp(8), dp(10), dp(8));
        view.setBackgroundColor(SURFACE);
        LinearLayout.LayoutParams params = matchWrap();
        params.setMargins(0, dp(8), 0, 0);
        view.setLayoutParams(params);
        resultContainer.addView(view);
    }

    private void showStatus(String message, int color, boolean visible) {
        statusView.setText(message);
        statusView.setTextColor(color);
        statusView.setVisibility(visible ? View.VISIBLE : View.GONE);
    }

    private TextView text(String value, int sizeSp, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(sizeSp);
        view.setTextColor(color);
        if (bold) {
            view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        }
        return view;
    }

    private TextView label(String value) {
        TextView view = text(value, 13, ACCENT, true);
        view.setPadding(0, dp(4), 0, dp(4));
        return view;
    }

    private LinearLayout.LayoutParams matchWrap() {
        return new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
    }

    private LinearLayout.LayoutParams weighted() {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        params.setMargins(dp(3), 0, dp(3), 0);
        return params;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
