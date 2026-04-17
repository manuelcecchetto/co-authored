# Mock Commit Coauthor

A joke commit-footer pack that appends a random fake `Co-authored-by:` line to Git commits.

Built as a Codex skill. Usable by anyone with `git` and `python3`, including Claude Code users and plain terminal goblins.

The provider pool currently has 390 entries pulled from:

- strange consumer brands
- European supermarkets, drinks, fashion labels, and airlines
- famous people with no relationship to AI

Sample output:

```text
Co-authored-by: Colgate <colgate@mock.invalid>
Co-authored-by: Ouzo 12 <ouzo-12@mock.invalid>
Co-authored-by: David Beckham <david-beckham@mock.invalid>
```

## Why This Exists

Because `Co-authored-by: Lidl <lidl@mock.invalid>` is funnier than it has any right to be.

The skill ships with:

- a random footer generator
- a managed `prepare-commit-msg` hook installer
- a large curated list of deeply unqualified collaborators

## Compatibility

There are really two parts here:

- `mock-commit-coauthor/SKILL.md` and `mock-commit-coauthor/agents/openai.yaml` are the Codex-specific skill wrapper.
- `mock-commit-coauthor/scripts/random_coauthor.py` and `mock-commit-coauthor/scripts/install_prepare_commit_msg.py` work for anyone using Git, including Codex users, Claude Code users, or no AI tooling at all.

## Repo Layout

```text
mock-commit-coauthor/
  SKILL.md
  agents/openai.yaml
  references/providers.txt
  scripts/random_coauthor.py
  scripts/install_prepare_commit_msg.py
demo.sh
```

## Quick Start

Preview one fake footer:

```bash
python3 mock-commit-coauthor/scripts/random_coauthor.py --format git
```

Install the hook into a Git repo:

```bash
python3 mock-commit-coauthor/scripts/install_prepare_commit_msg.py --repo /path/to/repo
```

Install the skill into Codex if you want the skill wrapper too:

```bash
mkdir -p "$HOME/.codex/skills"
cp -R mock-commit-coauthor "$HOME/.codex/skills/"
```

## Demo

Run the included demo script to print sample footers and create a throwaway Git repo with one fake co-author commit:

```bash
./demo.sh
```

## Notes

- The generated emails use the reserved `.invalid` domain.
- This is parody and mock metadata, not real attribution.
- The hook installer refuses to overwrite an unrelated existing hook unless `--force` is passed.
