"""Tests of tools/check_licence_headers.py and of the licence state (D-1023).

Requirements: D-1023 (the core is MPL-2.0 per file, MIA is GPL-3.0-or-later).
"""
import importlib.util
import pathlib
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "check_licence_headers", REPO / "tools" / "check_licence_headers.py"
)
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

MPL_TITLE = "Mozilla Public License Version 2.0\n"


def make_tree(root: pathlib.Path, files: dict[str, str]) -> None:
    """Write the files below root."""
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class TheCheck(unittest.TestCase):
    """The tool finds what is missing and fixes only the package."""

    def test_a_clean_tree_has_no_findings(self):
        """Example: a package file with the header and the licence text."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            make_tree(root, {
                "mia_kokoro/LICENSE": MPL_TITLE,
                "mia_kokoro/a.py": tool.HEADER + '"""a"""\n',
                "mia.py": '"""MIA"""\n',
            })
            self.assertEqual(tool.check(root), [])

    def test_a_missing_header_is_found_and_fixed_after_the_prologue(self):
        """Example: a shebang stays first, the header follows."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            make_tree(root, {
                "mia_kokoro/LICENSE": MPL_TITLE,
                "mia_kokoro/a.py": '#!/usr/bin/env python3\n"""a"""\n',
            })
            self.assertEqual(len(tool.check(root)), 1)
            self.assertEqual(tool.check(root, fix=True), [])
            text = (root / "mia_kokoro/a.py").read_text()
            self.assertTrue(text.startswith("#!/usr/bin/env python3\n" + tool.SPDX))
            self.assertTrue(text.endswith('"""a"""\n'))
            self.assertEqual(tool.check(root), [])

    def test_a_missing_licence_text_is_found(self):
        """Example: no LICENSE in the package folder."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            make_tree(root, {"mia_kokoro/a.py": tool.HEADER})
            self.assertEqual(len(tool.check(root)), 1)

    def test_a_file_outside_the_package_may_not_carry_the_identifier(self):
        """Example: a root module with the MPL line is a mixed file."""
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            make_tree(root, {
                "mia_kokoro/LICENSE": MPL_TITLE,
                "mia_kokoro/a.py": tool.HEADER,
                "web_app.py": tool.HEADER,
            })
            findings = tool.check(root, fix=True)
            self.assertEqual(len(findings), 1)
            self.assertIn("web_app.py", findings[0])


class TheRepository(unittest.TestCase):
    """The checkout itself follows the decision."""

    def test_the_core_carries_the_headers_and_the_licence_text(self):
        """Example: every file of mia_kokoro/ starts with the header."""
        self.assertEqual(tool.check(REPO), [])


if __name__ == "__main__":
    unittest.main()
