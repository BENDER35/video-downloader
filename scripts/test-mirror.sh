#!/usr/bin/env bash
# Local test of scripts/mirror.sh using two bare repositories.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git init --bare -q "$TMP/gh.git"
git init --bare -q "$TMP/gl.git"

# Seed both remotes with the current repository content.
mkdir -p "$TMP/seed"
git -C "$ROOT" archive HEAD | tar -x -C "$TMP/seed"
git -C "$TMP/seed" init -q
git -C "$TMP/seed" add -A
git -C "$TMP/seed" -c user.name=test -c user.email=test@example.com commit -qm "seed"
git -C "$TMP/seed" branch -M main
git -C "$TMP/seed" remote add gh "$TMP/gh.git"
git -C "$TMP/seed" remote add gl "$TMP/gl.git"
git -C "$TMP/seed" push -q gh main
git -C "$TMP/seed" push -q gl main
git -C "$TMP/gh.git" symbolic-ref HEAD refs/heads/main
git -C "$TMP/gl.git" symbolic-ref HEAD refs/heads/main

git clone -q "$TMP/gh.git" "$TMP/runner"
git -C "$TMP/runner" config user.name test
git -C "$TMP/runner" config user.email test@example.com

run_mirror() {
  (
    cd "$TMP/runner"
    GITHUB_URL="$TMP/gh.git" \
    GITLAB_URL="$TMP/gl.git" \
    BRANCH=main \
    MAX_ATTEMPTS=2 \
    bash "$ROOT/scripts/mirror.sh"
  )
}

assert_synced() {
  local gh gl
  gh="$(git -C "$TMP/gh.git" rev-parse main)"
  gl="$(git -C "$TMP/gl.git" rev-parse main)"
  [[ "$gh" == "$gl" ]] || { echo "FAIL: remotes differ ($gh vs $gl)"; exit 1; }
}

push_commit() {
  local clone="$1" file="$2" content="$3"
  echo "$content" > "$clone/$file"
  git -C "$clone" add "$file"
  git -C "$clone" -c user.name=test -c user.email=test@example.com commit -qm "$file"
  git -C "$clone" push -q origin main
}

echo "== Case 1: GitHub ahead -> GitLab =="
push_commit "$TMP/runner" one.txt "one"
run_mirror
assert_synced
git -C "$TMP/gl.git" show main:one.txt | grep -qx one

echo "== Case 2: GitLab ahead -> GitHub =="
git clone -q "$TMP/gl.git" "$TMP/glclone"
git -C "$TMP/glclone" config user.name test
git -C "$TMP/glclone" config user.email test@example.com
push_commit "$TMP/glclone" two.txt "two"
run_mirror
assert_synced
git -C "$TMP/gh.git" show main:two.txt | grep -qx two

echo "== Case 3: diverged histories -> merge =="
git -C "$TMP/runner" pull -q origin main
push_commit "$TMP/runner" three.txt "three"
push_commit "$TMP/glclone" four.txt "four"
run_mirror
assert_synced
for file in three.txt four.txt; do
  git -C "$TMP/gh.git" show "main:$file" >/dev/null
  git -C "$TMP/gl.git" show "main:$file" >/dev/null
done

echo
echo "Mirror test passed."
