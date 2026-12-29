# Goal G-V4.CHATPIPE.RECORD – Recorded chat sessions with feedback instead of a form (DRAFT)

Proposed 2026-12-05 by the owner (maldun) in the Explore of G-V4.CHATPIPE. Draft: no requirements, IDs or tests yet. `D-TBD` and `A-TBD` come from the owner's blocks.

- Kind: subgoal
- Parent: G-V4.CHATPIPE
- Statement: The owner can record a chat session in which the owner gives feedback on the answers as they come, and the recording is kept as labelled cases and a session that can be replayed, so the chat is judged on real conversations instead of a form to tick.
- Exit criterion: OC-1 to OC-3 below (to confirm in Plan)
- Supervision: supervised
- Accepted by: [ ] Stefan Reiterer (owner)
- Line of work: goal/v4.chatpipe.record (to be cut from `goal/v4.chatpipe` when it starts)
- Depends on: G-V4.CHATPIPE slice 1 (the answers carry the run and the sub-skill that made them)
- Order: third of four (CHATPIPE, EMOTION, RECORD, LEARN)
- Status: Proposed

## Owner's decisions of 2026-12-05 (record numbers D-TBD)
1. A recorded run with the user and the model, with feedback on the answers, replaces a form to tick, and serves as a baseline.
2. The feedback is the **thumbs up and down that the chat already has** (IF-201 votes: one record per user, category and answer, +1 or -1, with time; a minus on an answer that states a fact already opens a case, `chat_service.py:555-580`).

## Finding that matters for the plan
The owner's vote store holds 605 records, all `answer_quality` +1; **604 of them are from one day (2026-10-26) and look like a load test; one is from 2026-11-07, and none is a minus.** So the thumbs exist but real feedback data is almost empty. A recording needs the owner to vote during it; the goal must make that easy (a recording mode, an optional note per vote) before anything can be learned from it.

## Outcome criteria (technology independent, to confirm in Plan)
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given a session the owner starts as a recording, when the owner talks to MIA and rates answers, then the session is kept with every message, answer, rating and optional note, and can be shown again | owner 2026-12-05 |
| OC-2 | Given a recorded session, when the owner labels it, then every rated answer is a case with the owner's label (good, bad, unknown) and the cases are split into ones that may be used to tune and ones that never are | agent-app rules: labels by people, a holdout |
| OC-3 | Given a recorded session, when it is replayed on a new version of the chat, then the answers can be compared with the recorded ones and the ratings, and the run record names the versions used | owner 2026-12-05 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| Recording mode, optional note per vote | in | the vote store has no session or note today |
| Turning a recording into proposed cases for the owner to label (`eval-drafts/`, tag `source:FB-nn`) | in | the agent never sets truth labels |
| Replay of a recorded session | in | existing run records and `reproduce.py` / `run_explain.py reproduce` are the starting point (not yet examined in depth) |
| Using a recording as a **baseline** | open | the workflow records baselines from release runs on reference hardware; a recorded session is labelled cases and a replay reference unless the owner approves an amendment (`A-TBD`) |
| Learning from the votes | out | G-V4.CHATPIPE.LEARN |

## Open decisions
| # | Question | Recommended |
|---|---|---|
| 1 | Baseline: labelled cases plus replay reference, or an amendment that lets a recorded session be a baseline | cases plus replay reference |
| 2 | Which recorded cases are held out and never used for tuning | the owner marks them at labelling |
| 3 | A note per vote: free text only, or also a reason from a short list | free text |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done (draft) | this record |
| Plan | open | after CHATPIPE slice 1 and EMOTION |
| Implement | open | – |
| Verify | open | – |
| Commit | open | – |
| Deploy | open | empty expected |
| Validate | open | – |
