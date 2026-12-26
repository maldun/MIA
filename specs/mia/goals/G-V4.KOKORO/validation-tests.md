# Validation tests: G-V4.KOKORO

**Status:** Draft (date 2026-12-26)

**Goal:** G-V4.KOKORO, the core of MIA as a part of its own (`goal.md`, OC-1 to OC-5).
**Exit criterion:** OC-1 and OC-3 after stage 1 and stage 2; OC-2, OC-4 and OC-5 after stage 2. There are no VAL items (accepted as is, D-1065), so the tests name the outcome criteria.
**Deployed version:** `dev+caa959c8`, core `mia-kokoro` at `7cf20eb` (`deployment-record.md`). A current-state deployment, not a release: write down commit and date with every observation.
**Suggested testers:** the owner (tests 1, 2, 4); a developer who has not seen the core's code (test 3).
**Agent side:** no model step, prompt or pin changed, so there is no smoke eval, judge or new eval case. Run logs stay on this machine.

These are suggestions; run them when it suits you. The goal is closed without waiting for them. A bug or a failed test opens a new goal.
Observe without helping, write down what happens, keep evidence and try things that are not listed.

## User tests
MIA: http://127.0.0.1:8686 (the living MVP; it works on a copy of the release's data, so nothing you do there reaches the release). It moves with every merge into `goal/v4`: the menu's About box shows the commit.

| # | Task | Criterion | Expected result | Result (filled by the tester) |
|---|---|---|---|---|
| 1 | Do a piece of your own everyday work with MIA: chat, at least one skill you use often, and one question whose right answer is "I don't know". | OC-1 | You notice no change of behaviour that the move of the core explains | |
| 2 | Pick up something made before the separation (a memory, an old chat or run) and continue from it. Keep a small graph of your own, change it and come back to it later. | OC-1, STAB-005 | Old things read as before; the graph is there, with its versions | |
| 3 | Build a second agent from the description alone (TC-KOK-014, set-up below): it runs a workflow, changes a graph, builds and reads a context graph, evaluates, and opens the store, on a copy of MIA's store. | OC-2, REQ-KOK-048 | All steps work without reading the core's code; MIA's records in the copy are unchanged | |
| 4 | Find out which version of the core your MIA runs, and work out how you would take a newer one (`deploy/RUNBOOK.md`, "The lock"). | OC-5 | You find the commit and trust that nothing moves on its own | |

OC-3 (quality standard) and OC-4 (independence) are decided by the checks in the verification reports. Only a person can say whether the code got easier to read and change: note it when you next work in MIA-Kokoro.

### Set-up of test 3
Run by the person who prepares the session, not the developer. It needs network. Use a folder outside the repositories.

```sh
mkdir ~/kokoro-trial && cd ~/kokoro-trial
python3.12 -m venv venv
venv/bin/pip install "mia-kokoro @ https://github.com/maldun/MIA-Kokoro/archive/7cf20eb60fd5ec8cb02b7af4237b2aab68525441.tar.gz"
git -C /home/maldun/prog/Python/MIA-Kokoro show 7cf20eb:README.md > README.md
podman cp mia-live_mia_1:/opt/mia/MIA/data/db store
rm -r store/accounts
find store -type f -exec sha256sum {} + | sort > store-before.txt
```

The developer gets `README.md`, `venv` and `store`, and writes the scripted model that the description asks for. No real model is needed. Afterwards `sha256sum -c store-before.txt` shows whether a record of MIA changed; new files of the second agent are expected. GitHub connections from this machine sometimes time out at first; `pip` retries.

Note for test 3, per step (run, graph, context, evaluate, store): done, time, where the developer had to guess or look outside the README.

## Stability of the spec (STAB-005, STAB-006)
Spec fingerprint on 2026-12-26: `58de68c39874` (`binding_check.py --spec-dir specs/mia/goals/G-V4.KOKORO --spec-fingerprint`). **No stability claim is made until this is decided.**

| Item | Evidence | Open | Decision (owner) |
|---|---|---|---|
| STAB-005, accepted results kept (HR-015, HR-019) | request comparison after stage 1 and 2; version check on the pinned core | no observed move to a newer core with the comparison run after it | |
| STAB-006, a rebuilt core keeps them (HR-020, TC-KOK-019) | one module (`graph_order.py`) rebuilt, round 2 passed | one module only, not every moved one (REPO F-6); round 1 failed for missing stored form and accepted cases; graph ids and list order are in no requirement (REPO F-5) | |

## Provisional requirements and assumptions
None in this goal.

## Quality in use (context of use: `specs/mia/quality.md`)
| Dimension | What to observe | Test # | Not covered |
|---|---|---|---|
| Effectiveness | the tasks reach their expected result | 1 to 4 | the PostgreSQL store |
| Efficiency | MIA's first text still within 10 s on MP-light; time the developer needs | 1, 3 | queue wait with several users |
| Satisfaction | plus/minus votes; would the developer build on it again? | 1, 3 | users other than the owner and one developer |
| Freedom from risk | MIA's records untouched by a second agent | 3 | red-team cases (nothing changed there) |
| Context coverage | a browser on this machine | 1, 2 | phone, tailnet, voice and character |

## Open items a tester should know
| Item | What it means for the tests |
|---|---|
| F-4: MIA's two functions sit in the core's process-wide table (D-1064; deferral record not yet written) | a second agent in MIA's own process would share them; test 3 runs in its own process and does not see it |
| Core v1 routes let every logged-in account write, without an Origin check (as before the separation) | do not expose a second agent's web routes beyond this machine |
| Saving a graph through the container stack was never checked (FOLDER's verification) | test 2 does it for the first time |
| Amendment batch F-2, F-6, F-7, F-9 (D-1064) | changes checks and texts, not behaviour |

## Exploratory part
- What is different from before, if anything?
- What would you build on the core next, and what is missing for that?
- Where did you have to look outside the README?
- Is one commit in `requirements.txt` a comfortable way to move versions?

## Results
| Test | Tester, date, commit | Result | Evidence (run IDs, files) | Feedback item |
|---|---|---|---|---|

Preparation and the evidence gathered before the merge: `validation-preparation.md`.

## Closing (2026-12-26)
Closed by the owner (chat: "yes, close it"). No test above has been run.

| Process metric (M24) | Known at closing |
|---|---|
| Lead time | proposed 2026-12-01, Explore done 2026-12-11, plan approved 2026-12-20, merged into `goal/v4` 2026-12-26 (dates of the project's records) |
| Rework | T-24 after the parent's Verify: the default skills and library had not moved (D-1060) |
| Escaped findings | not known: nothing tried by users yet |
| Review effort, cost, satisfaction | not measured |

Lesson: the plan left the question of the default files open (HLS Q-7) and passed its gate; an open question of the high-level spec should be closed or deferred by name before the plan gate.
