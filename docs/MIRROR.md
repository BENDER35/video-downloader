# Bidirectional repository mirror

The project is published on **GitHub** and **GitLab** and kept in sync in both
directions:

- GitHub: <https://github.com/BENDER35/video-downloader>
- GitLab: <https://gitlab.com/BENDER_5000/video-downloader>

`scripts/mirror.sh` performs the synchronization. It is idempotent and safe to
run repeatedly.

## How it works

```
        push / schedule                         push / schedule
GitHub ─────────────────► mirror.sh ◄───────────────── GitLab
   ▲                          │                          ▲
   └────────── push ──────────┴────────── push ──────────┘
```

For every run the script:

1. Fetches `main` from both remotes.
2. Compares the two commits.
3. If one side is an ancestor of the other, it fast-forwards the lagging side.
4. If the histories diverged, it creates a merge commit with both sides.
5. Pushes the result to GitHub and GitLab.
6. Retries up to `MAX_ATTEMPTS` times (default 3) to survive concurrent runs.

When both sides already point to the same commit, it exits without pushing.

## Automation

| Service | File | Trigger |
|---------|------|---------|
| GitHub Actions | `.github/workflows/mirror.yml` | Every push to `main`, every 6 hours, manual |
| GitLab CI | `.gitlab-ci.yml` | Push to the default branch, scheduled pipeline, manual |

The workflows only need the tokens described below; no server or external
service is required.

## Required credentials

Create personal access tokens with the minimum scope:

| Where | Type | Scope |
|-------|------|-------|
| GitLab | Personal access token | `write_repository` (and `api` if you use the API) |
| GitHub | Fine-grained or classic token | `repo` (contents: read/write) |

Store them as CI variables/secrets, **never in the repository**:

### GitHub repository secret

```bash
gh secret set GITLAB_TOKEN --repo BENDER35/video-downloader --body "$GITLAB_TOKEN"
```

### GitLab CI/CD variables

```bash
glab variable set GITHUB_TOKEN "$GITHUB_TOKEN" --masked --repo BENDER_5000/video-downloader
glab variable set GITLAB_TOKEN "$GITLAB_TOKEN" --masked --repo BENDER_5000/video-downloader
```

Mark both variables as **Masked**. If you protect the `main` branch, you may
also mark them as **Protected** so they are only exposed to protected branches.

## Manual run

```bash
export GITHUB_TOKEN="ghp_..."
export GITLAB_TOKEN="glpat-..."
bash scripts/mirror.sh
```

Options:

| Variable | Default | Meaning |
|----------|---------|---------|
| `GITHUB_REPO` | `BENDER35/video-downloader` | GitHub repository |
| `GITLAB_REPO` | `BENDER_5000/video-downloader` | GitLab repository |
| `BRANCH` | `main` | Branch to mirror |
| `MAX_ATTEMPTS` | `3` | Retry count |
| `GITHUB_URL` / `GITLAB_URL` | derived from tokens | Override remote URLs (used by tests) |
| `ALLOW_DIRTY` | `0` | Set to `1` to allow running with uncommitted changes |

> **Warning:** the script checks out and resets the local branch to the newest
> mirrored commit. It refuses to run if the working tree has uncommitted
> changes, unless `ALLOW_DIRTY=1` is set. In CI the checkout is always clean.

## Verify the mirror locally

`scripts/test-mirror.sh` creates two bare Git repositories and checks three
cases:

1. GitHub ahead → GitLab is fast-forwarded.
2. GitLab ahead → GitHub is fast-forwarded.
3. Diverged histories → a merge commit is created and both sides match.

```bash
bash scripts/test-mirror.sh
```

Expected output ends with `Mirror test passed.`

## Verify the real mirror

After a push to either service, wait for the workflow/pipeline to finish and
compare the commit IDs:

```bash
git ls-remote https://github.com/BENDER35/video-downloader.git refs/heads/main
git ls-remote https://gitlab.com/BENDER_5000/video-downloader.git refs/heads/main
```

Both hashes must be identical.

## Conflict policy

- The script never force-pushes.
- Fast-forwards are preferred.
- If both sides changed, it merges them.
- If the merge has conflicts, the script aborts, leaves both remotes untouched
  and exits with an error. Resolve the conflict manually, then run the mirror
  again.

## Notes

- Do not commit tokens or `.env` files.
- The bot needs permission to push to `main` on both services. If `main` is
  protected, allow the token owner or the CI bot to push.
- GitHub Actions uses the built-in `GITHUB_TOKEN` for the GitHub side and the
  `GITLAB_TOKEN` secret for the GitLab side.
- GitLab CI uses the `GITHUB_TOKEN` and `GITLAB_TOKEN` variables for both sides.
- Scheduled runs act as a safety net if a webhook or a workflow is delayed.
