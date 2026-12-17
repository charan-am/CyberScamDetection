# Version recovery — CG Smart Shield

This document records the immutable references created before V3.2 work started, how
to download and run the stable V3.0 version, and how to restore it without rewriting
history or losing newer work.

## V4 rollback

Restore the V3.4 production deployment `dpl_9nmYCEJ7DX3JiJBkPdR3NQfdbn3B`
from the cg-shield dashboard. Verify `/api/health`, `/pyapi/health` and all
downloads against that deployment's release.json. Source checkpoint:
`git worktree add --detach ../cg-v34 v3.4.0` or `backup/v3.4-before-v4`.
Disable the unpacked add-on and revoke Android notification access separately.
Android downgrades can require uninstalling and losing local settings.

## Smart Protection rollback

V3.4 work: `feature/v3.4-smart-protection`. The V3.3 pre-upgrade references
`backup/v3.3-smart-protection-baseline` and annotated `v3.3-stable-before-v3.4`
both resolve to `808f5ef12934f17cbc56882fecd1abed524eb0df`.
Use `git worktree add --detach ../cg-v33 v3.3-stable-before-v3.4` for a clean copy.
To restore V3.3 production, promote `dpl_B79CrPS32kcgvdj6suerGv1dpvXi`
in the cg-shield dashboard and verify both health routes and scanners.
Remove the unpacked extension and revoke Android notification access separately.
Android version downgrades or key changes may require uninstalling the debug
build first, clearing settings. Never reset shared branches or replace tags.

## Reference map

| What | Reference | Resolves to |
| --- | --- | --- |
| V3.0 release tag | `v3.0.0` (annotated tag object `acaeaeac…`) | commit `88a5f12b040a2352c13d4de8cbb050c3f426543a` |
| Pre-V3.2 backup branch | `backup/v3.0-stable` | commit `b43d42a4046502890d5fc120f5f7faa0e48f1f09` |
| Pre-V3.2 backup tag | `v3.0-stable-before-v3.2` (annotated tag object `e7ab5619…`) | commit `b43d42a4046502890d5fc120f5f7faa0e48f1f09` |
| V3.2 work branch | `feature/v3.2-smart-shield` | branched from `420c4e8` (V3.1 tip) |
| V3.2 release branch | `release/v3.2.0` | final hosted-verified V3.2 commit |
| V3.2 release tag | `v3.2.0` (annotated) | same commit as `release/v3.2.0`; created after hosted verification |
| V3.2 deployed source | `f911823ec8426e8513ba261969281cfb9b2ab190` | production deployment `dpl_3XswhRQ8i2UinGKReFr7omudW2jn` |
| Pre-V3.3 backup branch | `backup/v3.2-vercel-stable` | commit `f911823ec8426e8513ba261969281cfb9b2ab190` |
| Pre-V3.3 backup tag | `v3.2-stable-before-v3.3` (annotated tag object `acdc9836…`) | commit `f911823ec8426e8513ba261969281cfb9b2ab190` |
| V3.3 work branch | `feature/v3.3-premium-shield` | branched from `e09bf5d6988c36b09a05aa2a664fb1f1114f2ff5` |
| V3.3 deployed source | `83384fd09b1ff58a078ceae3d1b983f7aa9a617e` | preview `dpl_FjSjxZ6bTRQ9afq8m2GqWcW1wGEE`; production `dpl_B79CrPS32kcgvdj6suerGv1dpvXi` (promoted from that preview) |
| V3.3 release branch | `release/v3.3.0` | final hosted-verified V3.3 commit with documentation |
| V3.3 release tag | `v3.3.0` (annotated) | created after hosted preview and production verification |
| Public V3.3 website | <https://cg-shield.vercel.app> | Vercel project `ekatva/cg-shield`, Hobby plan |
| Public V3.0 app | <https://charan-cyber-scam-detection.streamlit.app/> | still deployed from `master` at `b43d42a` as fallback |

**Exact stable commit (public V3.0):**

```
b43d42a4046502890d5fc120f5f7faa0e48f1f09
```

The backup branch and the annotated backup tag were pushed and verified with
`git ls-remote`. Both resolve to `b43d42a…`; the tag object is `e7ab5619…`. The
original `v3.0.0` tag was not moved: its tag object is `acaeaeac…` and it still
peels to `88a5f12…`.

Quick links:

- Backup branch: <https://github.com/charan-am/CyberScamDetection/tree/backup/v3.0-stable>
- Backup tag: <https://github.com/charan-am/CyberScamDetection/tree/v3.0-stable-before-v3.2>
- V3.0 release: <https://github.com/charan-am/CyberScamDetection/tree/v3.0.0>
- V3.2 branch: <https://github.com/charan-am/CyberScamDetection/tree/feature/v3.2-smart-shield>
- V3.2 release branch: <https://github.com/charan-am/CyberScamDetection/tree/release/v3.2.0>
- V3.2 release tag: <https://github.com/charan-am/CyberScamDetection/tree/v3.2.0>
- V3.3 backup branch: <https://github.com/charan-am/CyberScamDetection/tree/backup/v3.2-vercel-stable>
- V3.3 backup tag: <https://github.com/charan-am/CyberScamDetection/tree/v3.2-stable-before-v3.3>
- V3.3 branch: <https://github.com/charan-am/CyberScamDetection/tree/feature/v3.3-premium-shield>
- V3.3 release branch: <https://github.com/charan-am/CyberScamDetection/tree/release/v3.3.0>
- V3.3 release tag: <https://github.com/charan-am/CyberScamDetection/tree/v3.3.0>
- Public site (V3.3.0): <https://cg-shield.vercel.app>

## Download and run the stable V3.0 version

