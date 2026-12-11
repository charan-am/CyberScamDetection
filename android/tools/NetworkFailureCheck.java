package com.charanam.cyberscamdetection;

/** Desktop checks for timeout, retry and unreachable-backend handling. */
public final class NetworkFailureCheck {

    private static int failures;

    public static void main(String[] args) throws Exception {
        if (args.length < 2) {
            System.err.println("usage: NetworkFailureCheck <slow-url> <closed-url>");
            System.exit(2);
        }

        BackendClient client = new BackendClient(800, 1000, 200);

        long started = System.nanoTime();
        try {
            client.analyze(args[0], "timeout test message");
            fail("slow server should time out");
        } catch (BackendClient.ApiException exc) {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000L;
            System.out.println("  timeout after " + elapsedMs + " ms: " + exc.getMessage());
            expect(elapsedMs >= 1800, "the client should make two timed-out attempts");
            expect(exc.getMessage().toLowerCase().contains("reach")
                    || exc.getMessage().toLowerCase().contains("connection"), "friendly timeout message");
        }

        started = System.nanoTime();
        try {
            client.analyze(args[1], "closed port test message");
            fail("closed port should fail");
        } catch (BackendClient.ApiException exc) {
            long elapsedMs = (System.nanoTime() - started) / 1_000_000L;
            System.out.println("  unreachable after " + elapsedMs + " ms: " + exc.getMessage());
        }

        System.out.println(failures == 0 ? "NETWORK FAILURE CHECKS OK" : "NETWORK FAILURE CHECKS FAILED");
        if (failures != 0) {
            System.exit(1);
        }
    }

    private static void expect(boolean condition, String description) {
        if (!condition) {
            fail(description);
        }
    }

    private static void fail(String description) {
        failures++;
        System.out.println("  FAIL: " + description);
    }

    private NetworkFailureCheck() {
    }
}
