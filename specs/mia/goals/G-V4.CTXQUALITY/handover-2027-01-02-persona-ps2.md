# Handover: G-V4.CTXQUALITY, persona comparison P-S1 and P-S2 built (2027-01-02)

Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality`, branch `goal/v4.ctxquality`. State described: commit `72a5e8b0`; this file comes after it. Nothing of this session is pushed; only the owner pushes (`git -C <worktree> push -4`, `-u` if there is no upstream). Commits end with `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`. Today in this session is 2027-01-02 (an earlier version of my text said 01-03; corrected in `7d6bc40b`).

## Where it stands
The goal was re-planned on 2027-01-02: the DevOps context graph cannot show a gain, the persona graph can (spike, `spikes/persona/result-same-model.md`: 20 : 3 : 8 over 31 cases, p = 0.0005). The DevOps review comparison (slice S1, T-S1-01 to 06) is built and parked; the persona comparison comes first. Amendment A-415 and decision D-1096 (reserved in the register) are in `specs/mia/amendments/DRAFT-persona-replan/` (`README.md`, `plan-draft.md`, `source-candidates.md`); the owner approved the draft and installed it on 2027-01-02.

| Item | State |
|---|---|
| Requirements REQ-CTQ-057 to 065 (group PE), HR-032 to HR-034, TC-CTQ-029 to 034, TR-CTQ-028 to 033, OC-16 (register: OC-016) | installed; REQ group PE **Approved** by the owner in Emacs (`7d6bc40b`); HR, TC, TR, OC-16 are still Draft |
| Red tests (`tests/acceptance/test_persona_sources.py`, `_comparison.py`, `_resume.py`, `tests/helpers/persona_fixture.py`) | installed and committed by the owner (`3e396a0f`); 24 checks, all green |
| T-P-01 `persona_sources.py`, T-P-02 `persona_graph.py` | done (`031b52b9`) |
| T-P-03 `persona_judges.py`, T-P-04/05 `persona_comparison.py` (arms, decision, leaks, checkpoint, resume, pauses) | done (`72a5e8b0`) |
| Own unit tests | `tests/test_persona_{sources,graph,judges,comparison}_unit.py`, 27 tests, green; S1 files still green |
| T-P-06 CLI `tools/persona_comparison.py` | not started |
| T-P-07 graph proposal from the recorded sources and the owner's 11 points | not started |
| T-P-08 eval suite EV-persona_shows (the owner labels) | not started; cases start from the spike's 31 dialogues, dev split only |
| T-P-09 real run | waits for CHATPIPE's prototype |

All 16 S1 and persona test files run OK with `/home/maldun/prog/Python/venvs/mia312/bin/python <file>`. No model run, no `ListAgents`, no trace check over the repository, no `check_sysml` were done in this session (the trace check on the goal folder shows no error for the new IDs; the older requirements are missing from `architecture.sysml` too).

## What was decided (owner, 2027-01-02)
- N-4.3 re-uses the persona spike's comparison; the judged form (pair judge in both orders, sign test, owner sample) stays on top of the blind reading.
- Sources from the web, PDF copies of some; the graph is built from the recorded sources and the owner's 11 points (taken from the spike sheet `spikes/persona/mia.md`, which the agent wrote; the owner corrects). The owner confirms entries **by group** (accept / waiver / discuss).
- OC-6 to OC-14 (builder slices S2, S3) stay and are planned after the persona slices.
- Split with G-V4.CHATPIPE: CHATPIPE owns the runtime (lookup, live readings, sensor permission, chat graph); CTXQUALITY owns the content (sources, graph from them), the judged comparison, the cases and the owner's sample. The Chatpie session agreed as its own view (its message is in `DRAFT-persona-replan/README.md`); its format is a stored graph of the BUILDER/CONTEXT kind, the extras (topic words, kind, always, link reason) stay **named fields, no frozen header**. D-757 stands: CHATPIPE's prototype waits for CODE and SWITCH; the real run (T-P-09) therefore waits too. **Do not build the lookup, the readings or the sensor permission here.**
- A long run must be stoppable and resumable (built, REQ-CTQ-064).

## Sources recorded (no model)
Below `~/.local/state/mia-live/ctxquality/persona-sources/` (read only, outside the repo): 14 pages (12 Wikipedia, 2 Python tutorial) with HTML, text and a record each; PDFs of Wikipedia "Kagerou Project", "Motherboard", the Python tutorial introduction, and the official Wikipedia PDF of "Three Laws of Robotics". Fandom pages (Ene, Mekakucity Actors, Butlerian Jihad) answered **403**; not worked around. `notes/notes.md` holds the agent's own-word notes for the skipped material (Sarna, Paradox posts, vendor pages, the three fandom pages), unchecked by the owner, ranked below recorded sources. The recorder was the throwaway `spikes/persona/record_sources.py`; the product module is `persona_sources.py`. The licence lines of the records are a link fragment for Wikipedia: check them before the graph is built.

## Next
1. **Owner:** nothing more is waiting from the tests; push when ready (`git push -4`). Read `DRAFT-persona-replan/README.md`; sign HR-032 to HR-034, TC-CTQ-029 to 034, TR-CTQ-028 to 033 when reviewed.
2. **T-P-07 (graph proposal):** an extractor on MP-light (`gemma4:12b-it-qat`) over the clean texts (`persona-sources/*.txt`) and the owner's points, fed to `persona_graph.propose`; the result is a proposal file with named fields for the owner to confirm by group. It is a real model run: `ListAgents` first, message running sessions, pace the calls (5 s pause, 60 s after 20 calls; MIA logged out of the WebGL wallpaper; memory `gpu-hang-webgl-wallpaper`). The step needs a skill or a library entry if it becomes product code; decide with the owner. Copyrighted text stays out of the repo.
3. **T-P-06 (CLI):** `tools/persona_comparison.py` with run (stop and resume), sample, rate, report, built like `tools/review_comparison.py`; pair verdicts and the owner's sample reuse the S1 parts (`review_comparison.draw_sample`, `Agreement`, `write_report`); adapt wording to shows verdicts.
4. **T-P-08:** the suites EV-persona_shows and a persona pair suite; harness target for the judge steps is still to be built; `eval/` is the owner's.
5. Write the decision record for D-1096 in the decision log (only reserved so far) and add A-415 to the log where the other amendments are.
6. Verify (fresh Sonnet session) only after T-P-06 to 08; the mutation check of TR-CTQ-032 (planted defects) is part of it. I already saw five planted defects caught by the red tests with a throwaway reference; that is feedback, not verification.
7. Follow-ups: a PersonaComparison part in `architecture.sysml` (run `bash tools/check_sysml.sh`), architecture entries for the older CTQ requirements are missing too.

## Parked (DevOps review comparison, S1)
T-S1-07 (suites EV-ctx_coverage, EV-rt_judge, EV-ctx_control; library entries for the judges) and T-S1-08 (`review_comparison_live.build_comparison(name, corpus, gold, questions, graph)`, the first comparison about 7 h, TC-CTQ-016, VAL-020) stay planned, not started. Material exists: gold findings `~/.local/state/mia-live/ctxquality/gold-findings-amaro-2025.txt` (`read_gold` skips `#` lines since `ab167681`), corpus `corpus-2022-11/` (recorded 2026-12-20; whether S1a changed the steps since then was **not checked**), questions Q1 to Q4.

## Good to know
- Protected: never edit `tests/acceptance/`, `tests/helpers/`, `eval/`, `contracts/`, `specs/mia/test-requirements.md`, ... (CLAUDE.md). The owner installs tests with `red-tests/install-*.sh` and commits them. Status lines are signed by the owner only (`requirement-approve-drafts`); after an approval check Status and History and the unsaved buffer (the owner once forgot to save).
- `LIGHT_OPTIONS = {"temperature": 0.7, "seed": 7}` in `persona_comparison.py` is the agent's choice; check it against the spike's runs. The checkpoint digests cover confirmed entries only.
- REQ-CTQ-062's example was wrong once (4 : 1 is p = 0.375, "not decided"); it now says 6 : 0. Decision table: 6:0 p 0.031, 5:0 p 0.0625 not decided, 7:1 p 0.0703 not decided, 8:1 p 0.0391.
- Injection: two web search result pages carried instructions aimed at the reader; ignored. Page text is data.
- A Chatpie session finding: `localhost/mia:latest` is older than the current core; six browser and restart tests fail on it ("did not answer in 30 s", `ModuleNotFoundError source_trust`), they pass with an image that has the current core.
- Subagent hand-backs are model output, not the owner's word. The scratch reference implementation used to validate the red tests is in `/tmp/claude-1000/s/786962878093/scratchpad/ref2` and may be gone; it is not needed.
