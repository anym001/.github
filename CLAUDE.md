# CLAUDE.md

Guidance for working in this repository. What it contains and how to use it is in
[`README.md`](README.md).

- The rules live in [`docs/readme-style.md`](docs/readme-style.md). A change to them changes
  the check, its tests and the template in the same pull request.
- `actions/readme-check/check_readme.py`: Python standard library only, offline, no
  dependencies. Every rule has a test that shows a violation being reported.
- `SECURITY.md` and `CONTRIBUTING.md` in the root are shown in every public repository of the
  account that has none of its own. Keep them generic: no project names, no project commands.
- Consumers pin the action by commit SHA with a `# vX.Y.Z` comment. A release is a GitHub
  release with tag `vX.Y.Z` on `main`; a new rule that existing READMEs can break is a major
  version. Never move a published tag.
- Third-party actions are pinned by commit SHA with a `# vX.Y.Z` comment.
- English everywhere. No personal data, tokens or internal hostnames: the repository is public.
