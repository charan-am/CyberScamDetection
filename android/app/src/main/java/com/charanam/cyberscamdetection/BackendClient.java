package com.charanam.cyberscamdetection;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URISyntaxException;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.Map;

/**
 * Minimal HTTPS client for the CyberScamDetection backend.
 *
 * <p>The class has no Android dependencies so the same code can be compiled and
 * run against a local backend on a desktop JVM. It never logs or persists the
 * submitted message, never opens a link and relies on the platform's normal TLS
 * certificate verification.</p>
 */
public final class BackendClient {

    public static final int DEFAULT_CONNECT_TIMEOUT_MS = 5_000;
    public static final int DEFAULT_READ_TIMEOUT_MS = 25_000;
    public static final int MAX_RESPONSE_BYTES = 1_048_576;
    public static final int MAX_IMAGE_BYTES = 5 * 1024 * 1024;

    private static final String[] KNOWN_ENDPOINTS = {
        "/v1/analyze", "/v3/scan", "/v3/url", "/v3/ocr", "/v3/qr"
    };

    private static final int MAX_ATTEMPTS = 2;
    private static final int RETRY_DELAY_MS = 600;

    private final int connectTimeoutMs;
    private final int readTimeoutMs;
    private final int retryDelayMs;

    public BackendClient() {
        this(DEFAULT_CONNECT_TIMEOUT_MS, DEFAULT_READ_TIMEOUT_MS, RETRY_DELAY_MS);
    }

    public BackendClient(int connectTimeoutMs, int readTimeoutMs, int retryDelayMs) {
        if (connectTimeoutMs <= 0 || readTimeoutMs <= 0) {
            throw new IllegalArgumentException("Timeouts must be positive");
        }
        this.connectTimeoutMs = connectTimeoutMs;
        this.readTimeoutMs = readTimeoutMs;
        this.retryDelayMs = Math.max(0, retryDelayMs);
    }

    /**
     * Analyse one SMS with the validated English model (v1 endpoint).
     *
     * @return the parsed JSON response object
     * @throws ApiException for URL, network, HTTP and response-shape failures
     */
    public Map<String, Object> analyze(String baseUrl, String message) throws ApiException {
        if (message == null || message.trim().isEmpty()) {
            throw new ApiException(0, "Enter a message to analyse.", false);
        }
        if (message.length() > 5000) {
            throw new ApiException(0, "Message is longer than the 5,000 character limit.", false);
        }

        URL target = resolveTarget(baseUrl);
        byte[] body = ("{\"text\":" + quote(message) + "}")
                .getBytes(StandardCharsets.UTF_8);
        return sendWithRetry(target, body, "application/json; charset=utf-8");
    }

    /**
     * Analyse channel-aware text through {@code /v3/scan}.
     *
     * <p>{@code kind} must be one of {@code sms}, {@code whatsapp} or
     * {@code email}. Only SMS receives a model result; the other kinds are
     * explicitly marked as not validated by the backend.</p>
     */
    public Map<String, Object> scanText(String baseUrl, String kind, String text)
            throws ApiException {
        if (text == null || text.trim().isEmpty()) {
            throw new ApiException(0, "Enter a message to check.", false);
        }
        if (text.length() > 5000) {
            throw new ApiException(0, "Message is longer than the 5,000 character limit.", false);
        }
        if (!"sms".equals(kind) && !"whatsapp".equals(kind) && !"email".equals(kind)) {
            throw new ApiException(0, "Choose a supported message channel.", false);
        }
        String body = "{\"kind\":"
                + quote(kind)
                + ",\"text\":"
                + quote(text)
                + ",\"consent_reputation\":false}";
        return sendWithRetry(
                resolveEndpoint(baseUrl, "/v3/scan"),
                body.getBytes(StandardCharsets.UTF_8),
                "application/json; charset=utf-8");
    }

