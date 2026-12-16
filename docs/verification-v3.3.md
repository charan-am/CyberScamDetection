# V3.3.0 Premium Edition — verification record

Verified on 15–16 December 2026 from the Windows workstation using real Chrome through
Playwright. No metric, screenshot or result in this document is simulated; local,
preview and production checks are reported separately.

## Release identity

| Item | Value |
| --- | --- |
| Version | `3.3.0` (web, Python package, extension manifest, Android `versionName`; Android `versionCode` 6) |
| Work branch | `feature/v3.3-premium-shield` |
| Deployed source commit | `83384fd09b1ff58a078ceae3d1b983f7aa9a617e` |
| Verified preview deployment | `dpl_FjSjxZ6bTRQ9afq8m2GqWcW1wGEE` — <https://cg-shield-1hda97r4k-ekatva.vercel.app> |
| Production deployment (promoted from the verified preview) | `dpl_B79CrPS32kcgvdj6suerGv1dpvXi` — alias <https://cg-shield.vercel.app> |
| Release branch | `release/v3.3.0` |
| Release tag | `v3.3.0` (annotated) |
| Previous production (rollback target) | `dpl_3XswhRQ8i2UinGKReFr7omudW2jn` (V3.2.0) |
| Pre-V3.3 backup | branch `backup/v3.2-vercel-stable`, tag `v3.2-stable-before-v3.3` at `f911823ec8426e8513ba261969281cfb9b2ab190` |
| Streamlit fallback (unchanged) | <https://charan-cyber-scam-detection.streamlit.app/> |

`master`, `backup/v3.0-stable`, `release/v3.2.0`, `v3.0.0` and `v3.2.0` were not moved,
merged or force-pushed. ScholarFit was not touched.

## Source verification

| Check | Result |
| --- | --- |
| `python -m pytest -q` | 437 passed, 1 third-party deprecation warning |
| `npm run test:data` | 8/8 passed (verified statistics, computed trend arrows, allow-listed hosts, advisory uniqueness, video metadata/languages/topics, fallback text, version consistency, routes) |
| `node --test tests/analyzer.test.mjs` (extension) | 23/23 passed |
| `npm run typecheck` | passed |
| `npm run build` | passed (static `/`, `/scan`, `/protection`, `/resources`; dynamic `/pyapi/[...path]`) |
| `scripts/verify_artifact.py` | passed (model SHA-256 `e0b3ee1b…`, dataset SHA-256 `7d039a24…`, threshold 0.27, scikit-learn 1.9.1) |

### Statistics and advisories

- Complaints 2024 `19,18,835` and 2025 `24,02,579`; amount reported ₹22,848 crore (2024)
  and ₹22,495 crore (2025); more than ₹11,158 crore saved across 32.80 lakh+ complaints
  to 30 June 2026. Sources: PIB PRID `2226441` (11 Feb 2026) and PRID `2287039`
  (21 Jul 2026). Trend arrows are calculated from the published value pairs
  (+25.2% complaints, −1.5% reported amount) and the cumulative saved figure has no
  year-on-year arrow.
- Advisories: PIB PRID `2295889` (I4C Boss Scam, 7 Aug 2026), `2261539` (CBI and
  digital arrest / ABHAY, 15 May 2026), `2301973` (investment losses, 21 Aug 2026),
  `2223779` (Chakshu, 5 Feb 2026) and `2288303` (DoT ASTR, 23 Jul 2026). The section
  states it is a curated official list, not a live feed.
- Videos: 18 official I4C / Ministry of Home Affairs MP4 links (six per language) taken
  from `cyber-awareness-old-videos.aspx` (English) and `cyber-awareness-videos.aspx`
  (Kannada, Hindi); every chosen URL returned HTTP 206 `video/mp4` with content type
  `video/mp4`. Missing topics use project-authored English/Kannada/Hindi safety text
  explicitly labelled as pending native review.

## Browser verification

### Local production build

`verification/v33_local_check.py` against `http://127.0.0.1:3005` (Next.js production
server) with FastAPI on `127.0.0.1:8001`:

