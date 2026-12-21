"""A-344 (G-V4.CTXQUALITY): the skill review_core_term in the oracle checks. Dry run by default; `--do --approved-by "<name>"` writes.
Each change replaces one exact text that must occur once; nothing is written unless every change applies."""
import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
H = "tests/helpers/rules_graphs.py"


def changes():
    return [
        (H, "SKILL_COUNT = 17\n", "SKILL_COUNT = 18      # A-344: review_core_term.md\n"),
        (H, '# G-V4.BUILDER adds context_build.md (A-300) and context_build_full.md (A-310, D-947: one skill file per profile); a later skill is added here by an amendment of its own.\n'
            'ADDED_SINCE_ORACLE = ("context_build.md", "context_build_full.md")\n',
            '# G-V4.BUILDER adds context_build.md (A-300) and context_build_full.md (A-310, D-947: one skill file per profile); a later skill is added here by an amendment of its own.\n'
            '# G-V4.CTXQUALITY adds review_core_term.md (A-344, REQ-CTQ-054: the second look at the core term).\n'
            'ADDED_SINCE_ORACLE = ("context_build.md", "context_build_full.md", "review_core_term.md")\n'),
    ]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--do", action="store_true")
    a.add_argument("--approved-by")
    args = a.parse_args()
    if args.do and not args.approved_by:
        sys.exit("--do needs --approved-by")
    texts, problems = {}, []
    for path, old, new in changes():
        t = texts.setdefault(path, (ROOT / path).read_text(encoding="utf-8"))
        n = t.count(old)
        if n != 1:
            problems.append("%s: found %d times: %r" % (path, n, old[:70]))
            continue
        texts[path] = t.replace(old, new)
    for p in problems:
        print("PROBLEM", p)
    if problems:
        sys.exit(1)
    for path, old, new in changes():
        print("ok  %-35s %s" % (path, new.splitlines()[0][:70]))
    if not args.do:
        print("dry run: nothing written. Install: --do --approved-by \"<name>\"")
        return
    for path, t in texts.items():
        (ROOT / path).write_text(t, encoding="utf-8")
    log = ROOT / "specs/mia/amendments/A-344/installed.txt"
    log.write_text("A-344 installed %s, approved by %s\n" % (datetime.date.today().isoformat(), args.approved_by), encoding="utf-8")
    print("written; commit with: git add %s && git commit -m \"plan: amend A-344, review_core_term in the oracle checks\"" % " ".join(sorted(texts) + ["specs/mia/amendments/A-344/installed.txt"]))


if __name__ == "__main__":
    main()
