package com.charanam.cyberscamdetection;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.ArrayAdapter;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.Spinner;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Single-screen Android client for the AI CyberGuardian backend.
 *
 * <p>Text shared from another app is shown for review and sent only after the
 * user taps a button. Images shared with the app are held in memory and uploaded
 * only when the user chooses OCR or QR. Nothing is read from the SMS inbox and
 * nothing is persisted by this app. "Offline rules only" runs deterministic
 * checks on-device and clearly states that the model was not run.</p>
 */
public final class MainActivity extends Activity {

    private static final int BACKGROUND = Color.rgb(7, 20, 38);
    private static final int SURFACE = Color.rgb(14, 33, 56);
    private static final int TEXT_PRIMARY = Color.rgb(234, 246, 255);
    private static final int TEXT_MUTED = Color.rgb(159, 180, 204);
    private static final int ACCENT = Color.rgb(34, 211, 238);
    private static final int WARNING = Color.rgb(251, 191, 36);
    private static final int ERROR = Color.rgb(248, 113, 113);
    private static final int SUCCESS = Color.rgb(52, 211, 153);

    private static final String PREFS = "cyberguardian_settings";
    private static final String PREF_SENIOR = "senior_mode";
    private static final int MAX_IMAGE_BYTES = BackendClient.MAX_IMAGE_BYTES;

    private static final String[] CHANNELS = {"SMS", "WhatsApp", "E-mail", "URL"};
    private static final String[] CHANNEL_KINDS = {"sms", "whatsapp", "email", "url"};

    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final BackendClient backendClient = new BackendClient();

    private EditText backendInput;
    private EditText messageInput;
    private Spinner channelSpinner;
    private CheckBox seniorToggle;
    private CheckBox offlineToggle;
    private Button analyseButton;
    private TextView statusView;
    private LinearLayout resultContainer;
    private LinearLayout imagePanel;
    private TextView imageSummary;
    private Button ocrButton;
    private Button qrButton;

    private byte[] sharedImage;
    private String sharedImageMime = "image/png";
    private boolean seniorMode;
    private int generation;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        seniorMode = getSharedPreferences(PREFS, MODE_PRIVATE).getBoolean(PREF_SENIOR, false);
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

        root.addView(text("AI CyberGuardian", 26, TEXT_PRIMARY, true));

