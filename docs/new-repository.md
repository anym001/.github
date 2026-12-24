# New repository

What to do once for every new public repository. Everything here is for the maintainer.

## Files

- [ ] `README.md` from the [template](../templates/README.md)
- [ ] `LICENSE`
- [ ] `.github/workflows/readme.yml` with the [README check](../README.md#readme-check)
- [ ] `.github/dependabot.yml`, at least for `github-actions`
- [ ] `CLAUDE.md` or `AGENTS.md` with the project's own rules and the line on the README style
- [ ] `CONTRIBUTING.md` or `SECURITY.md` only if the [shared](../CONTRIBUTING.md)
      [ones](../SECURITY.md) don't cover the project

## Settings

- [ ] **About:** description, website and topics
- [ ] **Security:** turn on private vulnerability reporting, the shared security policy relies on
      it:

  ```bash
  gh api -X PUT repos/anym001/REPO/private-vulnerability-reporting
  ```

- [ ] **General → Pull Requests:** "Allow auto-merge" and "Automatically delete head branches"

## Branch protection

**Settings → Rules → Rulesets → New branch ruleset**

| Setting | Value |
|---|---|
| Name | `protected-branches` |
| Enforcement status | Active |
| Bypass list | empty; in an emergency, set the ruleset to Disabled for a moment |
| Target branches | the default branch, and `dev` if there is one |

Turn on these rules:

- [ ] Restrict deletions
- [ ] Block force pushes
- [ ] Require a pull request before merging, with **0** required approvals. You can't approve
      your own pull requests, so a higher number would lock out a sole maintainer.
- [ ] Require status checks to pass, and branches to be up to date

For the status checks, open a pull request first and select the names it shows. Names of the
form `tests / …` come from workflows that call another one. If they don't appear on pull
requests, requiring them blocks every merge.
