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
     * Analyse one message.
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

        ApiException lastFailure = null;
        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
            try {
                return post(target, body);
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

    /** Validate and normalise the configured backend URL. */
    public static URL resolveTarget(String baseUrl) throws ApiException {
        if (baseUrl == null || baseUrl.trim().isEmpty()) {
            throw new ApiException(0, "Enter the backend URL.", false);
        }
        String value = baseUrl.trim();
        while (value.endsWith("/")) {
            value = value.substring(0, value.length() - 1);
        }
        if (!value.endsWith("/v1/analyze")) {
            value = value + "/v1/analyze";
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

    private Map<String, Object> post(URL target, byte[] body) throws IOException, ApiException {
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
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            connection.setRequestProperty("Accept", "application/json");
            connection.setRequestProperty("User-Agent", "CyberScamDetection-Android/1.0");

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