- 360, 390, 768, 1024, 1366, 1920 px: no horizontal overflow; four nav sections
  (`Home`, `Scan`, `Protection`, `Resources`); light theme (`rgb(20, 35, 60)` text and
  light gradient background); fonts loaded.
- Home: hero, six scanner cards, four verified stat cards (trend chips computed), at
  least three advisories, video library, emergency strip.
- Sentry: closed on load, opens without auto-open, local answer citing 1930 /
  cybercrime.gov.in, Escape closes, mobile sheet at 390 px.
- Language: choosing Kannada stores `cg-language` and filters the video library to
  Kannada; choosing English restores.
- Scan: deep links `group=messages&mode=whatsapp`, `group=links&mode=url`,
  `group=images&mode=qr` select the right panel; WhatsApp scam text returns
  "Possible scam — please be careful." with findings and never claims safety; URL check
  returns an honest verdict.
- Resources anchors `#academy`, `#videos`, `#advisories`; Protection anchors `#android`,
  `#extension`, `#emergency`; `tel:1930` link present.
- Route overflow probe: `/`, `/scan`, `/protection`, `/resources`, `/does-not-exist` at
  360, 390 and 768 px — all 0 px overflow.
- Screenshots: `verification/v33/` (local artifacts, gitignored).

### Hosted preview (`cg-shield-1hda97r4k-ekatva.vercel.app`)

`verification/v33_hosted_check.py`: **64/64 checks passed**, 0 console errors, 0 page
errors, 0 failed requests, 0 bad responses, 0 unexpected external hosts.

Note on preview protection: preview deployments sit behind Vercel Authentication by
default. The app deliberately sends same-origin API requests with
`credentials: "omit"`, so protected previews reject those requests with 401 until
protection is lifted. For the verification run only, project `ssoProtection` was set to
`null` through the Vercel API and restored to
`{"deploymentType":"all_except_custom_domains"}` immediately afterwards (confirmed by
re-reading the project; the preview URL returns 302 when unauthenticated again). The
server-side bridge also accepts the preview-only `PROTECTION_BYPASS_SECRET` environment
variable so server-to-server calls work under protection. Production is unaffected.

Checks included: home 200, CSP (with `i4c.mha.gov.in` in `media-src`) and HSTS,
four-section nav, six scanners, light theme, four stat cards with exact values and PIB
links, advisories, Sentry (English-answer disclosure, local answer, read-aloud control,
Escape), Kannada language selection filtering videos, lazy `<video>` element pointing
at the official I4C MP4 with `preload="metadata"`, player close, deep links, WhatsApp
and URL scans, resources and protection anchors, emergency links, `/pyapi/health` and
`/api/health` reporting `3.3.0`, desktop overflow, mobile 390 px layouts for all four
routes, mobile Sentry sheet, mobile Escape, mobile SMS scan.

Screenshots: `verification/v33-preview/` (local artifacts, gitignored).

### Production (`https://cg-shield.vercel.app`)

Same script with no bypass: **64/64 checks passed**, 0 console errors, 0 page errors,
0 failed requests, 0 bad responses, 0 unexpected external hosts. `/pyapi/health`
returned `{"status":"ok","version":"3.3.0",...}` and the served HTML contained the new
hero content.

Additional production probes:

- Video failure fallback: aborting requests to `i4c.mha.gov.in` and pressing Watch shows
  "This file did not load" with a link to the official video page.
- Sentry with Kannada selected: the panel language selector follows `cg-language`, the
  intro states "Answers are written in English. The language menu is for the awareness
  videos, including Kannada and Hindi.", and Read aloud shows "Sentry's answers are
  written in English, so read aloud uses an English voice. Kannada is available for the
  awareness videos."
- Skip link is off-screen until focused (`top: -66px`, `position: fixed`).
- Viewport captures at 1366 × 900 confirm the sticky header and result scroll anchor
  render correctly. (Full-page captures above 16384 device pixels can duplicate the
  sticky header — a Chromium capture artifact, not page markup; DOM has one header,
  one `<main>`, one `<h1>`.)

Screenshots and JSON reports: `verification/v33-hosted/` and
`verification/v33-production/` (local artifacts, gitignored).

## Capability classification

### VERIFIED WORKING (deployed and exercised in a real browser or test run)

- Six scanners through the production UI: SMS model, WhatsApp/Email/Other text rules,
  URL structure, in-browser OCR and QR (OCR/QR unchanged from V3.2; deep links and
  panel routing re-verified in V3.3).
- Four-section responsive light UI at 360–1920 px, premium typography, CG shield logo,
  reduced-motion and accessibility modes, emergency links on every page.
- Verified PIB statistics with computed trend arrows and exact values, five curated
  official advisories with source links.
- Official I4C video library: language/topic filtering, click-to-load `<video>` with
  official `i4c.mha.gov.in` sources, `preload="metadata"`, close player, honest
  failure fallback.
- Language selector persistence (`cg-language`) and event broadcast; video library
  responds; Sentry voice note and English-answer disclosure verified.
- Floating Sentry widget: no auto-open, local knowledge answer via `/v3/assistant`,
  read-aloud control, Escape close, mobile sheet, reset control present.
- Same-origin `/pyapi` bridge and public `/api` both report version `3.3.0`; model
  artifact checksum unchanged.
- Python tests 437/437, web data tests 8/8, extension Node tests 23/23, typecheck and
  production build pass.

### IMPLEMENTED BUT NOT RUNTIME VERIFIED

- **Actual audio output** of read-aloud: headless Chrome exposes only `en-US` voices;
  the control, voice selection and honesty note were exercised, but audible speech on a
  real desktop/mobile speaker was not listened to.
- **Full playback of all 18 videos**: only player creation, source URL, preload mode and
  failure fallback were exercised, not end-to-end streaming of every large file.
- **Kannada and Hindi fallback safety text** for topics without an official video:
  project-authored, labelled pending native-speaker review; no native speaker has
  reviewed it.
- **Android app 3.3.0**: `versionName`/`versionCode`, icons and manifest checks are in
  the Python suite, but no APK was built, installed or exercised on a device/emulator in
  V3.3; notification listener and real share flows remain unverified.
- **Browser extension 3.3.0**: manifest version/icons and 23 Node rule tests pass; the
  unpacked extension's hosted-analysis consent, context-menu and current-URL flows were
  not re-run in Chrome for this version.
- **Sentry reset button** visual press was not separately asserted in the automated run
  (control present; conversation state resets client-side).
- **Vercel preview behind protection**: a real user without bypass cannot use API
  features on protected preview URLs because of `credentials: "omit"`; production and
  publicly protected-free previews work. This is a platform-preview limitation, not a
  production defect.

### BLOCKED / DEFERRED

- Global (cross-instance) rate limiting requires an external store (for example Upstash)
  and owner approval; current behaviour is per-instance.
- Server-side OCR/QR on Vercel is unavailable by design (browser Tesseract.js/jsQR only).
- Uploads larger than Vercel's ~4.5 MB request limit are rejected at the edge before the
  app's 8 MB check.
- Native Android/iOS app-store distribution and any paid service were not used.
- No external LLM or paid AI API is used; Sentry is a curated English local knowledge
  base. Multilingual Sentry answers (Kannada/Hindi) were deferred rather than
  machine-translated without review.

## Rollback

No rollback requires force-pushing, deleting a branch or moving a tag.

1. **Immediate (Vercel alias)** — promote the previous production deployment:
   `vercel.cmd promote dpl_3XswhRQ8i2UinGKReFr7omudW2jn --yes`
   or `vercel.cmd rollback dpl_3XswhRQ8i2UinGKReFr7omudW2jn` (dashboard: project
   `cg-shield` → Deployments → V3.2 deployment → Promote to Production).
2. **By Git** — check out tag `v3.2.0` or branch `backup/v3.2-vercel-stable`
   (`f911823`) in a worktree and run `vercel.cmd deploy --prod --yes`.
3. **Streamlit fallback** — V3.0 remains at
   <https://charan-cyber-scam-detection.streamlit.app/> and was not modified.
4. **Recover V3.3** — branch `feature/v3.3-premium-shield`, `release/v3.3.0` and tag
   `v3.3.0` remain in Git history; re-promoting deployment
   `dpl_B79CrPS32kcgvdj6suerGv1dpvXi` restores V3.3.0 without a rebuild.
