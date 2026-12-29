# A-300: the 16th converted skill (G-V4.BUILDER, 2026-12-01, T-04, D-888)

Status: **drafted; for the owner's install.**

- Finding of T-04: `skills/context_build.md` (REQ-CGB-001, TC-CGB-001 needs it among the converted skills) makes three protected tests of goal/v4 red: TC-RUN-040 (`SKILL_COUNT` is 15), TC-GTB-052 and TC-WFM-186 (they compare every converted skill with an oracle recorded at goal/v4, which has no answer for a skill added later).
- Change: `SKILL_COUNT = 16` and a new `ADDED_SINCE_ORACLE = ("context_build.md",)` in `tests/helpers/rules_graphs.py`; the two oracle comparisons skip the skills in it. Every other assertion of the three tests is unchanged (the 500 random graphs, the 15 recorded skills).
- Checked in a throw-away detached worktree (2026-12-01): red before, all three green with the draft; `test_doc_check.py` clean.
- Later skills (e.g. of other goals merged into this line) add their name to `ADDED_SINCE_ORACLE` by an amendment of their own and raise `SKILL_COUNT`.
- Install: `bash tools/apply_amendment_a300.sh` (diff), then `--do`; commit as "plan: A-300 installed".
