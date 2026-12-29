"""A-342 (G-V4.CTXQUALITY, D-1017): shared review steps. Dry run by default; `--do --approved-by "<name>"` writes.
Each change replaces one exact text that must occur once; nothing is written unless every change applies."""
import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
G = "specs/mia/goals/G-V4.CTXQUALITY/"
N23 = "specs/mia/nodes/N-2-backend/nodes/N-2.3-workflow-management/requirements.md"

FR141 = """- FR-141: The system's literature review shall find most of the studies that a careful published review of the same question and period relied on, and bring them to the screening.
  - Outcome: Given a question with a published review and that review's search date, when the system's review runs with the same date, then clearly more of the published review's studies reach the screening than with today's review (about one in ten), and the record names any search limit that acted.
"""
OC15 = """| OC-15 | Given the DevOps questions and the gold review's search date, when the owner runs MIA's review, then many more of the gold review's studies are among the works it screens than today (measure HR-030), the review and the comparison use the same search and reading steps, and a used-up search budget is named in the record | FR-141, FR-128 | S1a |
"""
HR = """### HR-030 – Measure: the review reaches the gold review's studies (FR-141)
- Kind: measure
- Parent: FR-141
- Text: The review's search steps shall bring at least 45 of amaro-2025's 102 included studies within the first 800 ordered works of Q1 to Q4 together, with the cut-off 2022-11-30.
- Rationale: workflow-review section 10: today's review 8 of 102; the new steps 54 (32 on the tuning half, 22 on the check half, which was looked at once). 45 leaves room for OpenAlex changing over time. A guess with a basis; a second gold review (benchmark per graph, section 7) settles it.
- Method: the private gold list `search/gold-amaro-included.json` (SHA-256 332bef21…92b2), the search steps on OpenAlex with the recorded 12B keywords of corpus-2022-11, works matched by DOI or title.
- Metric: matched studies within the first 800 ordered works ≥ 45 of 102.
- Reference: OpenAlex on the day of the run with the owner's key, keywords of corpus-2022-11, MP-light.
- Detail in: REQ-CTQ-034 to REQ-CTQ-041, REQ-CTQ-053.
- Status: Draft
- History: proposed with A-342 (D-1017), 2026-12-20

### HR-031 – One version of each shared review step
- Kind: constraint
- Parent: FR-141, FR-128
- Text: The review workflow and the CTXQUALITY workflows shall use one version of each shared step (search, snowball, order, read).
- Rationale: D-1017: workflows rely on steps; the improved steps are re-used, not copied.
- Detail in: REQ-CTQ-042.
- Status: Draft
- History: proposed with A-342 (D-1017), 2026-12-20

"""
DEP12 = """| DEP-12 | service | OpenAlex API with the owner's free key ($1 a day; a search $0.001, a list $0.0001, a single lookup free) | key in the GNOME keyring (service openalex, user mia) or a secret file with mode 0600 | search, snowball and order steps | without a key about 100 searches a day per IP address; a used-up budget stops OpenAlex requests for the run and the record names it | HR-030 | track the service; prices read from its rate-limit endpoint | the tests of REQ-CTQ-050 to REQ-CTQ-053 with a scripted OpenAlex |
"""

def changes():
    return [
        (G + "top-level-spec.md", "IDs from the shared register: FR-128 to FR-140,", "IDs from the shared register: FR-128 to FR-141 (FR-141 by A-342),"),
        (G + "top-level-spec.md", "- FR-132: The system shall score every proposal", FR141 + "- FR-132: The system shall score every proposal"),
        (G + "goal.md", "- Exit criterion: OC-1 to OC-14, slice by slice (S1, then S2, then S3)", "- Exit criterion: OC-1 to OC-15, slice by slice (S1a, S1, then S2, then S3)"),
        (G + "goal.md", "| FR-140 | in | source fit; S2 |\n", "| FR-140 | in | source fit; S2 |\n| FR-141 | in | the review's search and reading as shared steps; S1a (A-342, D-1017) |\n"),
        (G + "goal.md", "| FR-139, STAB-008, STAB-009 | S3 |\n", "| FR-139, STAB-008, STAB-009 | S3 |\n" + OC15),
        (G + "high-level-spec.md", "## 4. Split proposal", HR + "## 4. Split proposal"),
        (G + "high-level-spec.md", "| DEP-11 | people |", DEP12 + "| DEP-11 | people |"),
        (G + "eval-spec.md", "| about 4 hours | per builder version |", "| about 7 hours (D-1015: 800 abstracts, 100 full texts, 2 h cap per run; A-342) | per builder version |"),
        (N23, "(keywords, search per keyword, collection, screening,", "(keywords, search per keyword with the question's core concept, snowballing from the found works, ordering, collection, screening,"),
        (N23, "- History: A-18 reworded (narrow variant: a literature review in fixed stages, flow count as in PRISMA 2020; was: findings per sub-question, conflicts)",
              "- History: A-18 reworded (narrow variant: a literature review in fixed stages, flow count as in PRISMA 2020; was: findings per sub-question, conflicts); A-342 search steps shared with G-V4.CTXQUALITY (D-1017; was: search per keyword), TC-WFM-018 to be re-verified"),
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
    for path, _, new in changes():
        print("ok  %-70s %s" % (path, new.splitlines()[0][:60]))
    if not args.do:
        print("dry run: nothing written. Install: --do --approved-by \"<name>\"")
        return
    for path, t in texts.items():
        (ROOT / path).write_text(t, encoding="utf-8")
    log = ROOT / "specs/mia/amendments/A-342/installed.txt"
    log.write_text("A-342 installed %s, approved by %s\n" % (datetime.date.today().isoformat(), args.approved_by), encoding="utf-8")
    print("written; commit with: git add %s && git commit -m \"plan: amend A-342, shared review steps (D-1017)\"" % " ".join(sorted(set(texts)) + ["specs/mia/amendments/A-342/installed.txt"]))


if __name__ == "__main__":
    main()