        TextView subtitle = text(
                "Review a message, link or image before you act. The app never opens a link "
                        + "and never reads your SMS inbox.",
                14, TEXT_MUTED, false);
        subtitle.setPadding(0, dp(6), 0, dp(16));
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
                "HTTPS is required for a deployed backend. Plain HTTP is accepted only for "
                        + "10.0.2.2 (emulator) or 127.0.0.1 with adb reverse.",
                12, TEXT_MUTED, false);
        backendHelp.setPadding(0, dp(2), 0, dp(10));
        root.addView(backendHelp);

        LinearLayout options = new LinearLayout(this);
        options.setOrientation(LinearLayout.HORIZONTAL);
        seniorToggle = new CheckBox(this);
        seniorToggle.setText("Senior-friendly text");
        seniorToggle.setTextColor(TEXT_PRIMARY);
        seniorToggle.setTextSize(seniorMode ? 15 : 13);
        seniorToggle.setChecked(seniorMode);
        seniorToggle.setOnCheckedChangeListener((button, checked) -> {
            SharedPreferences prefs = getSharedPreferences(PREFS, MODE_PRIVATE);
            prefs.edit().putBoolean(PREF_SENIOR, checked).apply();
            recreate();
        });
        options.addView(seniorToggle, weighted());

        offlineToggle = new CheckBox(this);
        offlineToggle.setText("Offline rules only");
        offlineToggle.setTextColor(TEXT_PRIMARY);
        offlineToggle.setTextSize(scaled(13));
        offlineToggle.setChecked(false);
        offlineToggle.setOnCheckedChangeListener((button, checked) -> {
            analyseButton.setText(checked ? "Run offline check" : "Check with backend");
            invalidateResult();
        });
        options.addView(offlineToggle, weighted());
        root.addView(options, matchWrap());

        root.addView(label("Where did this text come from?"));
        channelSpinner = new Spinner(this);
        ArrayAdapter<String> adapter = new ArrayAdapter<>(
                this, android.R.layout.simple_spinner_item, CHANNELS);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        channelSpinner.setAdapter(adapter);
        channelSpinner.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(
                    android.widget.AdapterView<?> parent, View view, int position, long id) {
                if (position >= 0 && position < CHANNELS.length) {
                    updateChannelHint(position);
                }
                invalidateResult();
            }

            @Override
            public void onNothingSelected(android.widget.AdapterView<?> parent) {
            }
        });
        root.addView(channelSpinner, matchWrap());

        TextView channelHelp = text(
                "The English model is validated on SMS only. WhatsApp and e-mail use rules only, "
                        + "and URLs are parsed structurally, never opened.",
                12, TEXT_MUTED, false);
        channelHelp.setPadding(0, dp(4), 0, dp(10));
        root.addView(channelHelp);

        imagePanel = new LinearLayout(this);
        imagePanel.setOrientation(LinearLayout.VERTICAL);
        imagePanel.setPadding(dp(12), dp(10), dp(12), dp(10));
        imagePanel.setBackgroundColor(SURFACE);
        imagePanel.setVisibility(View.GONE);
        imageSummary = text("", 13, TEXT_PRIMARY, false);
        imagePanel.addView(imageSummary);
        LinearLayout imageButtons = new LinearLayout(this);
        imageButtons.setOrientation(LinearLayout.HORIZONTAL);
        ocrButton = new Button(this);
        ocrButton.setText("Extract text (OCR)");
        ocrButton.setOnClickListener(v -> runImage("/v3/ocr"));
        imageButtons.addView(ocrButton, weighted());
        qrButton = new Button(this);
        qrButton.setText("Decode QR");
        qrButton.setOnClickListener(v -> runImage("/v3/qr"));
        imageButtons.addView(qrButton, weighted());
        imagePanel.addView(imageButtons, matchWrap());
        TextView imageNote = text(
                "The image stays in memory. No camera or storage permission is used. "
                        + "OCR and QR require the backend; the service reports honestly when a "
                        + "local decoder is unavailable.",
                11, TEXT_MUTED, false);
        imageNote.setPadding(0, dp(4), 0, 0);
        imagePanel.addView(imageNote);
        root.addView(imagePanel, matchWrap());

        root.addView(label("Message or link to review"));
        messageInput = new EditText(this);
        messageInput.setGravity(Gravity.TOP | Gravity.START);
        messageInput.setMinLines(5);
        messageInput.setMaxLines(10);
        messageInput.setInputType(InputType.TYPE_CLASS_TEXT
                | InputType.TYPE_TEXT_FLAG_MULTI_LINE
                | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        messageInput.setTextColor(TEXT_PRIMARY);
        messageInput.setHintTextColor(TEXT_MUTED);
        messageInput.setHint("Paste or share the message here. Never paste a real OTP, PIN or card number.");
        root.addView(messageInput, matchWrap());

        TextView privacy = text(
                "Privacy: the app does not read your SMS inbox, does not save the message or image, "
                        + "and does not open links. It sends only what you approve to the configured "
                        + "backend. Do not submit real OTPs, PINs, CVVs or account numbers.",
                12, TEXT_MUTED, false);
        privacy.setPadding(0, dp(8), 0, dp(12));
        root.addView(privacy);

        LinearLayout buttons = new LinearLayout(this);
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        analyseButton = new Button(this);
        analyseButton.setText("Check with backend");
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

    private void updateChannelHint(int position) {
        if (messageInput == null) {
            return;
        }
        if (position == 3) {
            messageInput.setHint("Paste a web address. It is parsed on the server and never opened.");
        } else {
            messageInput.setHint("Paste or share the message here. Never paste a real OTP, PIN or card number.");
        }
    }

    private void applyShareIntent(Intent intent) {
        if (intent == null || !Intent.ACTION_SEND.equals(intent.getAction())) {
            return;
        }
        String type = intent.getType();

        if (type != null && type.startsWith("image/")) {
            loadSharedImage(intent, type);
            return;
        }
        if (type != null && !"text/plain".equals(type)) {
            return;
        }
        CharSequence shared = intent.getCharSequenceExtra(Intent.EXTRA_TEXT);
        if (shared == null || shared.toString().trim().isEmpty()) {
            return;
        }
        String value = shared.toString().trim();
        generation++;
        resultContainer.removeAllViews();
        messageInput.setText(value);
        messageInput.setSelection(messageInput.getText().length());
        if (isProbablyUrl(value)) {
            channelSpinner.setSelection(3);
        }
        showStatus(
                "Text received from another app. Review it, choose the channel, then tap the check button.",
                TEXT_MUTED, true);
    }

    private void loadSharedImage(Intent intent, String type) {
        Uri uri = intent.getParcelableExtra(Intent.EXTRA_STREAM);
        if (uri == null) {
            showStatus("The shared image could not be read.", ERROR, true);
            return;
        }
        byte[] data = null;
        try (InputStream input = getContentResolver().openInputStream(uri)) {
            if (input == null) {
                showStatus("The shared image could not be opened.", ERROR, true);
                return;
            }
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int total = 0;
            int read;
            while ((read = input.read(buffer)) != -1) {
                total += read;
                if (total > MAX_IMAGE_BYTES) {
                    showStatus("The image is larger than the 5 MB limit.", ERROR, true);
                    return;
                }
                output.write(buffer, 0, read);
            }
            data = output.toByteArray();
        } catch (IOException | SecurityException exc) {
            showStatus("The shared image could not be read.", ERROR, true);
            return;
        }
        if (data == null || data.length == 0) {
            showStatus("The shared image was empty.", ERROR, true);
            return;
        }
        String resolved = getContentResolver().getType(uri);
        sharedImage = data;
        sharedImageMime = resolved != null && resolved.startsWith("image/") ? resolved : type;
        generation++;
        resultContainer.removeAllViews();
        imagePanel.setVisibility(View.VISIBLE);
        imageSummary.setText(String.format(Locale.US,
                "Image received: %.1f KB. It is held in memory only. Choose OCR or QR.",
                sharedImage.length / 1024.0));
        showStatus("Image received. Nothing has been uploaded yet.", TEXT_MUTED, true);
    }

    private void runImage(String endpoint) {
        if (sharedImage == null) {
            showStatus("Share an image first.", WARNING, true);
            return;
        }
        if (offlineToggle.isChecked()) {
            showStatus(
                    "OCR and QR need the backend. Turn off \"Offline rules only\" to try them.",
                    WARNING, true);
            return;
        }
        final String backendUrl = backendInput.getText().toString().trim();
        final byte[] image = sharedImage;
        final String mime = sharedImageMime;
        final int requestGeneration = ++generation;
        resultContainer.removeAllViews();
        showStatus(
                "/v3/ocr".equals(endpoint)
                        ? "Extracting text on the configured backend…"
                        : "Decoding the QR image on the configured backend…",
                TEXT_MUTED, true);
        setBusy(true);

        executor.execute(() -> {
            Map<String, Object> response = null;
            String failure = null;
            try {
                response = backendClient.analyzeImage(backendUrl, endpoint, image, mime, false);
            } catch (BackendClient.ApiException exc) {
                failure = exc.getMessage();
            } catch (RuntimeException exc) {
                failure = "The image request could not be completed. Check the backend URL.";
            }

            final Map<String, Object> finalResponse = response;
            final String finalFailure = failure;
            runOnUiThread(() -> {
                setBusy(false);
                if (requestGeneration != generation) {
                    return;
                }
                if (finalResponse == null) {
                    showStatus(finalFailure == null ? "Image analysis failed." : finalFailure, ERROR, true);
                    return;
                }
                statusView.setVisibility(View.GONE);
                renderV3(finalResponse);
            });
        });
    }

    private void clearMessage() {
        generation++;
        messageInput.setText("");
        sharedImage = null;
        imagePanel.setVisibility(View.GONE);
        imageSummary.setText("");
        resultContainer.removeAllViews();
        statusView.setVisibility(View.GONE);
        messageInput.requestFocus();
    }

    private void invalidateResult() {
        generation++;
        if (resultContainer == null || statusView == null) {
            return;
        }
        resultContainer.removeAllViews();
        statusView.setVisibility(View.GONE);
    }

    private void analyse() {
        final String text = messageInput.getText().toString().trim();
        final String backendUrl = backendInput.getText().toString().trim();
        final int channel = Math.max(0, channelSpinner.getSelectedItemPosition());
        if (text.isEmpty()) {
            showStatus("Enter a message or link to check.", ERROR, true);
            return;
        }

        final int requestGeneration = ++generation;
        resultContainer.removeAllViews();
        setBusy(true);

        if (offlineToggle.isChecked()) {
            showStatus("Running on-device rules. The SMS model is not used…", TEXT_MUTED, true);
            executor.execute(() -> {
                LocalRules.Result result = channel == 3
                        ? LocalRules.checkUrl(text)
                        : LocalRules.checkText(text);
                runOnUiThread(() -> {
                    setBusy(false);
                    if (requestGeneration != generation) {
                        return;
                    }
                    if (!text.equals(messageInput.getText().toString().trim())) {
                        return;
                    }
                    statusView.setVisibility(View.GONE);
                    renderOffline(result);
                });
            });
            return;
        }

        showStatus("Checking on the configured backend…", TEXT_MUTED, true);
        executor.execute(() -> {
            Map<String, Object> response = null;
            String failure = null;
            try {
                if (channel == 3) {
                    response = backendClient.analyzeUrl(backendUrl, text);
                } else {
                    response = backendClient.scanText(backendUrl, CHANNEL_KINDS[channel], text);
                }
            } catch (BackendClient.ApiException exc) {
                failure = exc.getMessage();
            } catch (RuntimeException exc) {
                failure = "The check could not be completed. Check the backend URL.";
            }

            final Map<String, Object> finalResponse = response;
            final String finalFailure = failure;
            runOnUiThread(() -> {
                setBusy(false);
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
                    showStatus(finalFailure == null ? "Check failed." : finalFailure, ERROR, true);
                    addNote("The backend could not be reached. You can turn on "
                            + "\"Offline rules only\" for a fixed-rule check without the model.",
                            WARNING);
                    return;
                }
                statusView.setVisibility(View.GONE);
                renderV3(finalResponse);
            });
        });
    }

    private void setBusy(boolean busy) {
        analyseButton.setEnabled(!busy);
        ocrButton.setEnabled(!busy);
        qrButton.setEnabled(!busy);
    }

    private void renderV3(Map<String, Object> body) {
        resultContainer.removeAllViews();
        Map<String, Object> model = Json.object(body, "model");
        String status = Json.string(body, "status", "unknown");
        String modelNote = Json.string(body, "model_note", "");
        String applicability = Json.string(body, "model_applicability", "");

        if (!model.isEmpty()) {
            boolean flagged = Json.bool(model, "flagged", false);
            double raw = Json.number(model, "raw_score", 0.0);
            double threshold = Json.number(model, "threshold", 0.0);
            addCard(
                    flagged ? "Model flagged" : "Model did not flag",
                    "English SMS model — separate layer",
                    flagged ? ERROR : SUCCESS);
            addBody(String.format(Locale.US,
                    "Raw model output %.2f against a decision threshold of %.2f. This is an "
                            + "uncalibrated score, not a probability that the message is a scam.",
                    raw, threshold));
        } else {
            addCard("Rules only", "No validated model for this channel", ACCENT);
            addBody(modelNote.isEmpty()
                    ? "Only fixed rules are shown. No model score is claimed."
                    : modelNote);
        }

        addSection("What was checked");
        addBody("Channel: " + Json.string(body, "source_label", "unknown")
                + "  ·  Status: " + status);
        if (!applicability.isEmpty()) {
            addBody("Model applicability: " + applicability.replace('_', ' '));
        }
        String note = Json.string(body, "note", "");
        if (!note.isEmpty()) {
            addBody(note);
        }

        renderUrls(body);
        renderIndicators(body);
        renderOcr(body);
        renderQr(body);
        renderReputation(body);

        Map<String, Object> uncertainty = Json.object(body, "uncertainty");
        if (!uncertainty.isEmpty()) {
            addSection("Uncertainty");
            addBody("Level: " + Json.string(uncertainty, "level", "unknown").replace('_', ' '));
            addBody(Json.string(uncertainty, "summary", ""));
            addBulletList(null, Json.list(uncertainty, "reasons"));
        }

        addSection("Safety actions");
        List<Object> actions = Json.list(body, "safety_actions");
        if (actions.isEmpty()) {
            addBody("Never share an OTP, PIN, CVV or password. Verify links independently.");
        } else {
            addBulletList(null, actions);
        }

        List<Object> limitations = Json.list(body, "limitations");
        if (!limitations.isEmpty()) {
            addSection("Important limits");
            addBulletList(null, limitations);
        }

        addSection("Official help");
        for (Object item : Json.list(body, "official_resources")) {
            if (!(item instanceof Map)) {
                continue;
            }
            @SuppressWarnings("unchecked")
            Map<String, Object> resource = (Map<String, Object>) item;
            String phone = Json.string(resource, "phone", "");
            addBody("• " + Json.string(resource, "name", "Official resource")
                    + (phone.isEmpty() ? "" : "  ·  " + phone)
                    + "\n  " + Json.string(resource, "url", ""));
        }
        addNote("Links are shown as text only. This app never opens them automatically. "
                + "If money has already moved, call 1930 or report at cybercrime.gov.in.",
                TEXT_MUTED);
        addNote("Nothing is saved by this app. OCR text, QR payloads and messages are held only "
                + "for the current screen and are never logged.", TEXT_MUTED);
    }

    private void renderUrls(Map<String, Object> body) {
        List<Object> urls = Json.list(body, "urls");
        if (urls.isEmpty()) {
            return;
        }
        addSection("URL structure");
        for (Object item : urls) {
            if (!(item instanceof Map)) {
                continue;
            }
            @SuppressWarnings("unchecked")
            Map<String, Object> report = (Map<String, Object>) item;
            addSubheading("Host: " + Json.string(report, "host", "unknown"));
            addBody("Registered domain: " + Json.string(report, "registered_domain", "unknown"));
            String urlNote = Json.string(report, "note", "");
            if (!urlNote.isEmpty()) {
                addBody(urlNote);
            }
            int findings = 0;
            for (Object findingItem : Json.list(report, "findings")) {
                if (findingItem instanceof Map) {
                    @SuppressWarnings("unchecked")
                    Map<String, Object> finding = (Map<String, Object>) findingItem;
                    addFinding(
                            Json.string(finding, "label", "Finding"),
                            Json.string(finding, "detail", ""),
                            Json.string(finding, "severity", "info"));
                    findings++;
                }
            }
            if (findings == 0) {
                addBody("No structural warning was found. This is not proof that the site is safe.");
            }
        }
        addNote("Structural analysis only — reputation not checked unless explicitly stated below.", ACCENT);
    }

    private void renderIndicators(Map<String, Object> body) {
        List<Object> indicators = Json.list(body, "indicators");
        if (indicators.isEmpty()) {
            return;
        }
        addSection("Independent rule indicators");
        for (Object item : indicators) {
            if (!(item instanceof Map)) {
                continue;
            }
            @SuppressWarnings("unchecked")
            Map<String, Object> indicator = (Map<String, Object>) item;
            StringBuilder text = new StringBuilder(Json.string(indicator, "label", "Pattern"));
            String detail = Json.string(indicator, "detail", "");
            if (!detail.isEmpty()) {
                text.append("\n  ").append(detail);
            }
            List<Object> evidence = Json.list(indicator, "evidence");
            if (!evidence.isEmpty()) {
                text.append("\n  Evidence: ");
                for (int i = 0; i < evidence.size(); i++) {
                    if (i > 0) {
                        text.append(", ");
                    }
                    text.append(String.valueOf(evidence.get(i)));
                }
            }
            addSeverityBody(text.toString(), Json.string(indicator, "severity", "info"));
        }
    }

    private void renderOcr(Map<String, Object> body) {
        Map<String, Object> ocr = Json.object(body, "ocr");
        if (ocr.isEmpty()) {
            return;
        }
        addSection("Local OCR");
        String status = Json.string(ocr, "status", "unknown");
        addBody("Status: " + status + "  ·  Engine: " + Json.string(ocr, "engine", "none")
                + "  ·  Languages: " + join(Json.list(ocr, "languages")));
        addBody(Json.string(ocr, "note", ""));
        String extracted = Json.string(ocr, "text", "");
        if (!extracted.isEmpty()) {
            addSubheading("Extracted text — correct it before use");
            addNote(extracted, TEXT_PRIMARY);
            Button use = new Button(this);
            use.setText("Use this text for a message check");
            use.setOnClickListener(v -> {
                messageInput.setText(extracted);
                messageInput.setSelection(messageInput.getText().length());
                channelSpinner.setSelection(0);
                invalidateResult();
                showStatus("Text copied into the message box. Review it, then check again.", TEXT_MUTED, true);
            });
            resultContainer.addView(use, matchWrap());
        } else {
            addBody("If OCR is unavailable, paste the visible text into the message box manually. "
                    + "Nothing was stored.");
        }
    }

    private void renderQr(Map<String, Object> body) {
        Map<String, Object> qr = Json.object(body, "qr");
        if (qr.isEmpty()) {
            return;
        }
        addSection("QR payload");
        addBody("Status: " + Json.string(qr, "status", "unknown")
                + "  ·  Kind: " + Json.string(qr, "payload_kind", "unknown")
                + "  ·  Decoder: " + Json.string(qr, "decoder", "none"));
        addBody(Json.string(qr, "note", ""));

        String payload = Json.string(qr, "payload", "");
        if (!payload.isEmpty()) {
            addSubheading("Decoded payload — shown as text, not a link");
            addNote(payload, TEXT_PRIMARY);
            addBody("This payload was not opened and no payment was started.");
        } else {
            addBody("No payload is shown. If decoding is unavailable, use a trusted scanner and "
                    + "never approve a collect request you did not create.");
        }

        Map<String, Object> upi = Json.object(qr, "upi");
        if (!upi.isEmpty()) {
            addSubheading("UPI fields (self-declared)");
            addField("Payee address", Json.string(upi, "payee_address", "not present"));
            addField("Payee name", Json.string(upi, "payee_name", "not present"));
            addField("Amount", Json.string(upi, "amount", "not specified"));
            addField("Currency", Json.string(upi, "currency", "not specified"));
            addField("Note", Json.string(upi, "transaction_note", "not present"));
            addField("Reference", Json.string(upi, "transaction_ref", "not present"));
            addField("Merchant code", Json.string(upi, "merchant_code", "not present"));
            addField("Mode", Json.string(upi, "mode", "not present"));
            addBulletList("Warnings", Json.list(upi, "warnings"));
            addNote("A payee name in a QR code is chosen by whoever made the code. It does not "
                    + "prove the recipient is genuine.", WARNING);
        }
    }

    private void renderReputation(Map<String, Object> body) {
        List<Object> reputation = Json.list(body, "reputation");
        if (reputation.isEmpty()) {
            return;
        }
        addSection("Reputation");
        for (Object item : reputation) {
            if (item instanceof Map) {
                @SuppressWarnings("unchecked")
                Map<String, Object> entry = (Map<String, Object>) item;
                addBody(Json.string(entry, "status", "not_checked").replace('_', ' ')
                        + " — " + Json.string(entry, "detail", "No reputation check was made."));
            }
        }
    }

    private void renderOffline(LocalRules.Result result) {
        resultContainer.removeAllViews();
        addCard("Offline rule check", "The SMS model was not run", ACCENT);
        if (result.host != null) {
            addBody("Host: " + result.host);
        }
        if (result.registeredDomain != null) {
            addBody("Registered domain: " + result.registeredDomain);
        }
        addBody(result.summary);
        if (result.findings.isEmpty()) {
            addBody("No known rule matched. This is not proof that the message or site is safe.");
        } else {
            addSection("Findings");
            for (LocalRules.Finding finding : result.findings) {
                StringBuilder text = new StringBuilder(finding.label);
                if (!finding.detail.isEmpty()) {
                    text.append("\n  ").append(finding.detail);
                }
                if (!finding.evidence.isEmpty()) {
                    text.append("\n  Evidence: ").append(finding.evidence);
                }
                addSeverityBody(text.toString(), finding.severity);
            }
        }
        addNote("Offline mode uses fixed patterns on this device. It cannot understand context, "
                + "cannot check reputation and does not use the English SMS model. "
                + "Never share an OTP, PIN or password.", WARNING);
    }

    private void addFinding(String label, String detail, String severity) {
        addSeverityBody(label + (detail.isEmpty() ? "" : "\n  " + detail), severity);
    }

    private void addSeverityBody(String value, String severity) {
        int color;
        if ("high".equals(severity)) {
            color = ERROR;
        } else if ("medium".equals(severity)) {
            color = WARNING;
        } else if ("low".equals(severity)) {
            color = ACCENT;
        } else {
            color = TEXT_PRIMARY;
        }
        TextView view = text(value, 14, color, false);
        view.setPadding(0, dp(3), 0, dp(5));
        view.setTextIsSelectable(true);
        view.setAutoLinkMask(0);
        resultContainer.addView(view);
    }

    private void addField(String label, String value) {
        addBody(label + ": " + value);
    }

    private String join(List<Object> values) {
        if (values.isEmpty()) {
            return "none";
        }
        StringBuilder builder = new StringBuilder();
        for (Object value : values) {
            if (builder.length() > 0) {
                builder.append(", ");
            }
            builder.append(String.valueOf(value));
        }
        return builder.toString();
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

    private void addCard(String heading, String subheading, int accent) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(16), dp(14), dp(16), dp(14));
        card.setBackgroundColor(SURFACE);
        LinearLayout.LayoutParams params = matchWrap();
        params.setMargins(0, dp(8), 0, dp(10));
        card.setLayoutParams(params);

        card.addView(text(heading, 22, TEXT_PRIMARY, true));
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
        if (body == null || body.isEmpty()) {
            return;
        }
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
        view.setTextSize(TypedValue.COMPLEX_UNIT_SP, scaled(sizeSp));
        view.setTextColor(color);
        if (bold) {
            view.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        }
        return view;
    }

    private float scaled(int sizeSp) {
        return seniorMode ? sizeSp * 1.18f : sizeSp;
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

    private static boolean isProbablyUrl(String value) {
        String trimmed = value.trim();
        if (!trimmed.matches("(?i)^(https?://|www\\.).*")) {
            return false;
        }
        return !trimmed.matches("(?s).*\\s.*");
    }
}
