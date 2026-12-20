#!/usr/bin/env python3
"""Check the licence headers of the core (D-1023).

Every Python file of ``mia_kokoro/`` is MPL-2.0 and starts with the header
below (after an optional shebang or coding line); the folder holds the MPL-2.0
text as ``LICENSE``; no Python file outside the package carries the MPL
identifier, because a file never mixes both licences. ``--fix`` adds a missing
header to the package files.

Usage: python3 tools/check_licence_headers.py [--fix] [ROOT]
Exit 0: everything in order; 1: a finding.
"""
import pathlib
import sys

PACKAGE = "mia_kokoro"
SPDX = "# SPDX-License-Identifier: MPL-2.0"
HEADER = (
    SPDX + "\n"
    "# This Source Code Form is subject to the terms of the Mozilla Public License,\n"
    "# v. 2.0. If a copy of the MPL was not distributed with this file, You can\n"
    "# obtain one at https://mozilla.org/MPL/2.0/.\n"
)
SKIPPED = {".git", ".claude", "__pycache__", "node_modules"}


def _split_prologue(text: str) -> tuple[str, str]:
    """Return (shebang and coding lines, the rest)."""
    lines = text.splitlines(keepends=True)
    index = 0
    while index < len(lines) and (
        lines[index].startswith("#!") or lines[index].startswith("# -*-")
    ):
        index += 1
    return "".join(lines[:index]), "".join(lines[index:])


def has_header(text: str) -> bool:
    """Tell whether the text carries the header after its prologue."""
    return _split_prologue(text)[1].startswith(HEADER)


def add_header(text: str) -> str:
    """Return the text with the header after its prologue."""
    prologue, rest = _split_prologue(text)
    return prologue + HEADER + rest


def package_files(root: pathlib.Path) -> list[pathlib.Path]:
    """All Python files of the package."""
    return sorted((root / PACKAGE).rglob("*.py"))


def outside_files(root: pathlib.Path) -> list[pathlib.Path]:
    """Python files outside the package that carry the MPL identifier."""
    found = []
    for path in sorted(root.rglob("*.py")):
        parts = set(path.relative_to(root).parts)
        if parts & SKIPPED or PACKAGE in parts:
            continue
        if path.name == pathlib.Path(__file__).name:
            continue
        if SPDX in path.read_text(encoding="utf-8", errors="replace"):
            found.append(path)
    return found


def check(root: pathlib.Path, fix: bool = False) -> list[str]:
    """Return the findings (empty when all is in order)."""
    findings = []
    licence = root / PACKAGE / "LICENSE"
    if not licence.is_file() or not licence.read_text(encoding="utf-8").startswith(
        "Mozilla Public License Version 2.0"
    ):
        findings.append(f"{PACKAGE}/LICENSE is missing or not the MPL-2.0 text")
    for path in package_files(root):
        text = path.read_text(encoding="utf-8")
        if has_header(text):
            continue
        if fix:
            path.write_text(add_header(text), encoding="utf-8")
        else:
            findings.append(f"{path.relative_to(root)}: no MPL-2.0 header")
    findings += [
        f"{path.relative_to(root)}: carries the MPL-2.0 identifier outside "
        f"{PACKAGE}/" for path in outside_files(root)
    ]
    return findings


def main(argv: list[str]) -> int:
    """Command line entry."""
    args = [a for a in argv if not a.startswith("--")]
    root = pathlib.Path(args[0] if args else ".").resolve()
    findings = check(root, fix="--fix" in argv)
    for finding in findings:
        print(finding)
    print("licence headers: " + ("findings" if findings else "ok"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
