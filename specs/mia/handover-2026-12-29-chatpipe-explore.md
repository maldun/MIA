# Handover: G-V4.CHATPIPE second Explore done, CODE re-checked (2026-12-29)

Session "Chat exploration" (Opus). Line `goal/v4`, worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`. Nothing pushed; only the owner pushes.

## Done
- **CHATPIPE Explore** (after D-757 and D-758), all in `specs/mia/goals/G-V4.CHATPIPE/`:
  - `questions.md`, `research.md` (sections A to E; E2 (a) corrected after the CODE re-check), `architecture.sysml` (passes `tools/check_sysml.sh`).
  - `top-level-spec.md`: **approved by the owner** 2026-12-29 (fingerprint `c4eca109a192`). FR-143 to FR-151, NFR-043 to NFR-047, STAB-011 to STAB-013 (reserved in `ID-REGISTRY.md`), agent profile, three-part cut. The Status line still carries the draft note "; for the owner's review" in brackets: the owner removes it (never edit a Status line by hand).
  - `prototype/status.md`, `prototype/rounds/01/run.md`: run 01 authorized by the owner (MVP; budget about 3 hours and at most 2 short model runs on MP-light, written by the agent at the owner's request).
  - `goal.md`: decisions of 2026-12-29, Explore row, OC Derived-from linked to FR-143 to FR-147, the kept order.
- **Decisions** (`review-log.md`): D-760 (three parts; the chat's steps and tools are MIA's, the core changes only to remove the old runner; choice by a MIA function and two-way branches; sensor permission in MIA with TB-machine), D-761 (persona after slice 1; spike cases to the dev split only, fresh holdout by the owner; lookup with embeddings; MVP prototype). **D-759 is unused** (the register skipped it). Next free in G-V4's block D-750 to D-779: ask the register.
- **Order kept** (owner, after the re-check): the prototype waits until BUILDER, CODE and SWITCH are done, so the chat is built cleanly on the graph path once.
- **Prototype worktree** `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4-chatpipe`, branch `prototype/g-v4-chatpipe`, with `prototype/rounds/01/handover-start.md` (`1165ee52`). Start it only when the order allows.
- **CODE re-check** on `goal/v4.graphapi.code`: `specs/mia/goals/G-V4.GRAPHAPI.CODE/handover-2026-12-29-recheck.md` (`46b566c0`). Nothing of CODE is built; most of it now lands in MIA-Kokoro (pin move); IF-104 is v3, IF-203 v5; library nodes with status `draft` are trusted on the graph path (finding for THR-013); the chat graph could run without CODE.

## Commits of this session
| Branch | Commits |
|---|---|
| `goal/v4` | `41b7c3ea` Explore files, `d6a4d1a4` TLS approved, `6413f96b` run 01 authorized, `cd814611` research E2 corrected, `fb42e329` order kept, this handover |
| `goal/v4.graphapi.code` | `46b566c0` re-check handover |
| `prototype/g-v4-chatpipe` | `1165ee52` run 01 start handover |

## Next
1. G-V4.BUILDER closes (other session).
2. G-V4.GRAPHAPI.CODE Plan in a fresh Sonnet session in `goal-v4-code`: "continue the CODE Plan from specs/mia/goals/G-V4.GRAPHAPI.CODE/handover-2026-12-29-recheck.md"; the owner decides where CODE's requirements live, then the first gate.
3. G-V4.GRAPHAPI.SWITCH Plan (without the chat).
4. CHATPIPE prototype run 01 (`prototype/rounds/01/handover-start.md`), then validation and Plan of the three parts.

## Notes
- Leftover `find /` searches of research agents were stopped; none run.
- The goal check reports GL10 "not in top-level-spec.md" for every subgoal with its own TLS (93 lines); known limit of the check.
- Untracked `specs/mia/amendments/A-318*`, `tools/apply_amendment_a318.sh` and changed `tests/smoke/smoke_builder.py`, `smoke_context.py` in the `goal-v4` worktree belong to another session.
