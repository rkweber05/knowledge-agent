#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://gitlab.com/gitlab-com/content-sites/handbook.git"
COMMIT="86d9628c1b14347557e158142e72af01fd867a76"
TARGET="data/corpus/handbook"
SECTIONS=("content/handbook/security/" "content/handbook/people-group/")

if [ -d "$TARGET/.git" ]; then
  echo "Corpus already present in $TARGET"
  exit 0
fi

git init --quiet "$TARGET"
git -C "$TARGET" remote add origin "$REPO_URL"
git -C "$TARGET" sparse-checkout set --no-cone "${SECTIONS[@]}"
git -C "$TARGET" fetch --quiet --depth 1 --filter=blob:none origin "$COMMIT"
git -C "$TARGET" checkout --quiet FETCH_HEAD

echo "Fetched $(find "$TARGET/content" -name '*.md' | wc -l | tr -d ' ') Markdown files into $TARGET"
