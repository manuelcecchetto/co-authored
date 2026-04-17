---
name: mock-commit-coauthor
description: Add playful mock co-author footers to Git commits by picking a random entry from a provider list and optionally installing a prepare-commit-msg hook. Use when Codex needs to set up, customize, or troubleshoot a fake "Co-authored-by:" workflow for demos, jokes, mockups, or obviously fictional GitHub commit history.
---

# Mock Commit Coauthor

Use this skill to generate obviously fake co-author footers for Git commits. Default to the bundled provider list, keep the generated emails on the reserved `.invalid` domain, and use the hook installer when the user wants the footer added on every commit automatically.

## Quick Start

- Preview one random footer with `scripts/random_coauthor.py --format git`
- Preview the human-facing joke label with `scripts/random_coauthor.py --format label`
- Install the Git hook with `scripts/install_prepare_commit_msg.py --repo /absolute/path/to/repo`

## Workflow

1. Confirm the target path is a Git repository before touching hooks.
2. Preview the generated footer if the user wants to tune the tone or the provider list first.
3. Edit `references/providers.txt` when the user wants different providers, jokes, or house style.
4. Run `scripts/install_prepare_commit_msg.py --repo /absolute/path/to/repo` to install the `prepare-commit-msg` hook.
5. Test with an empty commit such as `git commit --allow-empty -m "test"` and inspect the final message.

## Customize The Provider Pool

Keep one provider per line in `references/providers.txt`. Ignore blank lines and lines starting with `#`.

Prefer entries that are obviously parody or mock metadata unless the user explicitly wants real names. The generator converts each provider name into:

- A display label: `Co-Authored with: <provider>`
- A GitHub footer: `Co-authored-by: Provider Name <provider-slug@mock.invalid>`

Use `--seed <number>` when deterministic output is useful for tests or screenshots.

## Install Rules

Use `scripts/install_prepare_commit_msg.py` as the default installer. It resolves the Git directory with `git rev-parse --git-dir`, writes a managed hook, and refuses to overwrite an unrelated existing hook unless `--force` is passed.

When `--force` is used and an unmanaged hook already exists, the installer creates a numbered backup next to it before replacing it.

## Resources

- `scripts/random_coauthor.py`: Pick a random provider and emit `git`, `label`, or `json` output.
- `scripts/install_prepare_commit_msg.py`: Install a managed `prepare-commit-msg` hook into a target Git repo.
- `references/providers.txt`: Default pool of providers and joke identities.
