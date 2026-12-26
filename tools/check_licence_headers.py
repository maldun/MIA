#!/usr/bin/env python3
"""Check the licence headers of the core (D-1023).

Every Python file of the core, the installed package ``mia_kokoro`` (or the
folder ``--core`` names, such as a clone of MIA-Kokoro), is MPL-2.0 and starts
with the header below (after an optional shebang or coding line); the core
holds the MPL-2.0 text as ``LICENSE``; no Python file of MIA carries the MPL
identifier, because a file never mixes both licences. ``--fix`` adds a missing
header to the files of the folder ``--core`` names, never to an installed one.

Usage: python3 tools/check_licence_headers.py [--core DIR [--fix]] [ROOT]
Exit 0: everything in order; 1: a finding; 2: wrong call.
"""
import argparse
import importlib.metadata
import importlib.util
import pathlib
import sys

PACKAGE = "mia_kokoro"
DISTRIBUTION = "mia-kokoro"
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


def core_dir() -> pathlib.Path | None:
    """The folder of the package where Python imports it from, or None."""
    spec = importlib.util.find_spec(PACKAGE)
    return pathlib.Path(spec.origin).parent if spec and spec.origin else None


def licence_text(core: pathlib.Path) -> str:
    """LICENSE of the folder, else of the installed distribution."""
    if (core / "LICENSE").is_file():
        return (core / "LICENSE").read_text(encoding="utf-8")
    if core != core_dir():
        return ""
    try:
        dist = importlib.metadata.distribution(DISTRIBUTION)
    except importlib.metadata.PackageNotFoundError:
        return ""
    return dist.read_text("licenses/LICENSE") or ""


def outside_files(root: pathlib.Path, core: pathlib.Path) -> list[pathlib.Path]:
    """Python files of MIA that carry the MPL identifier."""
    found = []
    for path in sorted(root.rglob("*.py")):
        if set(path.relative_to(root).parts) & SKIPPED or path.is_relative_to(core):
            continue
        if path.name == pathlib.Path(__file__).name:
            continue
        if SPDX in path.read_text(encoding="utf-8", errors="replace"):
            found.append(path)
    return found


def check(
    root: pathlib.Path, core: pathlib.Path | None = None, fix: bool = False
) -> list[str]:
    """Return the findings (empty when all is in order)."""
    core = core or core_dir()
    if core is None:
        return [f"the core {PACKAGE} is not installed"]
    findings = []
    if not licence_text(core).startswith("Mozilla Public License Version 2.0"):
        findings.append(f"{PACKAGE}/LICENSE is missing or not the MPL-2.0 text")
    for path in sorted(core.rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        if has_header(text):
            continue
        if fix:
            path.write_text(add_header(text), encoding="utf-8")
        else:
            findings.append(f"{path.relative_to(core)}: no MPL-2.0 header")
    findings += [
        f"{path.relative_to(root)}: carries the MPL-2.0 identifier outside "
        f"{PACKAGE}/" for path in outside_files(root, core)
    ]
    return findings


def main(argv: list[str]) -> int:
    """Command line entry."""
    parser = argparse.ArgumentParser(description="check the licence headers")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--core", help="folder of the core (default: the installed one)")
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args(argv)
    if args.fix and not args.core:
        print("--fix needs --core: an installed package is not edited")
        return 2
    core = pathlib.Path(args.core).resolve() if args.core else None
    findings = check(pathlib.Path(args.root).resolve(), core, fix=args.fix)
    for finding in findings:
        print(finding)
    print("licence headers: " + ("findings" if findings else "ok"))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
