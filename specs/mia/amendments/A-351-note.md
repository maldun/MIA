# A-351 – the OC-1 references at the cut and their checks (TC-KOK-010, 011, 017)

Before T-00 of G-V4.KOKORO (`plan.md`, "Before T-00", item 1). Drafts staged outside the repository (the deny rules `Edit(tests/helpers/**)`, `Edit(tests/acceptance/**)` also match the drafts folder) and copied by the owner to `specs/mia/amendments/A-351/`; installed by `bash tools/apply_amendment_a351.sh --do` (new files only). The recording tool `tools/record_kokoro_references.py` is not protected and is committed with this note.

## The owner's decisions, 2026-12-20 (questionnaires; no D number, the D block is used up)
1. **The tool now, the references at the cut.**
2. **The cut:** G-V4.CTXQUALITY, G-V4.GRAPHAPI.CODE and G-V4.GRAPHAPI.SWITCH come after KOKORO (all in early phases, none implemented; CTXQUALITY uses the separated core as its benchmark). Every subgoal KOKORO waits for was merged into `goal/v4`, so `goal/v4` was merged into this branch (`3f70ca7c`): that merge is the cut.
3. **MIA's living store:** the agent exports a read-only copy (done 2026-12-20: `podman volume export mia-live-data-3f287b58-20261219-234201` into `~/mia-kokoro-ref/live-store.tar`, mode 444, sha256 `28b378e25c572750a329085fe08c00b154cf430f0568b9f5efc6a63dec3edba6`; the release volume `mia_mia-data` untouched). It must stay until REPO's Verify; the check refuses another copy.
4. **The reference of the living store holds a hash per record** (table, id, number of versions, sha256 of the history as read), no content.

## What it adds (4 files)
| File | What |
|---|---|
| `tests/helpers/kokoro_corpus.py` | the corpus, one module for the tool and the check: the scenarios, the store reading, the replay, the living store's copy, the golden store |
| `tests/helpers/kokoro_refs/references.json` | the references: header (commit, date, sha256 of the copy), 37 scenarios, the readings of 53 golden and 6 living records, the outcomes of 695 recorded runs |
| `tests/helpers/kokoro_refs/golden-store.tar` | the golden store of TR-REPLAY-004 as built at the cut (IF-104 v3 fixtures, cp2.multi versions 4 to 8): records written before the separation |
| `tests/acceptance/kokoro/test_kokoro_references.py` | TC-KOK-010 (every record reads as at the cut, the store files byte-equal after the read), TC-KOK-011 (every recorded run replays with its outcome of the cut; a run without its texts is named "texts were not stored"), TC-KOK-017 (every scenario makes the recorded model requests and tool calls and gives the recorded result) |

## The corpus, counted (TR-KOKORO-008 to 010: "settled in the first run of the corpus")
- **Skills:** all 17 of `skills/`, each on the old runner and on MIA's conversion records (the 5 records of the living store's copy): 34 scenarios, all `done` on the scripted model (the plainest schema-fitting reply, list lengths at `minItems`). `chat` gets a stand-in `converse` (the app builds it); MIA's own chat request is the next item.
- **MIA's chat request:** the `Communicator` with a recording client, one request on the full and one on the light profile, plus the unload in between (3 calls): T-04 moves the Communicator to ModelProfiles (D-975), so this is where OC-1 is most at risk.
- **Evaluation:** two harness runs with MIA's targets on two dev cases each (`verdicts`: true-boiling, true-pacific; `behaviour`: bold-word, bold-label); no holdout.
- **Route groups:** not recorded again. The IF-104 v1 to v3 contract suites check every route group exactly and run unchanged after each stage; TC-KOK-004 checks one change as a route and as a core call. A workflow run, a context build and an evaluation run are in the scenarios above.
- **Recorded runs (TC-KOK-011):** the 695 runs of MIA's living store with their stored texts (recorded 2026-10 and 2026-11, before the separation): at the cut 657 reproduce (628 review_abstract, 18 review_section, 7 review_full, 2 review_keywords, 2 review_summary), 5 research runs differ already today (the code changed since they were recorded) and 33 chat runs raise `PipelineError` (no `converse` in an offline replay). The reference keeps each outcome; the check wants the same outcome, so a run that stops reproducing, or starts, is a difference.
- The tool runs the corpus twice and stops if any scenario differs between the runs; on 2026-12-20 none did.

## Validity, run on an export of `3f70ca7c` with the drafts (2026-12-20)
- Without references: 3 run, 3 fail "the references at the cut … does not exist yet (A-351, recorded at the cut)".
- With the trial references: 3 run, OK, 29 s.
- Planted (TR-KOKORO-014), each alone: the system prompt of `view.summarize` changed: TC-KOK-017 names `skill/converted/summarize`, `skill/old/summarize`; `Storage.history` reading in reverse: TC-KOK-010 names `context_nodes`, `graph_nodes`, `graphs`, `transform_meta`; the review system prompt of `view.review_full` and `view.review_summary` changed: TC-KOK-017 names `review_summary`, TC-KOK-011 names the review_full and review_summary runs. After the restore: OK.
- Readability check (`test_doc_check.py`): 0 errors, 0 warnings.

## For the owner
1. The references are recorded on the committed head that holds the tool and this note, then staged with the drafts. One line copies the staged folder into `specs/mia/amendments/A-351/` and runs the apply script (the session hands it over).
2. Commit as "test: OC-1 references at the cut and their checks (A-351)".
3. Then tag `plan-baseline-kokoro` at the plan gate. A merge of `goal/v4` into this branch that changes MIA's requests before T-00 means a new recording.
