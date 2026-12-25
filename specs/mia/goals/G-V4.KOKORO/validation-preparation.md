# Validation preparation: G-V4.KOKORO

**Status:** Draft (date 2026-12-25)

Preparation only. Nothing here is rated or validated; people do that. Paths without a folder are in `specs/mia/goals/G-V4.KOKORO/`; `FOLDER/` and `REPO/` mean the subgoal folders.

## 1. Where the phases stand

| Item | Found on 2026-12-25 | Missing before validation is complete |
|---|---|---|
| Parent phase table (`goal.md`) | stale: Plan "in progress", Implement "open" | update it |
| Parent Verify | no `verification-report.md` in this folder; only FOLDER and REPO have one | a Verify of the parent, or the owner records why the subgoal reports suffice |
| Parent Commit | `goal/v4.kokoro` is not merged into `goal/v4`; `Accepted by` in `goal.md` is unticked | merge and acceptance (owner) |
| Parent Deploy | only REPO's side stack of `5fa73a49`, current-state, no release | decide whether it may count: `validate-phase` asks for a release |
| SEAMS | accepted and merged (`69c8abc5`), but no verification report; its table still says Implement, Verify, Commit "open" | fix the table or record the reason |
| FOLDER | verified and merged; Deploy and Validate "open" | record them (empty with a reason, or done) |
| REPO | verified, merged, current-state deployed; Validate recorded as empty, to be validated with the parent (the owner, 2026-12-25) | nothing |

## 2. Exit criterion and outcome criteria

Exit criterion (`goal.md`): OC-1 and OC-3 hold after stage 1 and again after stage 2; OC-2, OC-4 and OC-5 hold after stage 2; each is decided by its HLS measure. It says "VAL items are named there"; none are (section 4).

| OC | Evidence today | Only a person can observe |
|---|---|---|
| OC-1 MIA behaves the same (HR-015) | TC-KOK-010, 011, 017 pass after stage 1 (`FOLDER/verification-report.md`) and on the pinned core (`REPO/verification-report.md`). Owner's first look: "it seems to work fine" (`REPO/deployment-record.md`) | whether MIA feels the same in real use with real models |
| OC-2 another agent can use the core (HR-016) | TC-KOK-018 and the contract suites; the second store. Stage 1: a dry run by an agent did 5 of 6 steps (FOLDER F6). No stage 2 run with a fresh agent found, though HR-016 asks for one | whether a developer succeeds from the description alone (TC-KOK-014) |
| OC-3 quality standard (HR-017) | gate clean in MIA-Kokoro, all 12 lines, TC-KOK-015 2/2 (`REPO/verification-report.md`); listed exceptions A-368, A-370 | whether the code is in fact easier to read and change |
| OC-4 core independent of MIA (HR-018) | TC-KOK-006 to 009 (`FOLDER/verification-report.md`); core tests run in MIA-Kokoro without MIA (340 pass) | nothing needed beyond reading the reports; task 3 gives a practical view |
| OC-5 exactly the named version (HR-019) | TC-KOK-016, stage step `core-version`, archive hash equals the lock; pin `f818738` while `main` is `aa38613` (`REPO/verification-report.md`) | whether moving by commit is practical in daily work (note for Phase 7 there) |

## 3. Stability

Spec fingerprint today (`binding_check.py --spec-fingerprint`): `fa7ab4f5cd56`. A verdict goes stale when a fixed item, an accepted case or the HLS changes. Accepted cases: AC-042, AC-043 (`accepted-cases.md`).

| Item and measure | Run | Not run |
|---|---|---|
| STAB-005, accepted results kept after each stage and update (HR-015, HR-019) | HR-015 comparison after stage 1 and stage 2; version check on the pinned core | no update to a newer core has happened yet, so "after every update" is untried; AC-042/043 were run again only in the rebuild run |
| STAB-006, a rebuilt core keeps accepted results (HR-020, TC-KOK-019) | one module, `graph_order.py`. Round 1 failed (package lacked stored form and accepted cases); round 2: AC-042, AC-043 and the HR-015 corpus pass | three other test files differ with the rebuilt module (F-5); TR-KOKORO-016 asks for every moved module (F-6); HR-020's list of requirements told twice: not found in `binding-map.md` |

## 4. Provisional requirements, VAL criteria, assumptions

- Provisional requirements: none found in the specs of this goal.
- Assumptions (`ASM-nnn`): none found.
- VAL criteria: **none**. Proposals only; each needs an amendment after the plan gate and an id from the shared register:
  - **Proposal A, stability of the spec:** all STAB items hold for the product rebuilt from the spec set (with its fingerprint) and the rebuild record shows no open finding. Method: HR-015, HR-019, HR-020 results. Validator: the owner.
  - **Proposal B, same MIA in use:** in real use on the separated core the owner notices no change of behaviour that the core move explains. Method: tasks 1 and 2.
  - **Proposal C, a second agent from the description:** a developer who has not read the core builds an agent that does the six steps beside MIA. Method: TC-KOK-014 (task 3).

## 5. Tasks for the owner

On the side stack `mia-kokoro-repo`, http://127.0.0.1:8786, commit `5fa73a49` (`REPO/deployment-record.md`). It runs on a copy of the release's data. Note commit and date with every observation.

1. Do a piece of your own everyday work with MIA (chat and at least one skill you use often), including one question where "I don't know" is the right answer.
2. Pick up something made before the separation (a memory, an old chat or run) and continue from it; then keep a small graph of your own, change it and come back to it later.
3. **TC-KOK-014, open (REQ-KOK-048):** have a second agent built from the README of MIA-Kokoro alone (scripted model): it runs a workflow, changes a graph, builds and reads a context graph, evaluates and opens the store, beside MIA on one store.
4. Find out which version of the core your MIA runs, and decide how you would take a newer one.

Known limits for task 3: the README says the files for building a context graph from a document (`context_build`, `context.build`) are not part of the package; items can be written and read by hand. The owner plans that text after the context graph goal (`implementation-log.md`). The developer should not have seen the core's code.

| Task | Done (yes / partly / no) | Time | Problems, surprises | Run IDs | Would use it again |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 (per step: run, graph, context, evaluate, store) | | | | | |
| 4 | | | | | |

Open questions: What is different from before, if anything? What would you build on the core next, and what is missing for that? Where did you have to look outside the README? Is one commit in `requirements.txt` a comfortable way to move versions?

Not covered by these tasks: the PostgreSQL store, the https front beyond login, voice and character, users other than the owner.

## 6. Open items not to forget

| Item | Source |
|---|---|
| F-1: the five `conv-*` stage 4 runs were not run (accepted) | `REPO/verification-report.md` |
| F-2: REQ-DEPS-006, 007 text lags the relaxation (D-1038) | same |
| F-5: graph ids and list order observable but in no requirement; F-6: rebuild for one module only | same |
| F-7: eight core modules have little or no direct test in MIA-Kokoro | same |
| bandit B113, B201 on lines this goal did not change | same |
| Saving a graph through the container stack was never checked (task 2 touches it; the release data held no graphs) | `FOLDER/verification-report.md` |
| FOLDER F6 (context build not described), F16, F18 accepted or left open | same |
| Core v1 routes let every logged-in account write, without Origin check (as before) | same |
| Headers still "Draft": `high-level-spec.md`, `requirements.md`; NFR-034 "still to confirm" in the TLS header | those files |

After the sessions: triage each finding into an FB item with a destination, record the decision, and only then write `validation-report.md`.
