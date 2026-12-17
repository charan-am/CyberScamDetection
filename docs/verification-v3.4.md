# Smart Protection 3.4.0 — developer preview

Build Android, run `python tools/package_extension.py`, `python -m pytest -q`,
`node --test browser-extension/tests/*.test.mjs`, then run `npm run test:data`
and `npm run build` in web. Generated packages stay out of Git. Publish the
prepared workspace only after checking the preview files against release.json.

Windows run: 489 pytest passes including package checks, 39 extension Node
passes, 10 website data passes. Chrome and Edge 159 via `tools/check_extension.py`
(`CG_BROWSER=msedge` for Edge): disposable profiles, packaged popup checks,
offline guidance, local counters and clear. A separate fixture copy pregrants
two hosts for synthetic selection, warning and cleanup tests. This does not
verify signed-in pages or native permission prompts. Popup loadEventEnd was
213.5 ms Chrome and 208.4 ms Edge in single runs, not analysis latency.

Android debug APK v2/v3 signature verified. API 30 emulator launch blocked
by disk capacity; latest build not runtime verified. No store submission.
Rollback: promote `dpl_B79CrPS32kcgvdj6suerGv1dpvXi` and recover sources via
`v3.3-stable-before-v3.4`. Remove unpacked add-ons and revoke notification
access before uninstalling the preview.
