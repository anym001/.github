"""Tests for the README check. Each rule is broken once and has to be reported."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "actions/readme-check"))

import check_readme  # noqa: E402

TEMPLATE = (ROOT / "templates/README.md").read_text(encoding="utf-8")
FILES = [
    ".github/workflows/test.yml",
    ".github/workflows/dockerhub-readme.yml",
    "LICENSE",
    "CONTRIBUTING.md",
    "SECURITY.md",
]


class CheckTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        environment = mock.patch.dict("os.environ", {"GITHUB_REPOSITORY": "anym001/some-tool"})
        environment.start()
        self.addCleanup(environment.stop)
        for name in FILES:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        self.good = (
            TEMPLATE.replace("PROJECT", "Some Tool").replace("REPO", "some-tool").replace("YEAR", "2026")
        )

    def problems(self, text):
        readme = self.root / "README.md"
        readme.write_text(text, encoding="utf-8")
        return check_readme.check(readme)

    def assert_ok(self, text):
        self.assertEqual([], self.problems(text))

    def assert_reported(self, old, new, message, line=None):
        self.assertEqual(1, self.good.count(old), f"{old!r} has to occur exactly once")
        text = self.good.replace(old, new)
        found = self.problems(text)
        self.assertEqual(1, len(found), found)
        self.assertIn(message, found[0].text)
        if line is not None:
            self.assertEqual(line, found[0].line)

    def without_docker_hub(self):
        (self.root / ".github/workflows/dockerhub-readme.yml").unlink()

    def test_template_passes(self):
        self.assert_ok(self.good)

    def test_title(self):
        self.assert_reported("# Some Tool\n", "", "Start with the project's name")
        self.assert_reported("# Some Tool\n", "# some-tool\n", "not the repository name", 1)
        self.assert_ok(self.good.replace("# Some Tool\n", '<h1>\n  <img src="https://x.y/i.png">\n  Some Tool\n</h1>\n'))

    def test_badges(self):
        lines = self.good.splitlines(keepends=True)
        self.assert_reported(lines[2], "", '"Tests" badge is missing')
        self.assert_reported(lines[3], "", '"License" badge is missing')
        self.assert_reported(lines[6], "", '"Docker Hub" badge is missing')
        self.assert_reported(lines[2] + lines[3], lines[3] + lines[2], "Order the badges")
        self.assert_reported("?label=Release", "?label=Release&style=for-the-badge", "default badge style", 5)
        self.assert_reported("[![Release]", "[![Activity]", "Unknown badge: Activity")

    def test_badges_follow_the_repository(self):
        for name in FILES[:3]:
            (self.root / name).unlink()
        lines = self.good.splitlines(keepends=True)
        text = "".join(lines[:2] + lines[8:]).replace("/LICENSE)", "/README.md)")
        self.assert_ok(text)

    def test_opening(self):
        self.assert_reported("**One sentence on what the project is good for.**", "A tool.", "one bold sentence")

    def test_sections(self):
        self.assert_reported("## Features", "## What you get", 'Call this section "Features"')
        self.assert_reported("## Quick start", "## Quick Start", 'Write "Quick start"')
        self.assert_reported("## Features\n", "## Contents\n\n## Features\n", "Remove the contents list")
        self.assert_reported("## License\n", "## Imprint\n\n## License\n", 'Move "Imprint"')
        self.assert_reported("## Contributing\n", "", '"Contributing" section is missing')
        self.assert_reported("## Features\n", "## Requirements\n\n## Features\n", '"Features" belongs before')

    def test_own_sections_and_installation_are_allowed(self):
        self.assert_ok(self.good.replace("## Quick start", "## Installation"))
        self.assert_ok(self.good.replace("## Contributing\n", "## Known limitations\n\n## Contributing\n"))

    def test_headings_in_code_are_ignored(self):
        self.assert_ok(self.good.replace("```bash\n", "```bash\n## Usage\n"))

    def test_footer(self):
        self.assert_reported("claude.com/claude-code", "claude.ai/code", "End with a line")
        self.assert_ok(self.good + "\n[label]: https://example.com\n")

    def test_links(self):
        self.assert_reported("anym001/.github/blob/HEAD/SECURITY.md", "anym001/some-tool/blob/HEAD/MISSING.md", "does not exist")
        self.assert_reported("- A machine", "- [A](#nowhere) machine", "section does not exist")
        self.assert_ok(self.good.replace("- A machine", "- [A](#quick-start) machine"))

    def test_own_community_files(self):
        self.assert_ok(self.good.replace("anym001/.github/blob", "anym001/some-tool/blob"))

    def test_relative_links(self):
        link = "https://github.com/anym001/.github/blob/HEAD/SECURITY.md"
        self.assert_reported(link, "SECURITY.md", "relative links break on Docker Hub")
        self.without_docker_hub()
        self.assert_ok(self.good.replace(link, "SECURITY.md"))
        self.assert_ok(self.good.replace(link, "../../security"))

    def test_docker_hub_limit(self):
        long = self.good.replace("## Contributing\n", "word " * 5000 + "\n\n## Contributing\n")
        self.assertIn("cuts the README off", self.problems(long)[0].text)
        self.without_docker_hub()
        self.assert_ok(long)


if __name__ == "__main__":
    unittest.main()
