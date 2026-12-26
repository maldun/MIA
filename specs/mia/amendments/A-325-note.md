# A-325 – IF-410 v2 (one access object) and IF-406 v2 (`trusted_code`)

Plan, G-V4.KOKORO. Draft in `specs/mia/amendments/A-325/`, installed by `bash tools/apply_amendment_a325.sh --do`. Carries decisions 2 and 3 of the owner of 2026-12-14 (`A-324-note.md`; no D number yet, the D block is used up).

## What it changes (5 files)
| File | Change |
|---|---|
| `contracts/IF-410-access-check.md` | v2: the agent hands one object `access` (`account_of(request)`, `is_owner(account)`); `create_graph_v2_blueprint(backend, store, access, allowed_origins, *, live=None, log=None)` and `create_builder_blueprint(backend, access, allowed_origins, build=None)` take it in place of `is_owner` and the session lookup (`g.account`); no accounts module, account, password or session in the web part (REQ-KOK-029); `create_app` is MIA's composition (K-mia). Operations, errors, examples unchanged. Version history added |
| `contracts/IF-406-core-setup.md` | v2: `build(..., access=None)` in place of `is_owner`; `Services.access`; setting `trusted_code` (default `True`; `False` refuses every trusted transform, REQ-KOK-045); error row `ToolboxError("trusted_code_off")`; golden example 4. Version history added |
| `tests/helpers/mocks/if_406_core_setup.py` | `access=None` (default: nobody logged in, nobody owner); keeps `trusted_code`; the refusal itself is checked on the real core (TC-KOK-012) |
| `tests/helpers/mocks/if_410_access_check.py` | docstring v2 only (the mock already is one object with both operations) |
| `tests/helpers/kokoro_core.py` (A-324) | `build(..., access=None)` hands `access` to the set-up; `is_owner` alone is wrapped into `Access`, so `test_kokoro_edit.py` stays as written |

IF-104 needs no change (HTTP only). No suite changes: the IF-406 and IF-410 suites hold as they are.

## Checked on a scratch copy (HEAD `e15c13ba` with the drafts laid over)
- IF-406 and IF-410 suites OK (real side skipped with its reason); IF-401..411 all OK.
- KOKORO behaviour checks: the same failing set as without the drafts, each naming its missing part (`kokoro_setup`, `agent_registry`, `graph_edit`) or the scan's findings.
- The prototype's `kokoro_setup.build` still takes `is_owner`; with this helper it fails there until SEAMS T-02 builds `access` (IF-406 v2).

## Next
A-326: red tests TC-KOK-003 (a web part with an `access` that denies everything) and TC-KOK-012 (hello agent, untrusted and trusted transform, `trusted_code: False`).
