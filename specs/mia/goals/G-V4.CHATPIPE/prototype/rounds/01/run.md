# Prototype run 01: G-V4.CHATPIPE

Sign with: M-x requirement-sign

<!-- Authorization of ONE prototype run (M46). Prepared by the agent on 2026-12-29 from the owner's answer (MVP, D-761); the owner fills in
     Authorized by, Date and Budget after the TLS is approved, and signs. The agent never authorizes itself. If the TLS changes at its
     review, the fingerprint below is printed again before signing:
     python3 ~/.claude-work/skills/dev-workflow/scripts/spec_check.py --spec-dir specs/mia/goals/G-V4.CHATPIPE --tls-fingerprint -->

**Kind:** prototype
**Spec set fingerprint:** –
**Authorized by:** Mal'Dun Finsterschreck
**Date:** 2026-12-29
**Level:** MVP
**Scope:** FR-143 to FR-150, NFR-043, NFR-045, NFR-046 (the chat graph with a rule choice, two kinds of answer, the persona lookup of the spike with embeddings, live readings, a token fit). Not FR-151, not the old runner's removal.
**Budget:** one session of about 3 hours and at most 2 short model runs on MP-light (announced to other sessions first); approved by the owner 2026-12-29, written by the agent at the owner's request
**Worktree:** /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4-chatpipe
**Branch:** prototype/g-v4-chatpipe

<!-- git worktree add .claude/worktrees/prototype-g-v4-chatpipe -b prototype/g-v4-chatpipe <commit of the approved TLS and this run.md> -->

## What the agent may do
- Work only inside the worktree, with its own data folder and port; build the chat graph as MIA's own steps and library entries on the current core (pin 7cf20eb), no change of the core (D-760).
- Split the prototype into modules where that keeps rework local; draft high-level spec, requirements, test spec, its own tests and code (all `Status: Draft`).
- Use the persona spike's graph and its lookup as the starting point; read `/sys/class/hwmon` read only.

## What the agent may not do
- Change the top-level spec (propose changes in the report instead).
- Touch `goal/v4`, product code paths, the owner's live data, the release stack or `mia-live`; send anything off the machine.
- Turn its cases into eval cases (D-761: spike and prototype cases go to the dev split only after the owner labels them); open any holdout.
- Present the result as verified.

## Stop rules
Stop at the budget, when an outcome looks unreachable, or when the run would need a core change, a new permission or another model than MP-light and the embedding model. Write the report either way.

## TLS fingerprint (the protected part)
| Fingerprint  | Reason                                         | Decided by                  | Date |
|--------------|------------------------------------------------|-----------------------------|------|
| c4eca109a192 | run authorized (signed by Authorized by above) | [X] Stefan Reiterer (owner) | 2026-12-29     |

## Validation plan
The owner tries the prototype in a chat session against FR-143 to FR-150 with `validation.md` (one row per item in scope), after the run's report.
