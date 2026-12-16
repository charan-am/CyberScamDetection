import { NextResponse } from "next/server";

/**
 * Same-origin bridge to the private FastAPI service.
 *
 * - The browser never learns the backend URL.
 * - Only the routes this app uses are forwarded.
 * - Requests are never retried and never cached.
 * - The body is capped before it reaches Python.
 */
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const BACKEND = (
  process.env.BACKEND_URL ||
  process.env.API_ORIGIN ||
  "http://127.0.0.1:8001"
).replace(/\/+$/, "");

/**
 * Preview deployments sit behind Vercel Authentication, which also covers the
 * private service URL. `PROTECTION_BYPASS_SECRET` is set only in the Preview
 * environment, so server-to-server calls pass preview protection without ever
 * exposing the secret to the browser. In production the variable is absent and
 * no extra header is sent.
 */
const BYPASS =
  process.env.PROTECTION_BYPASS_SECRET ||
  process.env.VERCEL_AUTOMATION_BYPASS_SECRET;

const ALLOWED: { method: string; pattern: RegExp }[] = [
  { method: "GET", pattern: /^health$/ },
  { method: "GET", pattern: /^ready$/ },
  { method: "POST", pattern: /^v3\/scan$/ },
  { method: "POST", pattern: /^v3\/qr-text$/ },
  { method: "POST", pattern: /^v3\/url$/ },
  { method: "POST", pattern: /^v3\/assistant$/ },
  { method: "POST", pattern: /^v3\/incident\/checklist$/ },
  { method: "GET", pattern: /^v3\/advisories$/ },
  { method: "GET", pattern: /^v3\/metrics$/ },
  { method: "GET", pattern: /^v3\/model$/ },
  { method: "GET", pattern: /^v3\/academy\/lessons$/ },
  { method: "POST", pattern: /^v3\/academy\/grade$/ },
];

const MAX_BODY_BYTES = 32 * 1024;
const TIMEOUT_MS = 20_000;

function notFound() {
  return NextResponse.json({ detail: "Not found." }, { status: 404 });
}

export async function GET(
  _request: Request,
  context: { params: Promise<{ path: string[] }> },
) {
  return forward("GET", context);
}

export async function POST(
  request: Request,
  context: { params: Promise<{ path: string[] }> },
) {
  return forward("POST", context, request);
}

async function forward(
  method: "GET" | "POST",
  context: { params: Promise<{ path: string[] }> },
  request?: Request,
) {
  const { path } = await context.params;
  const joined = (path ?? []).join("/");
  const allowed = ALLOWED.some(
    (entry) => entry.method === method && entry.pattern.test(joined),
  );
  if (!allowed) return notFound();

  if (!/^https?:\/\//i.test(BACKEND)) {
    return NextResponse.json(
      { detail: "The analysis service is not configured." },
      { status: 503 },
    );
  }

  let body: string | undefined;
  if (method === "POST") {
    if (!request) return notFound();
    const type = request.headers.get("content-type") || "";
    if (!type.toLowerCase().startsWith("application/json")) {
      return NextResponse.json(
        { detail: "Expected a JSON request." },
        { status: 415 },
      );
    }
    body = await request.text();
    if (new TextEncoder().encode(body).byteLength > MAX_BODY_BYTES) {
      return NextResponse.json(
        { detail: "The request is too large." },
        { status: 413 },
      );
    }
  }

  let upstream: Response;
  try {
    upstream = await fetch(`${BACKEND}/${joined}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...(BYPASS ? { "x-vercel-protection-bypass": BYPASS } : {}),
      },
      body,
      cache: "no-store",
      redirect: "manual",
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
  } catch {
    return NextResponse.json(
      { detail: "The analysis service is unreachable. Try again shortly." },
      { status: 503 },
    );
  }

  const payload = await upstream.text();
  const headers = new Headers({
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });
  const retryAfter = upstream.headers.get("retry-after");
  if (retryAfter) headers.set("Retry-After", retryAfter);

  return new NextResponse(payload, { status: upstream.status, headers });
}
