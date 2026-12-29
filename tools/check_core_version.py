"""Is the version of the core that MIA names one that somebody decided on? (G-V4.KOKORO.REPO, D-1037; REQ-KOK-050, REQ-KOK-051)

`requirements.txt` names the core by the source archive of one commit of MIA-Kokoro. `specs/mia/core-version.md` holds one row
`| <commit> | <D-nnnn> | <date> |` per version MIA moved to, and `specs/mia/review-log.md` records that decision. Stage check `core-version`:

    python3 -I tools/check_core_version.py [--root DIR]

Exit 0: the named commit has its record; 1: it has not, or the file does not name exactly one commit. Standard library only, no network.
"""
import argparse
import os
import re
import sys

PIN = re.compile(r"^mia-kokoro *@ *https://github\.com/maldun/MIA-Kokoro/archive/([0-9a-f]{40})\.tar\.gz[ \t]*$", re.M)
REQUIREMENTS = "requirements.txt"
RECORD = os.path.join("specs", "mia", "core-version.md")
LOG = os.path.join("specs", "mia", "review-log.md")


def read(root: str, name: str) -> str:
    """The text of a file below the root; a missing file reads as empty, so it is reported as a finding and not as a crash."""
    try:
        with open(os.path.join(root, name), encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        return ""


def finding(root: str) -> str | None:
    """What is wrong with the named version below `root`, or None."""
    pins = PIN.findall(read(root, REQUIREMENTS))
    if len(pins) != 1:
        return "%s names the core by %d commits, not by exactly one: %s" % (REQUIREMENTS, len(pins), ", ".join(pins) or "none")
    commit = pins[0]
    decisions = re.findall(r"^\| *%s *\| *(D-\d+) *\|" % commit, read(root, RECORD), re.M)
    log = read(root, LOG)
    if any(re.search(r"^\| *%s *\|" % decision, log, re.M) for decision in decisions):
        return None
    return "%s names %s, but %s has no row for it with a decision that %s records" % (REQUIREMENTS, commit, RECORD, LOG)


def main(argv: list[str]) -> int:
    """Command line entry."""
    parser = argparse.ArgumentParser(description="check the recorded version of the core")
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    found = finding(parser.parse_args(argv).root)
    print("core version: " + (found or "ok"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
