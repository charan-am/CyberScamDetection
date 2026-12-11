package com.charanam.cyberscamdetection;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A tiny, dependency-free JSON reader for backend responses.
 *
 * <p>Android ships {@code org.json}, but keeping this parser in plain Java means
 * the backend client can also be compiled and exercised on a desktop JVM. It is
 * deliberately limited to the JSON subset produced by our own API.</p>
 */
final class Json {

    private static final int MAX_DEPTH = 32;

    private Json() {
    }

    static Object parse(String text) {
        if (text == null) {
            throw new IllegalArgumentException("JSON text is null");
        }
        Parser parser = new Parser(text);
        Object value = parser.readValue(0);
        parser.skipWhitespace();
        if (!parser.atEnd()) {
            throw new IllegalArgumentException("Unexpected trailing JSON data");
        }
        return value;
    }

    @SuppressWarnings("unchecked")
    static Map<String, Object> asObject(Object value) {
        if (value instanceof Map) {
            return (Map<String, Object>) value;
        }
        throw new IllegalArgumentException("Expected a JSON object");
    }

    @SuppressWarnings("unchecked")
    static List<Object> asList(Object value) {
        if (value instanceof List) {
            return (List<Object>) value;
        }
        throw new IllegalArgumentException("Expected a JSON array");
    }

    static Map<String, Object> object(Map<String, Object> parent, String key) {
        Object value = parent.get(key);
        return value instanceof Map ? asObject(value) : new LinkedHashMap<String, Object>();
    }

    static List<Object> list(Map<String, Object> parent, String key) {
        Object value = parent.get(key);
        return value instanceof List ? asList(value) : new ArrayList<Object>();
    }

    static String string(Map<String, Object> parent, String key, String fallback) {
        Object value = parent.get(key);
        return value instanceof String ? (String) value : fallback;
    }

    static boolean bool(Map<String, Object> parent, String key, boolean fallback) {
        Object value = parent.get(key);
        return value instanceof Boolean ? (Boolean) value : fallback;
    }

    static double number(Map<String, Object> parent, String key, double fallback) {
        Object value = parent.get(key);
        return value instanceof Number ? ((Number) value).doubleValue() : fallback;
    }

    private static final class Parser {
        private final String text;
        private int index;

        Parser(String text) {
            this.text = text;
        }

        boolean atEnd() {
            return index >= text.length();
        }

        void skipWhitespace() {
            while (index < text.length()) {
                char c = text.charAt(index);
                if (c == ' ' || c == '\n' || c == '\r' || c == '\t') {
                    index++;
                } else {
                    break;
                }
            }
        }

        Object readValue(int depth) {
            if (depth > MAX_DEPTH) {
                throw new IllegalArgumentException("JSON nesting is too deep");
            }
            skipWhitespace();
            if (atEnd()) {
                throw new IllegalArgumentException("Unexpected end of JSON");
            }
            char c = text.charAt(index);
            switch (c) {
                case '{':
                    return readObject(depth + 1);
                case '[':
                    return readArray(depth + 1);
                case '"':
                    return readString();
                case 't':
                    expect("true");
                    return Boolean.TRUE;
                case 'f':
                    expect("false");
                    return Boolean.FALSE;
                case 'n':
                    expect("null");
                    return null;
                default:
                    if (c == '-' || (c >= '0' && c <= '9')) {
                        return readNumber();
                    }
                    throw new IllegalArgumentException("Unexpected JSON character");
            }
        }

        private Map<String, Object> readObject(int depth) {
            Map<String, Object> result = new LinkedHashMap<String, Object>();
            index++; // {
            skipWhitespace();
            if (peek('}')) {
                index++;
                return result;
            }
            while (true) {
                skipWhitespace();
                if (!peek('"')) {
                    throw new IllegalArgumentException("Expected a JSON key");
                }
                String key = readString();
                skipWhitespace();
                expect(":");
                Object value = readValue(depth);
                result.put(key, value);
                skipWhitespace();
                if (peek('}')) {
                    index++;
                    return result;
                }
                expect(",");
            }
        }

        private List<Object> readArray(int depth) {
            List<Object> result = new ArrayList<Object>();
            index++; // [
            skipWhitespace();
            if (peek(']')) {
                index++;
                return result;
            }
            while (true) {
                result.add(readValue(depth));
                skipWhitespace();
                if (peek(']')) {
                    index++;
                    return result;
                }
                expect(",");
            }
        }

        private String readString() {
            expect("\"");
            StringBuilder builder = new StringBuilder();
            while (index < text.length()) {
                char c = text.charAt(index++);
                if (c == '"') {
                    return builder.toString();
                }
                if (c == '\\') {
                    if (index >= text.length()) {
                        throw new IllegalArgumentException("Unfinished JSON escape");
                    }
                    char escape = text.charAt(index++);
                    switch (escape) {
                        case '"':
                        case '\\':
                        case '/':
                            builder.append(escape);
                            break;
                        case 'b':
                            builder.append('\b');
                            break;
                        case 'f':
                            builder.append('\f');
                            break;
                        case 'n':
                            builder.append('\n');
                            break;
                        case 'r':
                            builder.append('\r');
                            break;
                        case 't':
                            builder.append('\t');
                            break;
                        case 'u':
                            if (index + 4 > text.length()) {
                                throw new IllegalArgumentException("Bad JSON unicode escape");
                            }
                            String hex = text.substring(index, index + 4);
                            index += 4;
                            builder.append((char) Integer.parseInt(hex, 16));
                            break;
                        default:
                            throw new IllegalArgumentException("Bad JSON escape");
                    }
                } else {
                    builder.append(c);
                }
            }
            throw new IllegalArgumentException("Unterminated JSON string");
        }

        private Number readNumber() {
            int start = index;
            if (peek('-')) {
                index++;
            }
            while (index < text.length()) {
                char c = text.charAt(index);
                if ((c >= '0' && c <= '9') || c == '.' || c == 'e' || c == 'E' || c == '+' || c == '-') {
                    index++;
                } else {
                    break;
                }
            }
            String value = text.substring(start, index);
            try {
                if (value.indexOf('.') < 0 && value.indexOf('e') < 0 && value.indexOf('E') < 0) {
                    return Long.parseLong(value);
                }
                return Double.parseDouble(value);
            } catch (NumberFormatException exc) {
                throw new IllegalArgumentException("Bad JSON number");
            }
        }

        private boolean peek(char expected) {
            return index < text.length() && text.charAt(index) == expected;
        }

        private void expect(String expected) {
            if (!text.startsWith(expected, index)) {
                throw new IllegalArgumentException("Expected " + expected);
            }
            index += expected.length();
        }
    }
}
