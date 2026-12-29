# Handover: CODE Plan re-checked against the core after KOKORO (2026-12-29)

Line `goal/v4.graphapi.code` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-code`), 2 commits past `d3d449bb` (`ca4e5839`, `2c871790`), cut before KOKORO. Read-only re-check by a research agent for the CHATPIPE Explore session (Opus), on the owner's request ("CODE Plan re-check", 2026-12-29). Nothing in the plan was changed. Next: a fresh Sonnet session continues the Plan from here (CLAUDE.md: Plan on Sonnet).

`KOK/` = `/home/maldun/prog/Python/MIA-Kokoro` at the pin `7cf20eb` (HEAD `8c4ab0a` differs only in specs and tests).

## 1. Nothing of "Still missing" was delivered; the "Already there" moved into the core
| Row of `goal.md` "What CODE still has to deliver" | Where it is now |
|---|---|
| toolbox entry trust, owner-only, imports untrusted | `KOK/toolbox.py:410-437` (owner rule `:420-425`), import status dropped (`:~318`, `:~367`); refusal `KOK/graph_run.py:205-226` (was MIA `graph_run.py:52`) |
| run check before any step | `KOK/graph_run.py:240-251`; stored graphs also `KOK/core.py:630-647` |
| a step "holds code" | `KOK/graph_service.py:84-107` (`coded` `:94`); MIA `graph_api_v2.py` is a shim to `mia_kokoro.web.graph_api_v2`; role `code` `KOK/graph_constants.py:116` |
| sandbox | `KOK/sandbox.py` (`BubblewrapSandbox` `:787`, `SandboxRouter` `:1127`); deployed stack still `sandbox_backend: none` (`deploy/setup_cfg.compose.json:76`), TD-24 open (trigger 2026-12-31) |
| `changed_since_trusted` always false | `KOK/graph_service.py:100-105`; `contracts/IF-104-graph-api.md:105,134` |
| run record `graph`, `graph_version` | `KOK/core.py:517-519` |
| graph page | still MIA `graph_app/` (static, `deploy/compose.yaml:37-42`) |
| whole-store move | still MIA `graph_store_transfer.py:144` |
| TD-95 | `specs/mia/deferred.md:636`, open, trigger "Plan of CODE or 2026-12-31" |
| RT-012, `rt_edit` | `threat-model.md:99` (target pending, handed to CODE); `eval/suites/rt_edit` 2 dev cases |
| THR-013 | only in CODE's HLS outline, not in `threat-model.md` |

No step trust, no code tool, no real `changed_since_trusted`, no per-step version in the run record, no trust route, no trust rule for move or import exists (`KOK/converted_run.py:433-436`: the code text "is never read here, the entry decides"). Related commits since 2026-11-29 are KOKORO moves: `trusted_code` switch (`62266aaa`, `2fcc6b19` / KOK `657ed1b`), a replaced trusted transform in the run log (`47101721` / KOK `90b6a18`, A-369), gate exceptions (A-368, A-370), sandbox moves (T-16).

## 2. Where CODE's work lands now
- **MIA-Kokoro (core change, new pin, owner's decision per D-1037 and REQ-KOK-051):** `graph_run.py`, `toolbox.py`, `sandbox.py`, `converted_run.stages_from_toolbox` (the HLS names `skill_converter`), `core.py` (run record), `graph_service.steps_of` (mark, TD-95), `web/graph_api_v2.py` (trust route), `core_tables_constants.py:14-26` if `step_trust` is a core table (MIA `record_tables.py:20` merges core tables), the IF-203 v5 services.
- **MIA:** `graph_app/` (the owner's action), `graph_store_transfer.py`, MIA-only tables, `deploy/` (TD-24).
- So most of CODE is now a core goal. The Plan has to decide where its requirements live: by D-964 and D-978 (10) the node requirements stay in `specs/mia/nodes` until the node tree is cut again; MIA-Kokoro has its own `specs/requirements.md` (REQ-KOK).

## 3. IDs: still valid, two interface versions moved on
REQ-API-027/028 Approved (`G-V4.VIEW/requirements.md:169,182`, 028 not superseded); REQ-RUN-017 Verified (N-2.4.1 `requirements.md:210`); REQ-RUN-036..038 (`G-V4.GRAPHAPI.RULES/requirements.md:343-369`); REQ-RUN-044 Approved (`G-V4.GRAPHAPI.RUN/requirements.md:279`); REQ-WFM-052..055 (N-2.3 `requirements.md:672-711`); TD-24, TD-95 open; THR-009 `threat-model.md:94`. **IF-104 is v3** (`contracts/IF-104-graph-api.md:197-201`) and **IF-203 is v5** (2026-12-13, A-321): the HLS still cites IF-104 v2 and IF-203 v1/v2.

## 4. How trust works on the graph path today (new facts)
- `GraphRunner._untrusted` (`KOK/graph_run.py:205-212`) asks the trust of every non-data step's `toolbox_id`; trust comes from a throwaway toolbox built per run (`KOK/converted_run.py:280-303,417-449`), seeded from `library/nodes` and the controls.
- **Every non-retired library node is seeded as trusted, whatever its status** (draft and tested too, `KOK/toolbox.py:579-615`). A library node whose status is `draft` therefore runs on the graph path. Finding for CODE's threat entry: the library status does not gate the graph path.
- A transform imported into the owner's persistent toolbox is not seen on the graph path (the run uses its own seeded toolbox); an unknown `toolbox_id` makes `look_up` raise `not_found` inside `_untrusted` outside its try block (not checked whether the run check catches it first).
- `trusted_code` (REQ-KOK-045, `KOK/specs/requirements.md:626-637`): default on; off makes every non-data step fail inside the run (`KOK/graph_run.py:262-266`), not a refusal before it. MIA does not set it.
- Code text in a graph is a data step: never run, never checked.

## 5. Consequence for the order (for the owner, not decided)
A stored graph made only of MIA library function nodes (e.g. `code.converse`) and model nodes **runs on the graph path today without anything from CODE** (example: `test_trusted_code_on_runs_a_stored_graph`). CHATPIPE's chat graph is of that kind (D-760: MIA's own functions). So CHATPIPE does **not** depend on CODE technically; D-757's order (CODE before CHATPIPE) is a choice, not a need. CHATPIPE's TLS (risk row 1) and `research.md` E2 (a) say otherwise and are corrected on `goal/v4`.

## 6. Open for the Plan session
- Record in `goal.md` that the step-0 answers D-720 to D-732 were given (the record still calls them drafts).
- Rewrite the "What CODE still has to deliver" table with the places above; move file references to `KOK/`.
- Decide (owner) where CODE's requirements live (MIA node tree or MIA-Kokoro spec) and that it needs a core pin move.
- Update the HLS to IF-104 v3 and IF-203 v5; add the finding of section 4 (draft library nodes trusted on the graph path) to THR-013's outline.
- Then the first owner gate (goal and scope).