    /** Structural URL analysis only. The submitted URL is never fetched. */
    public Map<String, Object> analyzeUrl(String baseUrl, String url) throws ApiException {
        if (url == null || url.trim().isEmpty()) {
            throw new ApiException(0, "Paste a web address to check.", false);
        }
        if (url.length() > 4096) {
            throw new ApiException(0, "The address is longer than the 4,096 character limit.", false);
        }
        String body = "{\"url\":" + quote(url.trim()) + ",\"consent_reputation\":false}";
        return sendWithRetry(
                resolveEndpoint(baseUrl, "/v3/url"),
                body.getBytes(StandardCharsets.UTF_8),
                "application/json; charset=utf-8");
    }

    /**
     * Upload a shared image to {@code /v3/ocr} or {@code /v3/qr}.
     *
     * <p>The bytes are held in memory, sent once to the configured backend and
     * never written to disk or logged. The endpoint is limited to the two
     * documented upload paths.</p>
     */
    public Map<String, Object> analyzeImage(
            String baseUrl, String endpoint, byte[] image, String mimeType, boolean assumeSms)
            throws ApiException {
        if (image == null || image.length == 0) {
            throw new ApiException(0, "No image was received.", false);
        }
        if (image.length > MAX_IMAGE_BYTES) {
            throw new ApiException(0, "The image is larger than the 5 MB limit.", false);
        }
        if (!"/v3/ocr".equals(endpoint) && !"/v3/qr".equals(endpoint)) {
            throw new ApiException(0, "Unsupported image endpoint.", false);
        }

        String boundary = "----CyberGuardian" + Long.toHexString(System.nanoTime());
        byte[] body = buildMultipart(boundary, endpoint, image, mimeType, assumeSms);
        return sendWithRetry(
                resolveEndpoint(baseUrl, endpoint),
                body,
                "multipart/form-data; boundary=" + boundary);
    }

