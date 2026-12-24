#!/usr/bin/env python3
"""Check a repository's README against docs/readme-style.md.

Usage: check_readme.py [README]   (default: README.md in the current directory)

The directory of the README is taken as the repository root. Everything is
checked offline. Prints one line per problem and exits with 1 if there is any.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import NamedTuple

BADGES = ["Tests", "License", "Release", "GHCR", "Docker Hub", "HACS"]
# Standard sections in their order. Sections in one group are alternatives.
SECTIONS = [
    ("Features",),
    ("Requirements",),
    ("Quick start", "Installation"),
    ("Configuration", "Documentation"),
    ("Contributing",),
    ("Credits",),
    ("License",),
]
REQUIRED = ["Contributing", "License"]
RENAME = {
    "what you get": "Features",
    "what this does": "Features",
    "prerequisites": "Requirements",
    "what you need": "Requirements",
    "usage": "Quick start",
    "getting started": "Quick start",
    "setup": "Installation",
    "docs": "Documentation",
    "further reading": "Documentation",
    "development": "Contributing",
    "licence": "License",
}
CONTENTS = {"contents", "table of contents", "toc"}
FOOTER = "Built with [Claude Code](https://claude.com/claude-code)"
DOCKER_HUB_LIMIT = 25_000
TEST_WORKFLOWS = ("test", "ci", "validate")


class Problem(NamedTuple):
    line: int
    text: str


def mask_code(text: str) -> str:
    """Blank out code blocks and inline code, keeping every line number."""

    def blank(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    text = re.sub(
        r"^( *)(`{3,}|~{3,}).*?^ *\2[^\n]*$", blank, text, flags=re.S | re.M
    )
    return re.sub(r"(`+)(?!`)[^\n]+?(?<!`)\1(?!`)", blank, text)


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading."""
    heading = re.sub(r"<[^>]+>", "", heading)
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


def anchors(path: Path) -> set[str]:
    raw = path.read_text(encoding="utf-8").splitlines()
    masked = mask_code("\n".join(raw)).splitlines()
    found: set[str] = set()
    for line, visible in zip(raw, masked):
        if match := re.match(r"#{1,6} +(.*)", line):
            if visible.startswith("#"):
                name = base = slug(match[1])
                count = 0
                while name in found:
                    count += 1
                    name = f"{base}-{count}"
                found.add(name)
        found.update(re.findall(r'<a (?:id|name)="([^"]+)"', visible))
    return found


def repo_name(root: Path) -> str:
    return os.environ.get("GITHUB_REPOSITORY", "").rpartition("/")[2] or root.name


