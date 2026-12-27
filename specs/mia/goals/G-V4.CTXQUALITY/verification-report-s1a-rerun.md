Status: Approved (date 2026-12-27)
Approved by: Mal'Dun Finsterschreck, 2026-12-27

# Re-verification report: G-V4.CTXQUALITY, slice S1a (shared review steps)

**Goal:** G-V4.CTXQUALITY (subgoal of G-V4), supervised
**Verified commit:** `89a09660` on goal/v4.ctxquality. **Parent:** goal/v4. **Plan baseline:** no tag; diff base `goal/v4...89a09660`
**Reviewer:** Claude Sonnet 5.6 (AI, fresh session; did not write the code; signs as verifier)
**First report:** `verification-report-s1a.md` (at `1875f58f`, "not verified", F-01 to F-11)

After the start of this run `bd69ce4a` (amendment A-347, threat model only, committed by the owner's account, `approved by maldun`) was added to the branch. No product or test file differs from `89a09660`.

## Verdict proposal

**Verified with accepted deviations**, valid only if the owner accepts the open items (F-05 to F-11, N-01 to N-08) and a person does the transcript review. Without that acceptance it stays not verified. F-01 to F-04 are fixed; no new major defect was found.

Proposed by: Claude Sonnet 5.6, 2026-12-27.

## Automated results

Detached checkouts of `89a09660`, venv mia312, stub `tailscale`. There is no CI and no stage log. Logs: `/home/maldun/prog/Python/MIA/.claude/worktrees/tmp-verify2-logs/`.

| Check | Result |
|---|---|
| Acceptance, 143 modules as scripts | 141 OK; 39 skips in 11 modules. `test_skill_run_view_browser`, `test_skill_run_view_restart` red with `localhost/mia:latest`, OK with `localhost/mia:dev` (16 and 1 tests) |
| Unit, `unittest discover` | 2826 run: 4 setUpClass errors (the four known browser modules), 7 skips, 2 expected failures. With `:dev`: 12 + 2 + 2 + 2 OK |
| JavaScript | 404 / 404 |
| PostgreSQL | `contract_postgres.sh` 12 and 3 OK; storage 45 OK |
| TC-CTQ-024 (Docling at the DEP-4 digest, in `verify2-docling` with cap-drop ALL, no-new-privileges, 8 GB, 512 processes) | 4 tests OK, 338 s. 1.9 GB and 51 processes after the run (not the peak; the log's 4.6 GB was not measured again) |
| TC-CTQ-027 (MP-light `38044be4f923`, Ollama 0.40.5; run by the main session) | 12 of 12 and the schema check OK (`tc027.log`) |
| TC-CTQ-028 (live OpenAlex; run by the main session) | OK, 556 s (`tc028.log`; prints no count) |
| `test_delivery_on_stack` (stack with the hardened `docling`) | 5 OK, also run alone |
| SysML syntax, model consistency | exit 0 |
| Trace check (goal level) | as in the first report: TC-CTQ-023 has no test requirement (F-08); the other errors come from the goal-level scope |
| Agent check | A1 REQ-CTQ-054 (F-06); A3 and A8 items of S1, not built; new: A8 for THR-022 (N-07) |
| Goal check | 595 errors over 39 goals; not compared line by line with goal/v4 in this run |
| Protected material, `9cb8a4a9..89a09660` | unchanged (tests/acceptance, helpers, smoke, integration, contracts, benchmarks, eval, test requirements, threat model) |
| Dependencies | no change of `requirements*.txt` or the lock file |
| Static and security | not run: gitleaks, ruff, pyright, bandit, semgrep, pip-audit. Grep of the changed product files for `shell=True`, `eval(`, `exec(`, `verify=False`, `pickle`: no hit |

## Status of F-01 to F-04

| ID | Status | Evidence of this run |
|---|---|---|
| F-01 | **fixed** | By reading: the only `openalex_id:` and `cites:` filters are in `review_steps_core`; external ids reach neither (seeds missing refs never include them, `refs=[]`). Two mutants (remove only the `cites:` skip; remove only the venue filter) each turn `OtherSources` red. Not run live with a second source. Left: N-03 (external seeds get no citing works), OpenAlex errors still not shown in the report (N-04) |
| F-02 | **fixed as far as the container goes** | `podman-compose --verbose --dry-run` passes `--cap-drop ALL`, `no-new-privileges`, `-m 8g`, `--pids-limit 512`, network `reader` only; reader network created `--internal`. Tried: from the internal network no DNS for outside names, direct IP "network unreachable", host Ollama port unreachable; a client on both networks resolves and connects. In a real `compose up` of docling, mia and searxng: `mia -> http://docling:5001/health` ok. `test_the_pdf_reader_is_shut_in` fails without the compose change. THR-022 installed by A-347. Residual: N-01 |
| F-03 | **fixed**, one edge left (N-05) | `TestReaderFallback` fails with the three product files reverted and with only the full-report line removed; removing the hand-over in `fulltext.py` fails `test_review_shared_wiring`. The reason is in the kept report record and in the `.md` file; the chat, the run report and `.tex` do not show it |
| F-04 | **fixed** | `LibraryPathOrder` fails with the fix reverted and with `review_order` ignoring the venue value. Library loads without errors; `review.search` and `ctxquality.corpus` have only version 2. The removed version 1 workflow files are not on goal/v4 or master and no code or workflow names them (only comments in spikes, handovers, a test docstring). `spikes/record_corpus.py` calls `collect()`, so it has the venue value. Left: N-02 |

## Verification matrix (S1a)

| Requirement | Evidence | Result |
|---|---|---|
| REQ-CTQ-034 to 036 | TC-CTQ-017, TC-CTQ-028 | met |
| REQ-CTQ-037, 039 | TC-CTQ-021 | met |
| REQ-CTQ-038 | TC-CTQ-021, `OtherSources` | met for OpenAlex works; not for seeds of other sources (N-03) |
| REQ-CTQ-040 | TC-CTQ-022, `LibraryPathOrder` | met |
| REQ-CTQ-041 | TC-CTQ-022 | met; see F-05 |
| REQ-CTQ-042 | TC-CTQ-023, inspection | met for the workflows; old node versions remain (N-02) |
| REQ-CTQ-043, 045 to 048 | TC-CTQ-024, 025 | met |
| REQ-CTQ-044 | TC-CTQ-026, `TestReaderFallback` | met (edge N-05) |
| REQ-CTQ-049 | TC-CTQ-025 | unit met; the review path uses its own cut (F-09) |
| REQ-CTQ-050 to 053 | TC-CTQ-018 to 020 | met |
| REQ-CTQ-054 | TC-CTQ-027 | acceptance criterion met (12 of 12); no eval criterion, suite or holdout (F-06) |
| HR-030 | TC-CTQ-028 | met |

## New findings

| ID | Severity | Finding | Destination |
|---|---|---|---|
| N-01 | medium, security, recorded | The reader can call mia: tried, `docling -> mia:8599` (a listener started in the mia container) answered 200; `mia:8585` resolves and only refused because MIA was still waiting for a model server. THR-022 names this residual risk (no login by default). Also not covered by the hardening: writable root file system, no CPU limit, one long-running service, a Docling started by hand | owner: accept (A-347 reads as acceptance) or a later task |
| N-02 | minor | `code.review_snowball@1` and `code.review_order@1` stay in the library but call the same changed functions: version 1 now fetches and counts venue values, so it no longer describes what runs. No workflow uses them; they are not on goal/v4. TC-CTQ-023 does not notice | Implement: remove them as the workflow files were, or accept |
| N-03 | minor | REQ-CTQ-038 asks for the citing works of each seed; a seed from another source gets none. Noted in the implementation log only | Plan: state the exception, or resolve the DOI |
| N-04 | minor | Errors and a used-up budget of the venue step are dropped in the library node (`code.review_snowball` returns the values only), so the order can change with nothing recorded. In the review, `report["search"]` still drops the OpenAlex errors | Implement |
| N-05 | minor | If Docling fails and pdftotext then fails or yields no text, the Docling reason is lost; `FullTextSource.notes` is read by no product code, so such a work has no recorded reason (by reading) | Implement or accept |
| N-06 | minor | `tests/test_deploy_current.py` removes only `<project>_default`, so each run now leaves a `<project>_reader` podman network. Seen: `mia-livetest-ee8eea_reader` from this run (removed); `mia-livetest-4dcc7a_reader` (created 17:07, not by this run) is still on the host | Implement |
| N-07 | minor | THR-022 is `Draft` inside a threat model still headed `Approved`; RT-010 is in no suite; the agent check does not find NFR-3 and REQ-BE-065 at goal level | owner signs again; Plan |
| N-08 | minor | No automated check that mia reaches `docling` over the new network, or that the limits are in effect; a break would silently fall back to pdftotext. Checked by hand here | Implement (stack test) |

## Known open findings (F-05 to F-11)

Still open; none found wrong. Notes: F-06, the statement that TC-CTQ-027 did not run is outdated, and the first report was wrong to call the four core-term cases unlabelled: all carry the owner's label "DevOps" of 2026-12-21, confirmed 2026-12-27 (correction added on the owner's request, not part of the verifier's run); they are in no suite. F-09, for MP-light the parts of 6000 characters are about a quarter of the context and are cut at blank lines; only a paragraph longer than that is cut hard. F-07, `A-345/installed.txt` still says `YOUR NAME`; A-347 carries a name. F-05, F-10, F-11 were not re-checked beyond reading that the code is unchanged.

## Not checked

- Transcript review by a person (agent addition F).
- VRAM and time budgets on the models; replay of recorded runs.
- A second source against the live OpenAlex API; a hostile PDF against Docling; the compose stack on NVIDIA or with the `db` and `ollama` profiles together.
- Static and security tools (see above), `refactor_check.py`, `agent_config_diff.py`, licences, documentation walkthrough, mutation testing beyond the mutants named, usability.
- The current-state deployment (not at the verified commit).

## Notes on this run

- The full unit suite contains `test_delivery_on_stack`, which starts MIA against the host's Ollama. It ran once inside the suite, possibly while TC-CTQ-027 was running, and once alone; `gemma4:12b-it-qat` was loaded afterwards. No eval or generation was requested by me.
- Containers, networks, volumes and worktrees started by this run were removed. A `podman-compose --dry-run` had created two networks and an empty folder `deploy/setup_cfg.local.json` in the goal worktree; both were removed.
