# README style

Every public repository of anym001 has a README with the same structure and wording, so
that people recognise the projects as belonging together. The
[README check](../README.md#readme-check) enforces the rules marked with ✔; the rest needs a
reader.

For a new project, start from the [template](../templates/README.md).

## Order

| # | Part | Rule |
|---|---|---|
| 1 | Title | ✔ The project's name in readable form, not the repository name. With an icon only if the project has its own. |
| 2 | Badges | ✔ See [Badges](#badges). |
| 3 | Opening | ✔ One bold sentence on what the project is good for, then one or two plain sentences on what it is. |
| 4 | Screenshot | Only if there is something to see. |
| 5 | Features | Bullets in the form `- **Name:** what the user gets`. |
| 6 | Requirements | What the reader needs before starting. |
| 7 | Quick start | The shortest way to a running result. Called Installation for plugins and integrations. |
| 8 | Configuration or Documentation | Configuration if it fits into the README, otherwise a table with links to the guides in `docs/`. |
| 9 | Contributing | ✔ Required. |
| 10 | Credits | Only if the project builds on someone else's work. |
| 11 | License | ✔ Required. |
| 12 | Footer | ✔ `---`, then `Built with [Claude Code](https://claude.com/claude-code)`. |

- ✔ Leave out standard sections that don't apply, but keep their names and order.
- ✔ Sections of the project's own go anywhere before Contributing.
- ✔ No contents list, GitHub generates one.
- Headings are in sentence case.

## Badges

✔ In this order, on one line, and only those that apply:

| Badge | When |
|---|---|
| Tests | There is a `test.yml`, `ci.yml` or `validate.yml` workflow |
| License | There is a `LICENSE` file |
| Release | The project has releases |
| GHCR, Docker Hub | The project publishes a Docker image |
| HACS | The project is in the HACS store |

✔ They come from shields.io in the default (small) style, without `style=`.

## Closing sections

Use this wording and adapt the names:

```markdown
## Contributing

Bug reports and pull requests are welcome. Start with
[CONTRIBUTING.md](https://github.com/anym001/.github/blob/HEAD/CONTRIBUTING.md).
Please report security issues privately, as described in
[SECURITY.md](https://github.com/anym001/.github/blob/HEAD/SECURITY.md).
```

The links lead to the shared files. A repository has its own `CONTRIBUTING.md` or
`SECURITY.md` only if it needs rules that the shared one doesn't cover; the links then lead to
its own file.

| License | Text |
|---|---|
| MIT | `[MIT](LICENSE). You may use, change and share PROJECT.` |
| AGPL-3.0 | `[AGPL-3.0](LICENSE). You may use, change and share PROJECT. If you offer a modified version as a network service, you must publish its source code.` |
| GPL-3.0 | `[GPL-3.0](LICENSE). You may use, change and share PROJECT. If you pass on a modified version, you must publish its source code under the same license.` |

After it comes a line with `Copyright (C) YEAR anym001`. If the project packages someone
else's software, say so and name its license.

## Writing

- English, in plain words. Say what the reader gets out of it before explaining how it works.
- The README is for users. Development setup belongs in `CONTRIBUTING.md`, design decisions
  in `docs/`.
- Keep it short. Move reference material to `docs/` once the README gets long.
- Platform-neutral: no NAS or server system is singled out, unless the project is made for it.
- Only state what is true today, and check it against the code.
- Screenshots show demo data, never real personal data.

## Links

- ✔ Links to files in the repository and to sections must work.
- ✔ If the README is mirrored to Docker Hub (there is a `dockerhub-readme.yml` workflow), all
  links and images are absolute URLs (`https://github.com/anym001/REPO/blob/HEAD/…`,
  `https://raw.githubusercontent.com/anym001/REPO/HEAD/…`) and the README has at most 25,000
  characters.
