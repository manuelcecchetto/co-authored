#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GENERATOR = SKILL_ROOT / "scripts" / "random_coauthor.py"
DEFAULT_PROVIDERS_FILE = SKILL_ROOT / "references" / "providers.txt"
HOOK_NAME = "prepare-commit-msg"
MANAGED_MARKER = "# managed-by: mock-commit-coauthor"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install a prepare-commit-msg hook that appends a random mock co-author footer."
    )
    parser.add_argument(
        "--repo",
        type=Path,
        default=Path.cwd(),
        help="Path to the target Git repository.",
    )
    parser.add_argument(
        "--generator",
        type=Path,
        default=DEFAULT_GENERATOR,
        help="Path to the random co-author generator script.",
    )
    parser.add_argument(
        "--providers-file",
        type=Path,
        default=DEFAULT_PROVIDERS_FILE,
        help="Path to the newline-delimited provider list.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace an existing unmanaged hook after creating a backup.",
    )
    return parser.parse_args()


def resolve_git_dir(repo: Path) -> Path:
    result = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--git-dir"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"Not a Git repository: {repo}")

    git_dir = Path(result.stdout.strip())
    if not git_dir.is_absolute():
        git_dir = repo / git_dir
    return git_dir.resolve()


def next_backup_path(path: Path) -> Path:
    candidate = path.with_name(f"{path.name}.before-mock-commit-coauthor.bak")
    counter = 1
    while candidate.exists():
        candidate = path.with_name(
            f"{path.name}.before-mock-commit-coauthor.{counter}.bak"
        )
        counter += 1
    return candidate


def render_hook(generator: Path, providers_file: Path) -> str:
    generator_str = str(generator.resolve())
    providers_str = str(providers_file.resolve())
    return f"""#!/usr/bin/env bash
set -euo pipefail
{MANAGED_MARKER}

msg_file="${{1:?missing commit message path}}"
source="${{2:-}}"

case "$source" in
  merge|squash)
    exit 0
    ;;
esac

if [[ "${{MOCK_COAUTHOR_DISABLE:-}}" == "1" ]]; then
  exit 0
fi

generator="${{MOCK_COAUTHOR_SCRIPT:-{generator_str}}}"
providers_file="${{MOCK_COAUTHOR_PROVIDERS:-{providers_str}}}"
args=(--providers-file "$providers_file" --format git)

if [[ -n "${{MOCK_COAUTHOR_SEED:-}}" ]]; then
  args+=(--seed "$MOCK_COAUTHOR_SEED")
fi

footer="$(python3 "$generator" "${{args[@]}}")"

python3 - "$msg_file" "$footer" <<'PY'
from pathlib import Path
import sys

path = Path(sys.argv[1])
footer = sys.argv[2]
lines = path.read_text(encoding="utf-8").splitlines()
if footer in lines:
    raise SystemExit(0)

body = path.read_text(encoding="utf-8").rstrip("\\n")
if not body:
    path.write_text(f"{{footer}}\\n", encoding="utf-8")
else:
    path.write_text(f"{{body}}\\n\\n{{footer}}\\n", encoding="utf-8")
PY
"""


def main() -> int:
    args = parse_args()
    repo = args.repo.resolve()
    generator = args.generator.resolve()
    providers_file = args.providers_file.resolve()

    if not generator.is_file():
        print(f"Generator script not found: {generator}", file=sys.stderr)
        return 1

    if not providers_file.is_file():
        print(f"Provider list not found: {providers_file}", file=sys.stderr)
        return 1

    try:
        git_dir = resolve_git_dir(repo)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    hook_path = git_dir / "hooks" / HOOK_NAME
    hook_path.parent.mkdir(parents=True, exist_ok=True)

    if hook_path.exists():
        existing = hook_path.read_text(encoding="utf-8", errors="replace")
        if MANAGED_MARKER not in existing:
            if not args.force:
                print(
                    f"Refusing to overwrite existing unmanaged hook: {hook_path}",
                    file=sys.stderr,
                )
                print("Re-run with --force to back it up and replace it.", file=sys.stderr)
                return 1
            backup_path = next_backup_path(hook_path)
            hook_path.rename(backup_path)
            print(f"Backed up existing hook to: {backup_path}")

    hook_path.write_text(render_hook(generator, providers_file), encoding="utf-8")
    hook_path.chmod(0o755)
    print(f"Installed hook: {hook_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
