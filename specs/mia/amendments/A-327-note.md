# A-327 – red behaviour checks TC-KOK-003 and TC-KOK-012

Plan step 4 of G-V4.KOKORO, after A-325 (IF-410 v2, IF-406 v2). Draft in `specs/mia/amendments/A-327/`, installed by `bash tools/apply_amendment_a327.sh --do` (new files only). The handover of 2026-12-14 called it "A-326"; the register skipped A-326 because that handover names it, so the number is A-327.

## What it adds (2 files)
| File | Check | Fails today because |
|---|---|---|
| `tests/acceptance/kokoro/test_kokoro_web_part.py` | TC-KOK-003 (REQ-KOK-029): the web part with an `access` that logs nobody in; three accounts with a MIA session cookie, a read and a write each: six times 401, the check asked six times, no cookie set, no file named account, session or password in the store, no import of `accounts`, `accounts_api`, `api_sessions`, `internal_auth`, `first_account` | `create_graph_v2_blueprint` takes no `access` (FOLDER T-17) |
| `tests/acceptance/kokoro/test_kokoro_trust.py` | TC-KOK-012 (REQ-KOK-042, REQ-KOK-045), two tests: (1) the hello agent's trusted transform runs (x=21 gives 42), the untrusted one is refused `untrusted`; with `trusted_code: False` the trusted one is refused `trusted_code_off`; (2) a script in the core's sandbox reaches neither 1.1.1.1:443 nor 127.0.0.1:11434 and `while True` is stopped at a 2 s budget (skipped where no sandbox exists) | no `kokoro_setup` (SEAMS T-02) |

## The owner's decision, 2026-12-19 (questionnaire; no D number, the D block is used up)
TC-KOK-012 checks **today's trust rules**: an untrusted transform does not run (`toolbox.run` refuses it); the internet rule and the budgets hold for code in the sandbox; the trusted transform runs in the agent's process. The approved scenario said the untrusted transform "runs with no internet and keeps its budgets", which today's code does not do and D-964 does not allow to change. The scenario and its row in `test-spec.md` are reworded to match (re-review by the owner).

## Validity, run on the prototype export (`prototype/g-v4.kokoro` with today's protected tests and these drafts)
- TC-KOK-012 (1): with a one-line shim of the prototype's `build` that takes `access`, the trusted transform gives 42 and the untrusted one is refused; only `trusted_code_off` fails (the setting is not built): the check can pass and can fail.
- TC-KOK-012 (2): green on this machine (bubblewrap present).
- TC-KOK-003: with a shim of the prototype's web part that takes `access` and asks it for the account, every behaviour assertion holds; the check fails only on the imports of `accounts` and `accounts_api` that T-17 removes.
- Readability check (`test_doc_check.py`): 0 errors, 0 warnings.

## Next
Checks that cannot be written yet: TC-KOK-008, 009, 010, 011, 013, 015, 016, 017 (reasons in `A-324-note.md`); then the SysML mirror (Plan step 3 of the handover).
