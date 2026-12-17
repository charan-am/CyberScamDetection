# CG Smart Protection · 4.1.0 developer preview

18 December 2026. Chrome Web Store search for the current extension name
and the repository did not identify a published listing. No submission,
account registration, agreements or payments were performed.

## Recovery

Pre-upgrade Git branch `backup/v4-before-chrome` and annotated tag
`v4.0.0-before-chrome` both refer to `e06e322` (the V4 preview plus
its verification record). Use `git worktree add --detach ../cg-before-chrome
v4.0.0-before-chrome` for a clean recovery copy without disturbing local files.
To roll back production, run `vercel.cmd promote dpl_3LLgzvoiDanp7gHALMCWm5h7KWto --yes`
in this linked project. Verify `/api/health` and **also** `/downloads/release.json`
and the browser hashes: the API and Android remain 4.0.0 in both deployments.
The old Chrome SHA-256 starts with `b037fe6c`. A website rollback cannot
uninstall a local extension. Remove the preview in Chrome and revoke grants
separately. No default branch changes are required.

## Artifacts

- [Demo](https://cg-shield.vercel.app/download#demo) with synthetic banking,
  lottery, ordinary and reserved-domain examples. No page monitoring.
- [Developer ZIP](https://cg-shield.vercel.app/downloads/cyberguardian-chrome.zip):
  88,552 bytes, SHA-256 `e102e1f83ef68ce96a7aecd975a9567bf8fd0796c4b6610221ade000890c4937`.
  [Source](https://github.com/charan-am/CyberScamDetection/tree/chrome-v4.1.0-preview/browser-extension).
- `python tools/chrome_store.py` builds the local `verification/chrome-store-4.1.0`
  kit. Upload candidate SHA-256 `8b1f6701619c217464eb219ab18a80db23bf7ee1a49b93a149cd816d7c0c9f1b`.
  Only the ZIP goes in the upload field. Use the numbered PNGs for listing
  screenshots; the 370 px popup reference is for review only. See [draft](Submission.md).
- The unpacked extension has a fixed public key for a predictable browser
  ID; no private key is bundled. The website checks that one ID and requires
  a fresh nonce echo. Presence is not an integrity or protection guarantee.
  The store archive omits that key, so the website will need the verified
  assigned ID before detecting store installations.
- Build the existing Android preview first if its APK is missing, then run
  `python tools/package_extension.py` before the web build. This copies the
  two local JS modules into the generated downloads folder for the lazy demo.
  The data tests compare them against extension sources. Deploy via the
  linked Vercel CLI from a packaged workspace, not a bare Git checkout.

## Evidence and limits

490 Python tests, 40 extension Node tests, 10 web data tests; model and
dataset verified by `scripts/verify_artifact.py`. TypeScript and production
build passed. The SMS input “Please share your OTP now” still scored
0.2621713969 against threshold 0.27, while the separate rules warned.

Disposable Chrome 159 profiles loaded the extracted public and store ZIPs.
`tools/check_extension.py` opened a real action popup via Chrome’s API.
Current URL and selected message were tested with explicit fixture-only host
grants. Synthetic menu events went through registered Chrome handlers, not
native OS menu clicks. The side-panel open call resolved; offline responses,
follow-up, minimise, restore and clear were exercised in the panel document.
Permission absence was tested, browser prompt decisions were not automated.
Revocation/session restart were simulated in the worker test. Removal, pause,
warnings, keyboard escape and messaging adapters used synthetic pages;
no authenticated conversations or live malicious destinations.

Chrome 159 local benchmark in the store build: 1,000 sequential pairs of
a roughly 4,000-character message and reserved URL, median 0.5 ms, p95
0.6 ms, max 6.2 ms. This is rule execution, not end-to-end UI latency.
One extension popup document navigation measured 58.6 ms. No continuous polling.
