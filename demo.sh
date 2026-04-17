#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$ROOT_DIR/mock-commit-coauthor"
GENERATOR="$SKILL_DIR/scripts/random_coauthor.py"
INSTALLER="$SKILL_DIR/scripts/install_prepare_commit_msg.py"

if [[ ! -f "$GENERATOR" ]]; then
  echo "Generator not found: $GENERATOR" >&2
  exit 1
fi

if [[ ! -f "$INSTALLER" ]]; then
  echo "Installer not found: $INSTALLER" >&2
  exit 1
fi

printf 'Random samples:\n'
for seed in 1 2 3 4 5; do
  python3 "$GENERATOR" --seed "$seed" --format git
done

tmp_repo="$(mktemp -d "${TMPDIR:-/tmp}/mock-commit-coauthor-demo.XXXXXX")"
trap 'rm -rf "$tmp_repo"' EXIT

git -C "$tmp_repo" init -q
git -C "$tmp_repo" config user.name "Demo User"
git -C "$tmp_repo" config user.email "demo@example.com"

python3 "$INSTALLER" --repo "$tmp_repo" >/dev/null

MOCK_COAUTHOR_SEED=17 git -C "$tmp_repo" commit --allow-empty -m "ship it" >/dev/null

printf '\nLast commit message:\n\n'
git -C "$tmp_repo" log -1 --pretty=%B