### Option A — read-only source download

1. Open <https://github.com/charan-am/CyberScamDetection/tree/v3.0.0>.
2. Choose **Code → Download ZIP**.
3. Extract it into a new folder (do not overwrite the working V3.2 folder).
4. Follow `docs/deployment.md` from that folder.

### Option B — separate Git worktree (recommended)

```powershell
git fetch origin --tags
git worktree add ..\CyberScamDetection-v3.0 b43d42a4046502890d5fc120f5f7faa0e48f1f09
cd ..\CyberScamDetection-v3.0
```

A worktree gives you the exact stable files without switching or disturbing the
V3.2 working tree. Run the app from there:

```powershell
uv venv .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
$env:PYTHONPATH = "app;src"
.\.venv\Scripts\python.exe -m streamlit run app\streamlit_app.py --server.port 8503
```

The local API can be started the same way as V3.2:

```powershell
.\.venv\Scripts\python.exe -m uvicorn scamdetector.api:app --host 127.0.0.1 --port 8003
```

### Option C — the public deployment

The public Streamlit app at <https://charan-cyber-scam-detection.streamlit.app/> is
still V3.0 and remains the fallback; V3.2 was deployed separately to Vercel and was
not merged into `master`. To redeploy an earlier commit in Streamlit Cloud, open the
app's **Settings → General → Deploy from a specific commit** (or the **Reboot** menu)
and choose the commit. Do **not** delete and recreate the app: the public URL would
change.

### Option D — the public Vercel site

The primary site is <https://cg-shield.vercel.app>. The **V3.3.0** baseline is from
`release/v3.3.0` / tag `v3.3.0` (deployed source `83384fd`,
production deployment `dpl_B79CrPS32kcgvdj6suerGv1dpvXi`, promoted from verified
preview `dpl_FjSjxZ6bTRQ9afq8m2GqWcW1wGEE`). It does not affect the Streamlit app,
`master`, `backup/v3.0-stable` or any existing tag.

To roll the Vercel site back from V3.3.0 to V3.2.0 (previous production
`dpl_3XswhRQ8i2UinGKReFr7omudW2jn`, source `f911823`):

1. Promote the previous production deployment:
   `vercel.cmd promote dpl_3XswhRQ8i2UinGKReFr7omudW2jn --yes` or
   `vercel.cmd rollback dpl_3XswhRQ8i2UinGKReFr7omudW2jn`.
2. Dashboard alternative: project `cg-shield` → **Deployments** → choose the V3.2.0
   production deployment → **Promote to Production**. The `cg-shield.vercel.app`
   alias moves immediately.
3. Or deploy an older commit from a temporary worktree:
   `git worktree add ..\cg-rollback v3.2.0` then
   `vercel.cmd deploy --prod --yes` from that folder.
4. To restore V3.3.0 without rebuilding, re-promote
   `dpl_B79CrPS32kcgvdj6suerGv1dpvXi`. To take the Vercel site offline without touching
   Git or Streamlit, delete the `cg-shield` project in the Vercel dashboard.

Preview note: Vercel Authentication covers preview deployments. The app's same-origin
API calls use `credentials: "omit"`, so API features only work on previews when
protection is temporarily disabled for the check or the preview is promoted to
production. The server-side bridge reads an optional preview-only
`PROTECTION_BYPASS_SECRET` environment variable for server-to-server calls; it is not
set in Production.

No rollback step requires force-pushing, deleting a branch or moving a tag.

## Safely restore V3.0 (history-preserving)

Never force-push `master`, never delete the V3.2 branch, and never delete a tag.
GitHub keeps the old commit reachable through the backup branch and tag, so a
restore can be a normal reviewable commit.

### A. Restore `master` to the stable state

```powershell
git fetch origin
git switch master
git pull --ff-only

# Create a reviewable revert commit for every change after the stable commit.
# Replace <stable> and <current-tip> with the real SHAs.
git revert --no-commit <stable>..<current-tip>
git commit -m "revert: restore V3.0 behaviour while keeping history"
git push origin master
```

If the unmerged V3.1/V3.2 work never reached `master`, `master` already equals
`b43d42a…` and no revert is needed. Check first:

```powershell
git rev-parse origin/master
```

### B. Restore the public app only

Use Streamlit Cloud's commit selector (Option C above). This changes what is served
without rewriting Git history at all.

### C. Restore a tagged release into a fresh folder

```powershell
git fetch origin --tags
git worktree add ..\CyberScamDetection-restore v3.0.0
```

## Preserve newer work before restoring

1. Record the current tip first:

   ```powershell
   git rev-parse HEAD
   ```

2. Push a dated safety branch (if it is not already pushed):

   ```powershell
   git switch feature/v3.2-smart-shield
   git push -u origin feature/v3.2-smart-shield
   git branch backup/v3.2-smart-shield-2026-12-15
   git push origin backup/v3.2-smart-shield-2026-12-15
   ```

3. Do the restore on a **new** branch or on `master` with `git revert` as above.
   The V3.2 branch and its backup remain untouched and can be re-applied with
   `git cherry-pick`, a new pull request, or `git merge` after review.

4. If a restore is being prepared locally and you are unsure, create a bundle that
   contains every ref:

   ```powershell
   git bundle create CyberScamDetection-all-refs.bundle --all
   ```

## Rules that keep this recoverable

- Tags and backup branches are append-only. Never force-push or delete them.
- No secrets, keystores, APKs, screenshots or `.env` files belong in any backup.
- A new release tag is created only after separate approval. `v3.2.0` was created
  only after the hosted API and browser verification passed.
- The V3.2 branch is pushed only after the security checks in
  `docs/security-privacy.md` pass.
