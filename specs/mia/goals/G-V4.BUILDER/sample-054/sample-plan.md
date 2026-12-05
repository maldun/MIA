# Sample plan of TC-CGB-054 (REQ-CGB-029): the quality of the shipped path

Written 2026-12-05 by the verifying session (Claude Sonnet 5.5) **before any result of the run was read**; the owner marks alone. Status: draft until the owner has marked.

## What is decided
REQ-CGB-029 (A-306): the quality of the proposals that the builder gives through the shipped model path, on a new sample drawn from a recorded run of that path and marked by the owner (NFR-23). The marks of the spike's transport (n6, sample A) are not carried over (V-1).

## The run (step 1, `run_shipped_path.py`)
- The shipped path as the app wires it: `Core` over `OllamaModel` with the Python `ollama` client, `context_builder.core_build(core)`, the stored workflow `context.build` through the skill `context_build` (MP-light, `gemma4:12b-it-qat`, digest in `run/run-info.json`), the options the skill sets (`num_ctx` 8192, `temperature` 0, `think` false). Commit of the code in `run/run-info.json`.
- The 13 sample documents of `tests/helpers/builder_oracle/docs`, one build each, no graph chosen (no matches). Each record (IF-107) is in `run/<document>.json` with the seconds; nothing is tuned after the marking.
- The measured pair today is MP-light with items and relations (D-882); the proposals of that pair are `item` and `relation`. Definitions and facts are not produced on MP-light and are not sampled.

## The draw (step 2, `draw_and_page.py`)
- **Seed 20261123** (the seed the test spec names for the samples of NFR-23), fixed here, before the draw and before any mark.
- Pool: the accepted proposals (`proposals` of the records) of kind `item` and `relation`, sorted by document, kind, id before the draw.
- Per document up to **6 items and 3 relations**, drawn at random; the shortfall of small documents and the rest up to **120** is drawn at random from what is left of all documents. Then all 120 in one random order across documents, ids `T001` to `T120`.
- Total **120** proposals. Reading of "per kind": the measured pair "items and relations" is one kind of NFR-23, as in the n6 sample (120 marks, items and relations mixed). If the owner reads it as 120 items **and** 120 relations, the sample must be extended by a written decision with its seed before the new cards are looked at (n6-sample-plan.md section 5).
- The draw is made once. The drawn list is `sample.json`, the page is `marking-page.html`.

## The marks and the rule
- The owner marks every card on the page: right / right but useless / wrong / invented, with an optional comment; the answers are saved from the page as `tc-cgb-054-marks.json`.
- Rule (NFR-23, TC-CGB-054): of the 120 at most **4 invented** and at least **91 right**. `score_054.py` applies it; `spikes/lightrag/score_marks.py` gives the shares and the table per document (its 68 %/5 % bar is the older form of the same rule).
- The result goes into the verification report (REQ-CGB-029 met or not met) and, if met, is the evidence for the measured pair MP-light with items and relations on the shipped path.
- Limits to note: proposals of one document are not independent (the n6 plan's caveat); 13 documents, mostly general English prose; no neighbour-rule or definitions/facts evidence.

## Attempt log
- **Attempt 1, 2026-12-05 15:08 to 15:14 (invalid, kept in `run-attempt-1-invalid/`):** the Ollama container was restarted during the run (the run log of Core shows "Server disconnected without sending a response" and "Connection reset by peer"); 11 of the 13 documents gave 0 proposals, every chunk a `bad_reply`. The draw was run once on that record by mistake (a pool of 2 documents), looked at only by its counts (120 from 2 documents), never shown to the owner and never marked; `sample.json` and the page were deleted. The seed and the rule of the draw stay as written above; no individual proposal of attempt 1 was read.
- Note for the report: a failing model server is turned into `bad_reply` per chunk and the build ends `done` with no proposals (on_error `default` of the two view nodes); see finding V-15.
- **Attempt 2, 2026-12-05 about 16:20 (invalid, kept in `run-attempt-2-invalid/`):** Ollama was gone (no `ollama` container, nothing on port 11434; the live stack was restarting at the same time); every chunk after the first document's warm-up gave `bad_reply`. No draw was made. The run waits for a running Ollama with MP-light (`gemma4:12b-it-qat`, digest `38044be4…`) and no other restarts for about 30 minutes; command: from the worktree root, `/home/maldun/prog/Python/venvs/mia312/bin/python -I specs/mia/goals/G-V4.BUILDER/sample-054/run_shipped_path.py specs/mia/goals/G-V4.BUILDER/sample-054/run`, then `python3 -I specs/mia/goals/G-V4.BUILDER/sample-054/draw_and_page.py run tests/helpers/builder_oracle/docs sample.json marking-page.html` (inside `sample-054/`), once, only if few chunks are `bad_reply` (check first: in attempt 1 the two documents that ran gave 81 and 78 proposals).
- **Attempt 3, 2026-12-05 15:40 to 16:01 (valid, `run/`):** Ollama up, MP-light at digest `38044be4…`, commit `3d8c5bae`; 13 documents built, 1 `bad_reply` in 61 refusals, 804 proposals. The draw was made once on this record: `sample.json` (120 proposals, seed 20261123), `marking-page.html`. No mark exists yet.
