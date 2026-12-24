# Shared GitHub Defaults

[![Tests](https://img.shields.io/github/actions/workflow/status/anym001/.github/ci.yml?label=Tests)](https://github.com/anym001/.github/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**One look and one set of rules for all public repositories of anym001.** This repository
holds the README style with a template and an automatic check, and the default community
files.

## Features

- **[README style](docs/readme-style.md):** structure, badges, wording and links
- **[README template](templates/README.md):** the starting point for a new project
- **[README check](#readme-check):** a GitHub Action that reports deviations from the style
- **[Checklist for a new repository](docs/new-repository.md):** settings, branch protection
  and files
- **Default [SECURITY.md](SECURITY.md) and [CONTRIBUTING.md](CONTRIBUTING.md):** GitHub shows
  them in every public repository that doesn't have its own

## Quick start

For a new repository, work through the [checklist](docs/new-repository.md). To add only the
README style:

1. Copy [`templates/README.md`](templates/README.md) and replace `PROJECT`, `REPO` and `YEAR`.
   Remove badges and sections that don't apply.
2. Add the [README check](#readme-check) as a workflow.
3. If there is a `CLAUDE.md`, add this line, so that Claude Code follows the style too:

   ```markdown
   - **README:** follow the [README style](https://github.com/anym001/.github/blob/HEAD/docs/readme-style.md); CI checks it.
   ```

## README check

Save this as `.github/workflows/readme.yml`, with the current commit SHAs and versions:

```yaml
name: README

on:
  pull_request:

permissions:
  contents: read

jobs:
  readme:
    name: README check
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<sha> # vX.Y.Z
      - uses: anym001/.github/actions/readme-check@<sha> # vX.Y.Z
```

| Input | Default | Purpose |
|---|---|---|
| `readme` | `README.md` | Path to the README. Its directory is taken as the repository root. |

It only needs Python 3, which GitHub's runners have, and makes no network requests. To run it
locally:

```bash
python3 actions/readme-check/check_readme.py ../some-repository/README.md
```

## Contributing

Bug reports and pull requests are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md).
A change to the rules changes [`docs/readme-style.md`](docs/readme-style.md), the check, its
tests and the template together. Run the tests before you open a pull request:

```bash
python3 -m unittest discover -s tests
```

## License

[MIT](LICENSE). You may use, change and share the contents of this repository.

Copyright (C) 2026 anym001

---

Built with [Claude Code](https://claude.com/claude-code)
