# Distribution kit · 4.0.0 developer preview

**CG Shield – Smart Protection** · Check suspicious messages and links locally.
Spot impersonation, payment pressure and code requests. Practise with a harmless
example. Ask CG explains practical steps from curated guidance. Turn on optional
warnings for one tab or supported messaging sites. Results can be wrong.

**CG Smart Shield Android** · Share a message for offline advice, review the
text and redact codes. Optional Notification Shield warns about new previews
from approved apps. No SMS inbox permission or automated blocking.

## Disclosures and review

Use the [browser guide](../browser-extension/README.md) for permission
justifications and [Android guide](../android/README.md) for listener consent.
Public privacy disclosures: https://cg-shield.vercel.app/protection#privacy-title
and https://cg-shield.vercel.app/download#download-privacy-title.
Manual checks process selected text or addresses locally. Hosted features
send reviewed content to an explicitly chosen service. Vercel handles network
metadata. The extension stores settings, approved origins, aggregate counts
and last check metadata. No sale, ads, training or analytics integration.
Notification access is system-wide; the app filters packages before reading
previews, uses memory for duplicate suppression and never uploads previews.
POST_NOTIFICATIONS displays alerts; INTERNET supports manual service checks.
Android share images require explicit review for remote extraction.

1. Run the build and check the output against SHA256SUMS. Never submit
   the debug APK to Play. Review the synthetic screenshots under `verification/`
   (`store-demo.png`, `store-popup.png`, `capture-otp.png`, `capture-warning.png`).
2. Chrome: owner registers in the Web Store Developer Dashboard, pays any
   required registration fee, verifies email and two-step security. Upload
   the Chrome ZIP. Supply category, single purpose, permission explanations,
   privacy link, data disclosures, icons and screenshots; submit for review.
3. Edge: enrol in Microsoft Partner Center, verify publisher and submit the
   Edge ZIP with the same disclosures. Confirm Brave and Opera compatibility
   before directing users to a published listing.
4. Firefox: register on AMO, confirm extension ID, test the unsigned temporary
   build and optional collection consent. Review guarded Chromium sidePanel
   warnings; upload Firefox ZIP and source/build instructions for signing.
5. Android: verify Play Console account and current target SDK requirements.
   Configure owner-controlled upload signing and Play App Signing, build an
   AAB, complete Data Safety, notification access disclosure, content rating,
   testing track and device tests. Secure the signing key outside this repo.
6. Obtain owner approval before submission and GitHub Release publication.
   Confirm listing ID, version and public availability before replacing
   manual downloads with store links. CI debug keys vary between builds;
   distribute only the reviewed binaries matching the published digest list.
