# Smart Protection 3.4.1 — context-menu patch

Patch release for the browser extension. The website V3.4.0 design, backend,
ML model and Android 3.4.0 application are unchanged.

## Root cause

V3.4.0 `syncMenu()` awaited `readState()` but then started
`chrome.contextMenus.removeAll()` in a callback and returned before Chrome
finished. Five paths could start registration:

- `chrome.runtime.onInstalled` (install, update and unpacked reload)
- `chrome.runtime.onStartup`
- `chrome.storage.onChanged` when `enabled` or `paused` changed
- the popup's `CG_SYNC_PROTECTION` message
- the service worker's top-level `syncMenu()` call on every wake

Two overlapping completions could both run the `create()` sequence after
their `removeAll()` callbacks. The second registration of
`cg-shield-check-selection` (and then `cg-shield-check-link`) failed with
`Cannot create item with duplicate id cg-shield-check-selection`. The
`lastError` was never read and `await syncMenu()` did not wait for Chrome's
menu operations.

## Fix

- `browser-extension/background.js` serializes the complete state read and
  menu transaction in a promise queue. A new state change cannot interleave
  with an in-flight rebuild.
- `removeAll()`, `create()` and `update()` are wrapped in promises that read
  `chrome.runtime.lastError` inside the callback and also handle returned
  promises/rejections. Removal is awaited before creation.
- Install and update lifecycle events force one clean rebuild. Pause, resume
  and enable/disable use `contextMenus.update({visible})`, repairing with one
  rebuild if an existing item is missing. Startup, storage events and worker
  wakes no longer recreate Chrome-owned menus on every wake.
- Failures are logged, leave the queue usable and keep the rebuild flag dirty
  so the next sync can repair the pair. `CG_SYNC_PROTECTION` reports
  `{ok: false, reason: "menu_sync_failed"}` and the popup shows a reload hint.
- `browser-extension/tests/context-menus.test.mjs` adds seven regression tests:
  fresh install, extension reload, update, worker wake/startup, repeated and
  concurrent lifecycle/storage/popup sync, `lastError` on rejected removal,
  and recovery after a rejected create.

## Files changed

- `browser-extension/background.js`, `browser-extension/popup.js`
- `browser-extension/manifest.json`, `browser-extension/manifest.firefox.json`
  (version 3.4.1)
- `browser-extension/tests/context-menus.test.mjs`
- `tools/package_extension.py` (records the unchanged Android artifact as
  3.4.0 while release metadata is 3.4.1), `tools/check_native_menus.py`
- `web/components/DownloadCentre.tsx` and `web/tests/data.test.mjs`
  (per-artifact versions and release notes), `tests/test_release_packages.py`,
  `tests/integration/test_extension.py`, `tests/integration/test_vercel_bundle.py`
- `README.md` and this verification record

## Verification

- Python: `489 passed, 1 warning` with the 3.4.1 editable install.
- Extension Node: `46 passed` (39 existing plus 7 new).
- Website data: `10 passed`; `tsc --noEmit` and `next build` passed.
- Packaged Chrome 159 runtime checks passed: tool popup, manual message and
  link checks, local counters, pause/disable, offline Ask CG, synthetic
  WhatsApp Web and Google Messages fixtures. These are synthetic fixtures, not
  signed-in conversations or native permission prompts.
- Native Windows Chrome 159 context-menu check via `tools/check_native_menus.py`:
  - Fresh 3.4.1 install: selection and link items each appeared once after
    install, 12 concurrent sync requests, pause (both hidden), resume, worker
    restart and extension reload. No Chrome runtime errors.
  - In-place update from a locally built 3.4.0 ZIP to 3.4.1 at the same
    unpacked path: both items appeared once, pause/resume worked, worker
    restart and reload preserved one of each item, and Chrome runtime errors
    were `[]`.
- The 3.4.1 Download Centre on a local production build showed the Chrome card
  at `Version 3.4.1`, the Android card at `Version 3.4.0`, the checksum
  below and a served ZIP matching that checksum.

## Packaged artifacts

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `cyberguardian-chrome.zip` (same as Edge/Brave) | 85,823 | `94f5d9e214f33ee0e03dc3fabec2611354a903773325ff1aa920da1ca0877692` |
| `cyberguardian-firefox.zip` | 85,839 | `c4f38ea2a7dee56a04dbd346f6e54475ceb8afac37fb1f40c85c74eb566a79e4` |
| `cyberguardian-android.apk` (unchanged 3.4.0) | 231,199 | `8af3d5573dd23ce369777df4863b71eb0afa21c7f5c10c09aa9a4d2b617526a5` |

The prior 3.4.0 local Chrome package was 84,991 bytes with SHA-256
`115889d39540c3b387b344be4942c344b2dbf12ac3ba4dfff7f2e1ae402c067e`.
Generated artifacts under `web/public/downloads/` stay out of Git per project
policy. To reproduce, build Android (or restore its debug APK), run
`python tools/package_extension.py`, confirm `web/public/downloads/release.json`
and `SHA256SUMS.txt`, then build/deploy the prepared workspace. The Download
Centre reads the version and hash directly from `release.json`.

## Rollback

Previous releases are preserved: tag `v3.4.0`, branch `release/v3.4.0`,
`feature/v3.4-smart-protection`, and production deployment
`dpl_9nmYCEJ7DX3JiJBkPdR3NQfdbn3B` remain unchanged. Use
`git worktree add --detach ../cg-v340 v3.4.0` for a clean 3.4.0 copy, or
promote that deployment if rolling back the V3.4 site. Never move tags or
force-push shared branches. Remove the unpacked extension in
`chrome://extensions` before loading the older folder.

### Reloading the fixed extension in Chrome

Open `chrome://extensions`, find **CG Shield - Smart Protection** (version
3.4.1), click **Reload**, then close and reopen the popup. If the old folder is
still loaded, remove it and use **Load unpacked** on the extracted 3.4.1 folder.
Chrome retains the two context-menu entries once each; no browser restart is
required.
