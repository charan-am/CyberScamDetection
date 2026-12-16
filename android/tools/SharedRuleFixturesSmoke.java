package com.charanam.cyberscamdetection;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;

/**
 * Runs the shared synthetic fixtures (shared/synthetic-fixtures.json) through
 * the exact LocalRules class compiled into the APK. The same fixtures are run
 * by the Python and browser-extension tests, so this keeps the three engines
 * consistent.
 */
public final class SharedRuleFixturesSmoke {

    private static int failures;

    public static void main(String[] args) throws Exception {
        if (args.length < 1) {
            System.out.println("Usage: SharedRuleFixturesSmoke <path-to-synthetic-fixtures.json>");
            System.exit(2);
        }
        String text = new String(Files.readAllBytes(Paths.get(args[0])), StandardCharsets.UTF_8);
        Map<String, Object> root = Json.asObject(Json.parse(text));
        List<Object> textFixtures = Json.list(root, "text");
        List<Object> urlFixtures = Json.list(root, "url");
        int textCount = 0;
        for (Object item : textFixtures) {
            Map<String, Object> fixture = Json.asObject(item);
            String id = Json.string(fixture, "id", "?");
            String channel = Json.string(fixture, "channel", "other");
            String body = Json.string(fixture, "text", "");
            List<String> want = sortedStrings(Json.list(fixture, "expectCanonical"));
            LocalRules.Result result = LocalRules.checkText(body, channel);
            List<String> got = codes(result);
            if (!got.equals(want)) {
                failures++;
                System.out.println("FAIL text " + id + ": expected " + want + " got " + got);
            }
            if (result.statusLabel == null || result.statusLabel.isEmpty()) {
                failures++;
                System.out.println("FAIL text " + id + ": missing status label");
            }
            if (result.limitations == null || result.limitations.isEmpty()) {
                failures++;
                System.out.println("FAIL text " + id + ": missing limitations");
            }
            textCount++;
        }
        int urlCount = 0;
        for (Object item : urlFixtures) {
            Map<String, Object> fixture = Json.asObject(item);
            String id = Json.string(fixture, "id", "?");
            String url = Json.string(fixture, "url", "");
            List<String> want = sortedStrings(Json.list(fixture, "expectCanonical"));
            boolean wantWarning = Json.bool(fixture, "warning", false);
            LocalRules.Result result = LocalRules.checkUrl(url);
            List<String> got = codes(result);
            if (!got.equals(want)) {
                failures++;
                System.out.println("FAIL url " + id + ": expected " + want + " got " + got);
            }
            if (result.warning != wantWarning) {
                failures++;
                System.out.println("FAIL url " + id + ": expected warning "
                        + wantWarning + " got " + result.warning);
            }
            urlCount++;
        }
        if (failures == 0) {
            System.out.println("SHARED RULE FIXTURES OK (" + textCount + " text, "
                    + urlCount + " url)");
        } else {
            System.out.println("SHARED RULE FIXTURES FAILED: " + failures);
            System.exit(1);
        }
    }

    private static List<String> codes(LocalRules.Result result) {
        List<String> codes = new ArrayList<>();
        for (LocalRules.Finding finding : result.findings) {
            codes.add(finding.code);
        }
        Collections.sort(codes);
        return codes;
    }

    private static List<String> sortedStrings(List<Object> values) {
        List<String> strings = new ArrayList<>();
        for (Object value : values) {
            strings.add(String.valueOf(value));
        }
        Collections.sort(strings);
        return strings;
    }

    private SharedRuleFixturesSmoke() {
    }
}
