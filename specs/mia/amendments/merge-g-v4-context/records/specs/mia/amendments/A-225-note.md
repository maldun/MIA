# A-225: IF-301 v6, the header of a context graph, the field language and the eight rules of the context kind (G-V4.CONTEXT Plan, 2026-11-28)

Status: **installed by the owner (`d73f714f`, IF-301 v6 text `1dba330d`) and recorded applied at G-V4 (Joint amendments, CONTEXT's Commit `f1357d0d`); review points decided (D-641); agreed by VIEW (D-642), EDIT (D-643), the run (D-644) and CONTEXT (this goal's author); applied by the parent after RUN's merge; a joint amendment of IF-301, which is frozen at G-V4 (D-631).** Consumers to agree: VIEW, EDIT, CONTEXT, the run (G-V4.GRAPHAPI.RUN).

- Text: `A-225/IF-301-graph-tables.md`, a full copy of IF-301 v5 as RUN's A-189 draft has it (`goal/v4.graphapi.run` at `362180c7`) with the v6 changes. v5 is not merged into `goal/v4` yet, so A-225 is applied after RUN's merge; if v5 changes before then, A-225 is rebased onto it.
- From: prototype round 06 (`prototype/g-v4`, CP26 to CP29, findings 2, 3, 6, 8, 10), decisions D-632 to D-634, D-639 (F2, F6, F10) and the carry-over D-640.
- What changes (section "What changes against v5"): the header extras `categories`, `relations`, `budget` of a context graph; the field language with `fields_to_schema` and `category_schemas`; the context kind with eight rules (`header`, `step_identity`, `connection_endpoints`, `duplicate_connection`, `category`, `budget`, `source_note`, `relation`); `toolbox_id` not empty; golden 37 to 42; decision 21.
- Not in IF-301: keeping the header extras on save and read (`graph_model`, a `HEADER` per kind; prototype finding 3) is a requirement of the Workflow management (N-2.3) for CONTEXT's `requirements.md`. `change_header`, the save body with the header, restore with the rule report, and the `kinds` answer are IF-104 v3 (A-226).

## Points for the owner's review (decided as written, D-641 (1) to (4), 2026-11-28; point 5 is a check, not a decision)
1. **`header` covers categories and relations only;** the budget stays rule 5 (`budget`) of D-634, so a bad budget is one item (the D-639 row says so).
2. **One cause, one item, made consistent with ASM-14:** a step of a category the `header` rule names, and a connection whose listed relation the `header` rule names, are not named again by `category` or `relation` (golden 40). The prototype named such steps under `category` too (finding 6).
3. **`header` names every malformed part** (`categories`, `categories.<id>`, `relations`, each once), as every rule of the report does; the prototype's `header_problem` stopped at the first. `check_record("graphs")`, the Storage layer's guard, names the first part only, as every record check does.
4. **The record check of the header also refuses a bad budget** (`schema_break budget`), so the Storage layer never keeps one even if a caller skips the rule report.
5. **Empty tool:** v5 suites and stored graphs are expected to hold no step with `toolbox_id` `""`; the suite run and Deploy's preflight confirm it (as F4).
   **Checked 2026-11-28 (agent, read-only, `TYPE_SCHEMAS` tightened in-process only):** no literal or computed empty `toolbox_id` in the code, tests or shipped workflows of `goal/v4.context` and `goal/v4.graphapi.run`. Every test module touching tools, record checks or graph saves gives the same result with and without the tightening: on `goal/v4.context` 35 modules, 422 tests; on `goal/v4.graphapi.run` (v5 suites) 91 modules, 1141 tests; 0 failures, 3 skips (PostgreSQL) each time. CP26 with the tightening: 0 of 20 samples differ between the field lists and `TYPE_SCHEMAS` (2 before). Not checked: the live store (in the stopped stack); that stays with Deploy's preflight (D-639 F2, F4).

## Next
- Done: the owner decided the review points (D-641, 2026-11-28).
- VIEW, EDIT and the run agree (rows in the Joint amendments table of `goals/G-V4/goal.md`), then the parent applies it after RUN's merge.
- The contract suite for v6 (`tests/acceptance/contract/test_if_301_v6_context.py`, golden 37 to 42, the CP26 agreement check) is written in CONTEXT's Plan step 4, outside this note.