def check(readme: Path) -> list[Problem]:
    text = readme.read_text(encoding="utf-8")
    body = mask_code(text)
    root = readme.resolve().parent
    problems: list[Problem] = []

    def line_at(position: int) -> int:
        return text.count("\n", 0, position) + 1

    def report(position: int, message: str) -> None:
        problems.append(Problem(line_at(position), message))

    # --- Title, badges and opening sentence ---
    title = re.match(r"\s*(?:# +([^\n]+)\n|<h1>(.*?)</h1>\s*\n)", text, re.S)
    if title is None:
        report(0, "Start with the project's name as the title (# Name or <h1>).")
    else:
        name = re.sub(r"<[^>]+>", "", title[1] or title[2]).strip()
        if "-" in name and name == repo_name(root):
            report(0, f'Use a readable name as the title, not the repository name "{name}".')

        after = title.end()
        paragraphs = [
            (after + m.start(), m[0]) for m in re.finditer(r"\S.*?(?=\n\s*\n|\Z)", text[after:], re.S)
        ]
        badges: list[str] = []
        if paragraphs and paragraphs[0][1].startswith("[!["):
            position, block = paragraphs.pop(0)
            for label in re.findall(r"\[!\[([^\]]*)\]", block):
                badges.append(label.partition(":")[0])
            unknown = [b for b in badges if b not in BADGES]
            if unknown:
                report(position, f"Unknown badge: {', '.join(unknown)}. Allowed: {', '.join(BADGES)}.")
            known = [b for b in badges if b in BADGES]
            if known != sorted(known, key=BADGES.index):
                report(position, f"Order the badges like this: {', '.join(BADGES)}.")
            for match in re.finditer(r"\]\((https?://[^)]+)\)\]", block):
                if not match[1].startswith("https://img.shields.io/"):
                    report(position + match.start(), "Use shields.io for the badges.")
                elif "style=" in match[1]:
                    report(position + match.start(), "Use the default badge style (no style= parameter).")
        for badge in expected_badges(root):
            if badge not in badges:
                report(after, f'The "{badge}" badge is missing below the title.')

        if not paragraphs or not re.match(r"\*\*[^*].*?[.!?]\*\*", paragraphs[0][1], re.S):
            report(
                paragraphs[0][0] if paragraphs else after,
                "Open with one bold sentence on what the project is good for (**... .**).",
            )

    # --- Sections ---
    headings = [(m.start(), m[1].strip()) for m in re.finditer(r"^## +(.+)$", body, re.M)]
    group = {name: i for i, names in enumerate(SECTIONS) for name in names}
    standard = {name.lower(): name for name in group}
    last, last_name = -1, ""
    for position, heading in headings:
        lower = heading.lower()
        if lower in CONTENTS:
            report(position, "Remove the contents list, GitHub generates one.")
        elif lower in RENAME:
            report(position, f'Call this section "{RENAME[lower]}" instead of "{heading}".')
        elif lower in standard and heading != standard[lower]:
            report(position, f'Write "{standard[lower]}" instead of "{heading}".')
        elif heading in group:
            if group[heading] < last:
                report(position, f'"{heading}" belongs before "{last_name}".')
            last, last_name = max((last, last_name), (group[heading], heading))
        elif last >= group["Contributing"]:
            report(position, f'Move "{heading}" before "Contributing".')
    names = [heading for _, heading in headings]
    for required in REQUIRED:
        if required not in names:
            report(len(text), f'The "{required}" section is missing.')

    # --- Footer: only link reference definitions may follow it ---
    end = re.sub(r"(?:^\[[^\]]+\]: \S+[^\n]*\n?|^\s*\n)+\Z", "", text, flags=re.M).rstrip()
    if not end.endswith(f"\n---\n\n{FOOTER}"):
        report(len(end), f'End with a line ("---") and "{FOOTER}".')

    # --- Links and images ---
    repository = re.escape(repo_name(root))
    own = re.compile(
        r"https://(?:github\.com/anym001/%s/blob|raw\.githubusercontent\.com/anym001/%s)"
        r"/(?:HEAD|main)/([^#?]*)(?:#(.*))?$" % (repository, repository)
    )
    mirrored = is_mirrored(root)
    if mirrored and len(text) > DOCKER_HUB_LIMIT:
        report(0, f"Docker Hub cuts the README off after {DOCKER_HUB_LIMIT} characters, this one has {len(text)}.")
    for match in re.finditer(
        r'\]\(<?([^)\s>]+)>?(?:\s+"[^"]*")?\)|(?:src|href|srcset)="([^"\s]+)|^\[[^\]]+\]: +(\S+)', body, re.M
    ):
        link = match[1] or match[2] or match[3]
        if found := own.match(link):
            target, anchor = found[1], found[2]
        elif re.match(r"[a-z][a-z0-9+.-]*:|//", link, re.I):
            continue
        else:
            target, _, anchor = link.partition("#")
            if target and mirrored:
                report(match.start(), f'Use an absolute URL, relative links break on Docker Hub: "{link}".')
            if target.startswith("../../"):
                continue  # GitHub pages of the repository, such as ../../releases
        path = root / target if target else readme
        if not path.exists():
            report(match.start(), f'The link target does not exist: "{link}".')
        elif anchor and path.suffix == ".md" and anchor not in anchors(path):
            report(match.start(), f'The section does not exist: "{link}".')
    return sorted(problems)


def is_mirrored(root: Path) -> bool:
    return (root / ".github/workflows/dockerhub-readme.yml").exists()


def expected_badges(root: Path) -> list[str]:
    """Badges the files in the repository call for."""
    expected = []
    if any((root / f".github/workflows/{name}.yml").exists() for name in TEST_WORKFLOWS):
        expected.append("Tests")
    if (root / "LICENSE").exists():
        expected.append("License")
    if is_mirrored(root):
        expected += ["GHCR", "Docker Hub"]
    return expected


def main() -> int:
    readme = Path(sys.argv[1] if len(sys.argv) > 1 else "README.md")
    if not readme.is_file():
        print(f"{readme} not found", file=sys.stderr)
        return 2
    problems = check(readme)
    for line, message in problems:
        if os.environ.get("GITHUB_ACTIONS") == "true":
            escaped = message.replace("%", "%25").replace("\n", "%0A")
            print(f"::error file={readme},line={line}::{escaped}")
        else:
            print(f"{readme}:{line}: {message}")
    if problems:
        print("Rules: https://github.com/anym001/.github/blob/HEAD/docs/readme-style.md")
        return 1
    print(f"{readme}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
