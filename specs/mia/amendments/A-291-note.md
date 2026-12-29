# A-291: the interfaces of N-6 with mocks and contract suites; N-6.2 is the command (G-V4.BUILDER Plan, 2026-11-29)

Status: **drafted (D-531, D-534, D-536, D-537, D-538); for the owner's install.**

- `contracts/IF-106-builder-routes.md` v0: one build route for the command and the editor (`POST /api/builder/runs`, `GET /api/builder/runs/<run>`); a build saves its accepted proposals as items and connections marked `proposed` in one new version of the chosen context graph, adds missing categories (`item`, `definition`, `fact`, each with the optional field `proposed`) and relation types to its header; refusals `unknown_format`, `no_text`, `not_utf8`, `unknown_graph`, `bad_model`; 401 and 403; no manual-entry route.
- `contracts/IF-107-builder-result.md` v0: the record of a builder run (document, flag, proposals, refused with reasons, limit, unmeasured kinds, model, version).
- Mocks: `if_106_builder_routes.py` (stateful fake, complexity 3) with its JavaScript twin `.mjs` for the editor's tests, `if_107_builder_result.py` (stub, complexity 1, with `problems(record)`); `contract.py` knows both and skips the real side ("not integrated yet").
- Suites: TC-IF-106-01 to 07, TC-IF-107-01 to 05. Run on a scratch copy of `tests/helpers` with the drafts laid over it (2026-11-29): both OK against the mocks, the real side skipped; the JavaScript twin gives the same counts.
- `decomposition.yaml`: N-6.2 renamed "Builder command" (folder `N-6.2-command`, 2 tasks, stage 1); IF-106 consumed by N-6 and N-5; its mock's fidelity rewritten.
- Install: `bash tools/apply_amendment_a291.sh` (diff), then `--do`; commit as "plan: A-291 installed".