    private Map<String, Object> sendWithRetry(URL target, byte[] body, String contentType)
            throws ApiException {
        ApiException lastFailure = null;
        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
            try {
                return post(target, body, contentType);
            } catch (ApiException exc) {
                lastFailure = exc;
                if (!exc.isRetryable() || attempt == MAX_ATTEMPTS) {
                    throw exc;
                }
                sleepBeforeRetry(exc.getRetryAfterMillis());
            } catch (IOException exc) {
                lastFailure = new ApiException(
                        0,
                        "Could not reach the analysis service. Check the backend URL and your connection.",
                        true);
                if (attempt == MAX_ATTEMPTS) {
                    throw lastFailure;
                }
                sleepBeforeRetry(retryDelayMs);
            }
        }
        throw lastFailure == null
                ? new ApiException(0, "Analysis failed.", false)
                : lastFailure;
    }

    private static byte[] buildMultipart(
            String boundary, String endpoint, byte[] image, String mimeType, boolean assumeSms) {
        String safeMime = mimeType == null ? "" : mimeType.toLowerCase();
        if (!safeMime.matches("image/(png|jpeg|jpg|webp|gif)")) {
            safeMime = "application/octet-stream";
        }
        String extension;
        if (safeMime.contains("png")) {
            extension = "png";
        } else if (safeMime.contains("webp")) {
            extension = "webp";
        } else if (safeMime.contains("gif")) {
            extension = "gif";
        } else {
            extension = "jpg";
        }

        java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream(
                image.length + 1024);
        try {
            if ("/v3/ocr".equals(endpoint)) {
                writeAscii(output, "--" + boundary + "\r\n");
                writeAscii(output, "Content-Disposition: form-data; name=\"assume_sms\"\r\n\r\n");
                writeAscii(output, assumeSms ? "true" : "false");
                writeAscii(output, "\r\n");
            }
            writeAscii(output, "--" + boundary + "\r\n");
            writeAscii(output, "Content-Disposition: form-data; name=\"file\"; filename=\"shared-image."
                    + extension + "\"\r\n");
            writeAscii(output, "Content-Type: " + safeMime + "\r\n\r\n");
            output.write(image);
            writeAscii(output, "\r\n--" + boundary + "--\r\n");
        } catch (IOException impossible) {
            throw new IllegalStateException("In-memory multipart write failed", impossible);
        }
        return output.toByteArray();
    }

    private static void writeAscii(java.io.ByteArrayOutputStream output, String value)
            throws IOException {
        output.write(value.getBytes(StandardCharsets.US_ASCII));
    }

    /** Validate and normalise the configured backend URL for v1 analysis. */
    public static URL resolveTarget(String baseUrl) throws ApiException {
        return resolveEndpoint(baseUrl, "/v1/analyze");
    }

    /** Validate the base URL and append one documented endpoint. */
    public static URL resolveEndpoint(String baseUrl, String endpoint) throws ApiException {
        if (baseUrl == null || baseUrl.trim().isEmpty()) {
            throw new ApiException(0, "Enter the backend URL.", false);
        }
        if (endpoint == null || endpoint.isEmpty() || endpoint.contains("..")) {
            throw new ApiException(0, "The analysis endpoint is not valid.", false);
        }
        String value = baseUrl.trim();
        while (value.endsWith("/")) {
            value = value.substring(0, value.length() - 1);
        }
        for (String known : KNOWN_ENDPOINTS) {
            if (value.endsWith(known)) {
                value = value.substring(0, value.length() - known.length());
                break;
            }
        }
        if (!value.endsWith(endpoint)) {
            value = value + endpoint;
        }

        final URI uri;
        try {
            uri = new URI(value);
        } catch (URISyntaxException exc) {
            throw new ApiException(0, "The backend URL is not valid.", false);
        }

        String scheme = uri.getScheme();
        String host = uri.getHost();
        if (scheme == null || host == null) {
            throw new ApiException(0, "The backend URL must include a scheme and host.", false);
        }
        scheme = scheme.toLowerCase();
        if (!scheme.equals("https") && !scheme.equals("http")) {
            throw new ApiException(0, "Only http:// and https:// backend URLs are supported.", false);
        }
        if (uri.getUserInfo() != null) {
            throw new ApiException(0, "Credentials must not be embedded in the backend URL.", false);
        }
        if (uri.getQuery() != null || uri.getFragment() != null) {
            throw new ApiException(0, "The backend URL must not contain a query or fragment.", false);
        }
        if (uri.getPath() != null && uri.getPath().contains("..")) {
            throw new ApiException(0, "The backend URL path is not valid.", false);
        }
        if (scheme.equals("http") && !isLocalDevelopmentHost(host)) {
            throw new ApiException(
                    0,
                    "Plain HTTP is only allowed for a local emulator or adb-reversed backend. "
                            + "Use https:// for a deployed backend.",
                    false);
        }

        try {
            return uri.toURL();
        } catch (IOException exc) {
            throw new ApiException(0, "The backend URL is not valid.", false);
        }
    }

    private static boolean isLocalDevelopmentHost(String host) {
        String normalised = host.toLowerCase();
        return normalised.equals("10.0.2.2")
                || normalised.equals("127.0.0.1")
                || normalised.equals("localhost")
                || normalised.equals("::1")
                || normalised.equals("[::1]");
    }

    private Map<String, Object> post(URL target, byte[] body, String contentType)
            throws IOException, ApiException {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) target.openConnection();
            connection.setRequestMethod("POST");
            connection.setConnectTimeout(connectTimeoutMs);
            connection.setReadTimeout(readTimeoutMs);
            connection.setInstanceFollowRedirects(false);
            connection.setUseCaches(false);
            connection.setDoOutput(true);
            connection.setFixedLengthStreamingMode(body.length);
            connection.setRequestProperty("Content-Type", contentType);
            connection.setRequestProperty("Accept", "application/json");
            connection.setRequestProperty("User-Agent", "CyberScamDetection-Android/3.0");

            try (OutputStream output = connection.getOutputStream()) {
                output.write(body);
            }

            int status = connection.getResponseCode();
            InputStream stream = status >= 200 && status < 300
                    ? connection.getInputStream()
                    : connection.getErrorStream();
            String text = readLimited(stream);

            if (status < 200 || status >= 300) {
                String detail = extractDetail(text);
                if (detail == null) {
                    if (status == 413) {
                        detail = "The message is too large for the service.";
                    } else if (status == 429) {
                        detail = "Too many requests. Wait a moment and try again.";
                    } else if (status >= 500) {
                        detail = "The analysis service is temporarily unavailable.";
                    } else {
                        detail = "The analysis request was rejected.";
                    }
                }
                throw new ApiException(status, detail, status == 408 || status == 429 || status >= 500, retryAfter(connection));
            }

            Object parsed;
            try {
                parsed = Json.parse(text);
            } catch (RuntimeException exc) {
                throw new ApiException(0, "The backend returned an unexpected response.", false);
            }
            if (!(parsed instanceof Map)) {
                throw new ApiException(0, "The backend returned an unexpected response.", false);
            }
            @SuppressWarnings("unchecked")
            Map<String, Object> object = (Map<String, Object>) parsed;
            if (!(object.get("status") instanceof String)) {
                throw new ApiException(0, "The backend response did not contain a status.", false);
            }
            return object;
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    private static int retryAfter(HttpURLConnection connection) {
        String header = connection.getHeaderField("Retry-After");
        if (header == null) {
            return 0;
        }
        try {
            return Math.min(2000, Math.max(0, Integer.parseInt(header.trim()) * 1000));
        } catch (NumberFormatException exc) {
            return 0;
        }
    }

    private void sleepBeforeRetry(int requestedMillis) throws ApiException {
        long delay = requestedMillis > 0 ? requestedMillis : retryDelayMs;
        if (delay <= 0) {
            return;
        }
        try {
            Thread.sleep(Math.min(delay, 2500L));
        } catch (InterruptedException exc) {
            Thread.currentThread().interrupt();
            throw new ApiException(0, "The analysis was interrupted.", false);
        }
    }

    private static String extractDetail(String body) {
        if (body == null || body.isEmpty() || body.length() > 4096) {
            return null;
        }
        try {
            Object parsed = Json.parse(body);
            if (parsed instanceof Map) {
                Object detail = ((Map<?, ?>) parsed).get("detail");
                if (detail instanceof String) {
                    String text = ((String) detail).trim();
                    if (!text.isEmpty() && text.length() <= 300) {
                        return text;
                    }
                }
            }
        } catch (RuntimeException ignored) {
            // Not our JSON error shape; use the generic status message.
        }
        return null;
    }

    private static String readLimited(InputStream stream) throws IOException {
        if (stream == null) {
            return "";
        }
        try (InputStream input = stream) {
            ByteArrayOutputStream output = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int total = 0;
            int read;
            while ((read = input.read(buffer)) != -1) {
                total += read;
                if (total > MAX_RESPONSE_BYTES) {
                    throw new IOException("Response is too large");
                }
                output.write(buffer, 0, read);
            }
            return output.toString(StandardCharsets.UTF_8.name());
        }
    }

    static String quote(String value) {
        StringBuilder builder = new StringBuilder(value.length() + 16);
        builder.append('"');
        for (int i = 0; i < value.length(); i++) {
            char c = value.charAt(i);
            switch (c) {
                case '"':
                    builder.append("\\\"");
                    break;
                case '\\':
                    builder.append("\\\\");
                    break;
                case '\b':
                    builder.append("\\b");
                    break;
                case '\f':
                    builder.append("\\f");
                    break;
                case '\n':
                    builder.append("\\n");
                    break;
                case '\r':
                    builder.append("\\r");
                    break;
                case '\t':
                    builder.append("\\t");
                    break;
                default:
                    if (c < 0x20) {
                        builder.append(String.format("\\u%04x", (int) c));
                    } else {
                        builder.append(c);
                    }
            }
        }
        builder.append('"');
        return builder.toString();
    }

    /** A failure that is safe to show to the user. It never contains message text. */
    public static final class ApiException extends Exception {
        private final int statusCode;
        private final boolean retryable;
        private final int retryAfterMillis;

        public ApiException(int statusCode, String message, boolean retryable) {
            this(statusCode, message, retryable, 0);
        }

        public ApiException(int statusCode, String message, boolean retryable, int retryAfterMillis) {
            super(message);
            this.statusCode = statusCode;
            this.retryable = retryable;
            this.retryAfterMillis = retryAfterMillis;
        }

        public int getStatusCode() {
            return statusCode;
        }

        public boolean isRetryable() {
            return retryable;
        }

        public int getRetryAfterMillis() {
            return retryAfterMillis;
        }
    }
}
