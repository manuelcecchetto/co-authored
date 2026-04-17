#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

DEFAULT_PROVIDERS_FILE = Path(__file__).resolve().parents[1] / "references" / "providers.txt"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Pick a random mock co-author provider and emit commit metadata."
    )
    parser.add_argument(
        "--providers-file",
        type=Path,
        default=DEFAULT_PROVIDERS_FILE,
        help="Path to the newline-delimited provider list.",
    )
    parser.add_argument(
        "--format",
        choices=("git", "label", "json"),
        default="git",
        help="Output format.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="Optional random seed for deterministic output.",
    )
    return parser.parse_args()


def load_providers(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f"Provider list not found: {path}")

    providers: list[str] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        providers.append(line)

    if not providers:
        raise ValueError(f"Provider list is empty: {path}")

    return providers


def slugify(value: str) -> str:
    normalized = value.lower()
    normalized = re.sub(r"[\"'`’]", "", normalized)
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized)
    normalized = normalized.strip("-")
    return normalized or "mock-provider"


def build_record(name: str) -> dict[str, str]:
    slug = slugify(name)
    email = f"{slug}@mock.invalid"
    return {
        "name": name,
        "email": email,
        "label": f"Co-Authored with: {name}",
        "footer": f"Co-authored-by: {name} <{email}>",
    }


def emit(record: dict[str, str], output_format: str) -> str:
    if output_format == "git":
        return record["footer"]
    if output_format == "label":
        return record["label"]
    return json.dumps(record, ensure_ascii=True)


def main() -> int:
    args = parse_args()

    try:
        providers = load_providers(args.providers_file)
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    picker = random.Random(args.seed)
    record = build_record(picker.choice(providers))
    print(emit(record, args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
