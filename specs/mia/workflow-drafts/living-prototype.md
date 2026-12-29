# Draft: "Living prototype" for the dev-workflow skill (for the owner's review, 2026-11-29)

Status: superseded on 2026-11-29. The owner asked to install it as written; the newer skill in `~/.claude/skills` (2026-11-22) already describes the living prototype, and this draft was written from the older copy in `~/.claude-work/skills`. By the owner's choice only the missing refresh procedure was installed: section "8b. Refresh from the goal's line" in `~/.claude/skills/dev-workflow/references/prototyping.md` and the refresh table in `~/.claude/skills/explore-phase/assets/prototype-status.md`. The text below is kept as history. Where it goes: (1) a new section at the end of `~/.claude/skills/dev-workflow/references/prototyping.md`, before "Recursion"; (2) one sentence added to row M46 of `~/.claude/skills/workflow-blueprint/references/blueprint.md`; (3) one line in the prototype status template, if one exists. Source: MIA's practice since D-397 (prototype `prototype/g-v4`, rounds 01 to 05, seven merges of `goal/v4`) and the refresh of 2026-11-29 (merge `593a3cf7`).

---

## (1) New section in `prototyping.md`

## Living prototype (across an iteration goal)

A prototype may outlive Explore when the owner wants one demonstrator that shows the whole iteration goal while its subgoals are planned and built one after another: what is finished runs as the real thing, what is not finished yet is still the prototype's guess. It is the same M46 prototype (isolated, never merged, drafts only, evidence and not verification), with these additions:

1. **Authorized once, in rounds.** The owner authorizes the living prototype for an iteration goal and each later round (its question, its scope, its budget), as for any prototype. A round may come at any phase of any subgoal, typically before a subgoal's requirements are written (a look-and-feel question) or after a subgoal is merged (a demonstrator of the real part).
2. **Finished features flow in one way only.** After every merge of a subgoal into the iteration goal's line of work, that line is merged *into* the prototype branch, never the other way. A branch that is not merged yet goes in only by the owner's decision, recorded with the merge. Nothing of the prototype reaches a line of work except through the carry-over table and a task of a plan (rule 7).
3. **Real parts replace guesses.** Where a merged subgoal delivers a part the prototype had guessed or mocked, the prototype uses the real part and drops its own code; the prototype's rows in its status table move to `real` with the subgoal and commit, and the carry-over table marks the guessed items `superseded by <goal>`. A conflict in a product file is resolved in favour of the line of work; the prototype adapts its own files (for example a private function it borrowed and the real part no longer has).
4. **Each refresh is recorded.** One row in the prototype's status file per refresh: date, merge commit, the line of work's commit, the goals now in it, what the prototype adapted, and the result of the prototype's own checks after the merge. A check that a merged feature made obsolete is retired with its reason, not repaired.
5. **When to refresh.** After each subgoal merge when the prototype is in use; a paused prototype at the latest before its next round. Before a refresh, the agent checks the prototype's worktree for changes it did not make (for example a validation form the owner is filling in) and asks the owner whether to commit them first; it never stages or discards them on its own.
6. **Lifetime.** The living prototype ends with its iteration goal: when the goal is committed, its report gets a last carry-over decision and the branch is archived or deleted (rule 9). It never becomes the release and never replaces the deployment of a subgoal.

---

## (2) Sentence for row M46 of the blueprint

Append to the "What" cell of M46: "A prototype may also live across an iteration goal (a **living prototype**): finished subgoals are merged into it one way after each merge, real parts replace its guesses, and every refresh is recorded; it ends with the iteration goal (`prototyping.md`, "Living prototype")."

---

## (3) Status file

The prototype status file gets a section "Refreshes from `<line of work>`" with the table of rule 4 (as in `specs/mia/goals/G-V4/prototype/status.md` on `prototype/g-v4`, commit `2bfbe630`).

---

## Sign-off
- [ ] Draft read by the owner; install as written / with changes noted here:
