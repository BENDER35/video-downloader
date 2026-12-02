#!/usr/bin/env bash
# Bidirectional mirror between GitHub and GitLab.
#
# Environment:
#   GITHUB_REPO   owner/name on GitHub   (default: BENDER35/video-downloader)
#   GITLAB_REPO   namespace/name on GitLab (default: BENDER_5000/video-downloader)
#   GITHUB_TOKEN  token with repo access (not needed when GITHUB_URL is set)
#   GITLAB_TOKEN  token with write_repository access (not needed when GITLAB_URL is set)
#   GITHUB_URL / GITLAB_URL  override remote URLs (used by the local test)
#   BRANCH        branch to mirror (default: main)
#   MAX_ATTEMPTS  retry count (default: 3)
#
# The script is idempotent: it fast-forwards when one side is ahead, merges
# when both sides diverged, and does nothing when they already match.
set -euo pipefail

# Never wait for interactive credentials in CI.
export GIT_TERMINAL_PROMPT=0

GITHUB_REPO="${GITHUB_REPO:-BENDER35/video-downloader}"
GITLAB_REPO="${GITLAB_REPO:-BENDER_5000/video-downloader}"
BRANCH="${BRANCH:-main}"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-3}"

log() { printf '[mirror] %s\n' "$*"; }

if [[ -n "$(git status --porcelain)" && "${ALLOW_DIRTY:-0}" != "1" ]]; then
  echo "Working tree has uncommitted changes. Commit or stash them, or set ALLOW_DIRTY=1." >&2
  exit 1
fi

if [[ -z "${GITHUB_URL:-}" ]]; then
  : "${GITHUB_TOKEN:?GITHUB_TOKEN is required when GITHUB_URL is not set}"
  GITHUB_URL="https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPO}.git"
fi
if [[ -z "${GITLAB_URL:-}" ]]; then
  : "${GITLAB_TOKEN:?GITLAB_TOKEN is required when GITLAB_URL is not set}"
  GITLAB_URL="https://oauth2:${GITLAB_TOKEN}@gitlab.com/${GITLAB_REPO}.git"
fi

git config user.name "mirror-bot"
git config user.email "mirror-bot@users.noreply.github.com"

git remote remove gh >/dev/null 2>&1 || true
git remote remove gl >/dev/null 2>&1 || true
git remote add gh "$GITHUB_URL"
git remote add gl "$GITLAB_URL"

fetch_branch() {
  git fetch --prune "$1" "+refs/heads/${BRANCH}:refs/remotes/$1/${BRANCH}" 2>/dev/null
}

sync_once() {
  fetch_branch gh || true
  fetch_branch gl || true

  if ! git show-ref --verify --quiet "refs/remotes/gh/${BRANCH}"; then
    log "Branch ${BRANCH} is missing on GitHub; seeding it."
    git push gh "HEAD:refs/heads/${BRANCH}" || return 1
    fetch_branch gh || return 1
  fi
  if ! git show-ref --verify --quiet "refs/remotes/gl/${BRANCH}"; then
    log "Branch ${BRANCH} is missing on GitLab; seeding it."
    git push gl "HEAD:refs/heads/${BRANCH}" || return 1
    fetch_branch gl || return 1
  fi

  local gh_sha gl_sha
  gh_sha="$(git rev-parse "refs/remotes/gh/${BRANCH}")"
  gl_sha="$(git rev-parse "refs/remotes/gl/${BRANCH}")"
  log "GitHub ${gh_sha:0:12} | GitLab ${gl_sha:0:12}"

  git checkout -B "$BRANCH" "$gh_sha" >/dev/null 2>&1

  if [[ "$gh_sha" == "$gl_sha" ]]; then
    log "Already in sync."
    return 0
  fi

  if git merge-base --is-ancestor "$gh_sha" "$gl_sha"; then
    log "GitLab is ahead; fast-forwarding GitHub."
    git reset --hard "$gl_sha" >/dev/null
  elif git merge-base --is-ancestor "$gl_sha" "$gh_sha"; then
    log "GitHub is ahead; fast-forwarding GitLab."
    git reset --hard "$gh_sha" >/dev/null
  else
    log "Diverged histories; merging both sides."
    if ! git merge --no-edit -m "chore: mirror merge $(date -u +%Y-%m-%dT%H:%M:%SZ)" "$gl_sha" >/dev/null 2>&1; then
      git merge --abort >/dev/null 2>&1 || true
      return 1
    fi
  fi

  git push gh "${BRANCH}:${BRANCH}" || return 1
  git push gl "${BRANCH}:${BRANCH}" || return 1
  return 0
}

for attempt in $(seq 1 "$MAX_ATTEMPTS"); do
  if sync_once; then
    log "Mirror complete."
    exit 0
  fi
  log "Attempt ${attempt}/${MAX_ATTEMPTS} failed; retrying in 5s..."
  sleep 5
done

log "Mirror failed after ${MAX_ATTEMPTS} attempts."
exit 1
