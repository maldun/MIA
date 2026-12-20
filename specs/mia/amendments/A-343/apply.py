"""A-343 (G-V4.CTXQUALITY): REVIEWCTX checks after S1a. Dry run by default; `--do --approved-by "<name>"` writes.
Each change replaces one exact text that must occur once; nothing is written unless every change applies."""
import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
G = "specs/mia/goals/G-V4.REVIEWCTX/"
FX = "tests/helpers/reviewctx_fixtures.py"
RT = "tests/acceptance/test_reviewctx_routes.py"

BRANCH_TEST = '''    @mark.req("REQ-RCX-029")
    def test_the_branch_changes_no_program_file(self):
        """TC-RCX-013: no Python, JavaScript, shell or style file outside tests/, tools/, eval/ and specs/ differs from the merge base with goal/v4.
        Example: the branch with only library data, skill files and specs -> the script exits 0."""
        # Given this branch
        # When the script lists its changes against the merge base
        done = self.script()
        # Then it finds no product file
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

'''


def changes():
    return [
        (FX, '"review_keywords": "review.keywords@2", "research": "research.escalate@1"}\n',
             '"review_keywords": "review.keywords@2", "research": "research.escalate@1"}\n'
             '# A-343: the "new" side of TC-RCX-012 where a later goal changed the prompt again; REVIEWCTX\'s own version\n'
             'CURRENT = {"review_keywords": "review.keywords@3"}\n'),
        (RT, "first = fx.run_consumer(core, name, fx.Q_OPT)\n", "first = fx.run_consumer(core, name, fx.Q_OPT, pipeline=fx.CURRENT.get(name))\n"),
        (RT, BRANCH_TEST, ""),
        (G + "test-spec.md", "- And: the two prompts differ only by the two graph paragraphs\n",
             "- And: the two prompts differ only by the two graph paragraphs\n"
             "- Note: A-343 (2026-12-20): review_keywords runs as \"new\" on review.keywords@3, REVIEWCTX's version (G-V4.CTXQUALITY added a core-term line in @4)\n"),
        (G + "test-spec.md", "- And: the same script on a copy where one Python file of the product is changed exits non-zero (the check can fail)\n",
             "- And: the same script on a copy where one Python file of the product is changed exits non-zero (the check can fail)\n"
             "- Note: A-343 (2026-12-20): the branch part (Given to Then) is retired: it held for REVIEWCTX's branch, which is merged and was verified with it; the And part stays as the test\n"),
        (G + "requirements.md", "- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13\n\n### REQ-RCX-030",
             "- History: G-V4.REVIEWCTX Plan step 1b, 2026-12-13, new; Approved in batch in Emacs on 2026-12-13; A-343 (2026-12-20): met and verified on REVIEWCTX's branch, the branch check retired after the merge\n\n### REQ-RCX-030"),
        (G + "test-requirements.md", "and shall exit non-zero there, and zero on the branch.",
             "and shall exit non-zero there, and zero on the branch (the branch part retired by A-343 after the merge)."),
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
        print("ok  %-55s %s" % (path, (new or "(removed) " + old).splitlines()[0][:70]))
    if not args.do:
        print("dry run: nothing written. Install: --do --approved-by \"<name>\"")
        return
    for path, t in texts.items():
        (ROOT / path).write_text(t, encoding="utf-8")
    log = ROOT / "specs/mia/amendments/A-343/installed.txt"
    log.write_text("A-343 installed %s, approved by %s\n" % (datetime.date.today().isoformat(), args.approved_by), encoding="utf-8")
    print("written; commit with: git add %s && git commit -m \"plan: amend A-343, REVIEWCTX checks after S1a\"" % " ".join(sorted(set(texts)) + ["specs/mia/amendments/A-343/installed.txt"]))


if __name__ == "__main__":
    main()
