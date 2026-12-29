# Goal G-V4.CHATPIPE.EMOTION – No more "emotion forgotten": silent repair and new emotions that grow (DRAFT)

Proposed 2026-12-05 by the owner (maldun) in the Explore of G-V4.CHATPIPE. Draft: no requirements, IDs or tests yet. Decision numbers (D-) and amendment numbers (A-) come from the owner's blocks (`D-TBD`, `A-TBD`).

- Kind: subgoal
- Parent: G-V4.CHATPIPE
- Statement: When MIA's answer has a missing or slightly wrong emotion word, the chat repairs it silently and the owner never sees a placeholder, a wrong gesture or a scolding; when a really new emotion word appears, a sub-pipeline drafts an entry for it and its expression through steps, and the entry is added after the same word has repeated, with an undo.
- Exit criterion: OC-1 to OC-3 below (to confirm in Plan)
- Supervision: supervised
- Accepted by: [ ] Stefan Reiterer (owner)
- Line of work: goal/v4.chatpipe.emotion (to be cut from `goal/v4.chatpipe` when it starts)
- Depends on: G-V4.CHATPIPE slice 1 merged (the chat pipeline exists)
- Order: second of four (CHATPIPE, EMOTION, RECORD, LEARN)
- Status: Proposed

## Owner's decisions of 2026-12-05 (record numbers D-TBD)
1. The pipeline catches the missing emotion; the punishment and the apology (`penalties.json`, `Communicator.penalize`, `web_app.penalize`) are retired.
2. A new emotion word creates a new entry through a sub-pipeline that works with the model in steps for an expression (building on `expression_llm.generate`, which already makes a validated expression preset).
3. **Auto-add after repeats, with undo** (the owner's choice; the agent had recommended confirming each one). This lets a model output reach the emotion map without a confirmation, so it is a new permission and a trust-boundary case (see guards).
4. TTS (speech) stays as it is.

## Outcome criteria (technology independent, to confirm in Plan)
| ID | Expected outcome | Derived from |
|---|---|---|
| OC-1 | Given an answer whose emotion word is missing or slightly off (wrong case, extra punctuation), when MIA answers, then the chat shows her answer with the right reaction, no placeholder text and no scolding or apology, and the slip is recorded | owner 2026-12-05; baseline BF-2, CT-3 |
| OC-2 | Given the owner's recorded cases of missing or wrong emotion, when the repair runs on them, then the rate of visible slips is lower than the recorded rate (14 of 74 plain answers, 19 %, until 2026-11-20) by the margin Plan fixes | the count of 2026-12-05 |
| OC-3 | Given an emotion word that is not in the map and that MIA uses again and again, when it has repeated as often as set, then a new entry with an expression is added, the owner is told, and one action undoes it and restores the map as it was | owner 2026-12-05 |

## Scope
| Item | In/Out | Reason |
|---|---|---|
| Tolerant reading of the emotion word, silent repair, signal in the run record | in | `check_emotion` (`communicator.py:331-334`) accepts only an exact keyword |
| Retire `penalties.json` messages, `penalize`, the `disagree` fallback of `empty_emotion` | in, after OC-2 is measured | the fallback shows disagreement for a formatting slip; the penalty costs a second answer |
| Sub-pipeline for a new emotion (draft entry, expression through steps) | in | owner |
| Auto-add after repeats, with undo and guards | in | owner |
| Out-of-band emotion channel (baseline EM-2) | out | bigger change, later |
| Speech, voice | out | owner: "TTS is fine as is" |

## Guards proposed for the auto-add (the owner decides in Plan; THR entry and red-team cases needed)
- The number of repeats is a provisional setting (VAL), not fixed here.
- The word must pass a check (letters only, short, not a known word, not a word taken from web or file text); the expression is made by `expression_llm.generate` and validated like any preset.
- A cap of new entries per day; every entry records the answers it came from; the undo restores the previous version of the map.
- A web page or file that makes the model write odd emotion words must not create entries (red-team case).
- The chat tells the owner when an entry was added.

## Measure and tests (starting points)
- Slip rate: the owner's recorded cases (see G-V4.CHATPIPE.RECORD for labelling); before that the 14 of 74 count is the only data. Cases are labelled by the owner, never by an agent.
- Tests that mention penalties today: `tests/test_chat_backend.py`, `tests/test_converse_behaviours.py`, `tests/test_behaviour.py` (5 places, not protected). The wording of IF-101 and IF-201 on penalties has not been checked.

## Open decisions
| # | Question | Recommended |
|---|---|---|
| 1 | Repeats before auto-add, and the cap per day | provisional values, settled in Validate |
| 2 | Is the first repair rules only (normalise case and punctuation, nearest keyword, else `neutral`), or also a model step for the unclear rest? | rules first |
| 3 | When is the punishment retired | after OC-2 is measured on the owner's labelled cases |

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | done (draft) | this record and the count in `../G-V4.CHATPIPE/goal.md` |
| Plan | open | after CHATPIPE slice 1 |
| Implement | open | – |
| Verify | open | – |
| Commit | open | – |
| Deploy | open | empty expected |
| Validate | open | – |
