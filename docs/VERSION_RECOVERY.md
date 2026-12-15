# Version recovery — CG Smart Shield

This document records the immutable references created before V3.2 work started, how
to download and run the stable V3.0 version, and how to restore it without rewriting
history or losing newer work.

## Reference map

| What | Reference | Resolves to |
| --- | --- | --- |
| V3.0 release tag | `v3.0.0` (annotated tag object `acaeaeac…`) | commit `88a5f12b040a2352c13d4de8cbb050c3f426543a` |
| Pre-V3.2 backup branch | `backup/v3.0-stable` | commit `b43d42a4046502890d5fc120f5f7faa0e48f1f09` |
| Pre-V3.2 backup tag | `v3.0-stable-before-v3.2` (annotated tag object `e7ab5619…`) | commit `b43d42a4046502890d5fc120f5f7faa0e48f1f09` |
| V3.2 work branch | `feature/v3.2-smart-shield` | branched from `420c4e8` (V3.1 tip) |
| Public V3.0 app | <https://charan-cyber-scam-detection.streamlit.app/> | deployed from `master` at `b43d42a` until V3.2 is approved |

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
still V3.0 while V3.2 is unmerged. To redeploy an earlier commit in Streamlit Cloud,
open the app's **Settings → General → Deploy from a specific commit** (or the
**Reboot** menu) and choose the commit. Do **not** delete and recreate the app: the
public URL would change.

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
- A new release tag is created only after separate approval.
- The V3.2 branch is pushed only after the security checks in
  `docs/security-privacy.md` pass.
