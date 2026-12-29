# Implementation log: G-V4.CONTEXT

Goal: G-V4.CONTEXT   Line of work: goal/v4.context   Supervision: supervised

| Task | Status | Commit | Tests green (reported) | Notes |
|---|---|---|---|---|
| T-01 IF-301 v6 in the graph tables | done | (this commit) | TC-GTB-055 to 062 (`tests/acceptance/test_context_graph_tables.py`, 8 of 8; TC-GTB-062: 0 differences on 1,527 steps, recorded counts unchanged); TC-IF-301-41, 42, 46 real side (`contract/test_if_301_v6_context.py`; 43 to 45 stay red for T-02); new `tests/test_graph_field_language.py` (11); the IF-301 v1 to v5 suites green except the registry check of `test_if_301_v4_rule_set.py` (TC-IF-301-27, the eight rules: T-02); `tests/test_graph*.py` and the RUN acceptance scripts green; unit suite (`unittest discover -s tests`) 2687 tests OK | Red as planned: `test_rules_rule_set.py` 1 (registry, T-02); `test_context_graph_model.py` 3 and TC-WFM-174 (T-03); the 30 read-backs of D-651 (TC-WFM-165, 169: 28 subtests in `test_core_save.py`; TC-WFM-177: 2), counted exactly, until T-03. Demonstrator prints `{'rule': 'schema_break', 'detail': 'toolbox_id'}` |
| T-02 The eight rules of the context kind | done (TC-RUN-049 red until A-229 is installed) | (this commit) | TC-GTB-063 to 069 (`tests/acceptance/test_context_rule_set.py`, 7 of 7); TC-IF-301-43 to 45 real side (`contract/test_if_301_v6_context.py`, 12 of 12); TC-GTB-037 and TC-IF-301-27 (the registry, `test_if_301_v4_rule_set.py` 16 of 16); `tests/test_graph_rule_set.py` 15 (4 new); the D-651 check of `tests/test_graph_model_rule_set.py` (9 of 9); the ten runs of TR-CONTEXT-007 all caught (below); unit suite 2686 tests: only the 2 read-backs of D-654 red | Red as planned until T-03: `test_context_graph_model.py` 2 (was 3), TC-WFM-174, TC-WFM-177 2, `test_core_save.py` 28 (D-651); `tests/test_graph_model_context.py` 2 subtests of `test_a_context_graph_reads_back_with_its_kind_and_history` (D-654). Red until A-229: TC-RUN-049 (D-653). Red before T-02 too (same on `goal/v4`): `test_decide_guard.py`, `test_judge_calibration.py` (ImportError, relative import). Demonstrator prints the eight names |
| T-03 The graph model keeps the header | done | (this commit) | TC-WFM-189 to 191 (`tests/acceptance/test_context_graph_model.py`, 3 of 3); TC-WFM-174, TC-WFM-177 [files], [postgres] (`test_core_context_and_history.py`, 8 of 8, no skips); TC-WFM-165, 169 (`test_core_save.py`, the 28 subtests of D-651); `tests/test_graph_model_context.py` 10 (3 new; the 2 read-backs of D-654 green); all of `test_core_*`, `test_rules_*`, `test_context_*`, the IF-301 v1 to v6 contract suites, `tests/test_graph*.py`; unit suite 2694 tests OK (4 skipped, 2 expected failures) | Red before T-03 too (same on `goal/v4`): `test_decide_guard.py`, `test_judge_calibration.py`. T-04 blocked on EDIT's Verify and Commit and Plan step 4 part 2 (handover `handover-2026-11-29-g-v4-context-t04.md`) |
| T-04 The API's context entries | done | (this commit) | TC-API-069, 070 (`tests/acceptance/test_context_api.py`, 2 of 2); TC-IF-104-28 (golden 9), 30 (golden 16), 35 (golden 17) on files and PostgreSQL (`contract/test_if_104_v3_graph_api.py`, 18 of 18, no skips); `test_edit_backend.py` 11 of 11; IF-104 v1 10, v2 33; `test_core_*`, `test_rules_*`, `test_context_*`, `test_graph_context_tables.py`, `test_view_backend.py`; IF-301 v1, v2, v4, v5, v6 suites; new `tests/test_graph_api_context.py` (4); JS unit tests 279 of 279; node acceptance and contract checks: only TC-GA-042 to 049 red (T-05, T-06, as planned); unit suite alone 2712 tests OK (4 skipped, 2 expected failures); planted defect caught (below) | Feedback, not verification. REQ-API-068 needed no new code: EDIT's `sent_graph` already takes `categories`, `relations`, `budget` when sent and keeps the stored header otherwise; T-04 made it reachable by making the context kind editable |
| T-05 Editing a context graph in the page | done | (this commit) | TC-GA-042 to 047 (`tests/acceptance/context_edit_page.test.mjs`, 6 of 8; TC-GA-048, 049 red for T-06 as planned); EDIT's page checks 13 of 13, VIEW's 15 of 15; EDIT's and VIEW's browser checks in Firefox (`test_graph_edit_browser.py`, `test_graph_view_browser.py`) 19 of 19; node acceptance and contract checks: only TC-GA-048, 049 red; JS unit tests 288 of 288 (9 new in `tests/js/graph-context-edit.test.mjs`); `check_sysml.sh` 0 errors, `check_sysml_model.py` OK; unit suite alone 2712 tests OK (4 skipped, 2 expected failures); one planted defect per requirement caught (below) | Feedback, not verification. The six page checks went green on the first run of the wired page; the defect runs show each can fail |
| T-06 The look per category, content as text | done | (this commit) | D-856 first: its unit test in `tests/js/graph-context-edit.test.mjs` red, then green; TC-GA-047 green. TC-GA-048, 049 (`tests/acceptance/context_edit_page.test.mjs`, 8 of 8); TC-GA-050 and 051 in Firefox (`test_context_browser.py`, 2 of 2); EDIT's page checks 13 of 13, VIEW's 15 of 15; VIEW's and EDIT's browser checks 19 of 19 (8 + 11); JS contract suites (IF-104 v1 7, v2 11, v3 6; IF-111 6, IF-112 10); JS unit tests 295 of 295 (7 new: 1 in `graph-context-edit.test.mjs`, 6 in `graph-context-look.test.mjs`); `check_sysml.sh` 0 errors, `check_sysml_model.py` OK; unit suite alone 2712 tests OK (4 skipped, 2 expected failures) on the second run; the first (2708 run) had two failures not of T-06: `test_checkout_untouched` saw this log and `goal.md` change while the suite ran (written during the run), and `test_delivery_on_stack` could not build its image offline (podman: "layer not known", the shared layer cache); re-run alone once, nothing edited during it; planted defects caught (below) | Feedback, not verification. No `innerHTML` or HTML label mode in `graph_app` (grep); vis-network labels stay `multi: false` |
| T-07 AC-1 end to end and the smoke check | done | (this commit) | D-858 first: its unit test in `tests/js/graph-context-edit.test.mjs` red, then green; TC-GA-047 green (`context_edit_page.test.mjs` 8 of 8); TC-GA-050, 051 in Firefox (`test_context_browser.py` 2 of 2), TC-GA-051 shown able to fail (3 planted defects, both parts); SMOKE-CONTEXT-001 on a breaking test store (lists exactly the 5 planted), a clean copy and a copy of the living MVP's store (nothing); TC-GA-032 green again after T-06's `px` radius (finding below); regress run 2: unit suite 2712 OK, acceptance only the known reds; JS unit tests 296 of 296; `check_sysml.sh` 0 errors, `check_sysml_model.py` OK | Feedback, not verification. Product changes: `copyDefinitions` (D-858), its message line, one CSS value |

## T-01 notes
- `TYPE_SCHEMAS` is now derived from `TYPE_FIELDS` (the field lists of the fixed list) with `fields_to_schema(..., closed=True)`, so the field list is the one description (HR-002, D-633). The order of the fields keeps the order of `required` of v5: a step lacking `toolbox_id` and `stop` still names `toolbox_id` (unit test).
- `header_parts(header)` gives every part rule C0 names, in order; `check_record("graphs", ...)` of kind `context` names the first, then `budget` (`budget_ok`). The member checks of v3 come first, as the v6 mock does. Both are for T-02 to reuse (`graph_rule_set.py`), so the record guard and the rule report cannot disagree.
- Reused the behaviour of `graph_context_proto.py` at `079eb7e9`, rewritten test-first (unit tests first, red on `ImportError` of `header_parts`).

## Open questions for Phase 4
- **Q-1 (stricter than the v6 mock, where the contract text is short; decided D-652: keep, A-228 drafted).** `fields_to_schema` raises `ValueError` (so `category_schemas` leaves the category out and C0 names `categories.<id>`) also for: a field whose path goes through another field (`a` text and `a.b`), a field described twice (including a field named `type`), `options` that is not a list, `above` that is not a finite number. The v6 mock accepts these and builds a schema that contradicts itself (`a` a string with properties) or that is no schema (`above` `"0"`, which `check_record` then refuses as `schema_break type` for every step). No golden example or acceptance check covers them; the contract says only that an unknown `input` is "not the field language". Proposed: record it as an interpretation in the next IF-301 amendment (and the mock's list), or relax to the mock's reading if the owner prefers.

## T-02 notes
- The five context rules read the header with the functions of the record guard (`graph_tables.header_parts`, `budget_ok`, `category_schemas`) and check a step's fit with `check_record("context_nodes", …, categories=…)`, as IF-301 C4 says, so the guard and the report cannot disagree. The header is read once per report, in `_view`, for context graphs only.
- Interpretations taken from the v6 mock where the contract is short: C4 to C7 meet a step or connection that is not an object as one with empty data, named by `str()` (unit test); an unlisted relation is named whatever its ends (unit test); the ends of a listed one are judged only when both are steps of categories with a schema.
- **Finding (D-653, A-229 drafted):** importing `graph_tables` breaks TC-RUN-049 (REQ-RUN-047: the rule set imports only the standard library, networkx and `graph_run`). The owner chose to widen the boundary to `graph_tables.py` and `graph_rules.py` with jsonschema and referencing; staged test green against this commit; installed by the owner (`bash tools/apply_amendment_a229.sh --do`), then the generated requirement block of `architecture.sysml` is regenerated (`python3 -I tools/gen_node_requirements_model.py .`).
- **Finding (D-654):** 4 tests of `tests/test_graph_model_context.py` were refused under the eight rules (no categories, relations, source notes); their graphs now carry a header and source notes. Its exact read-back (2 subtests) is red until T-03 keeps the header.
- A first unit-suite run failed `test_checkout_untouched` on `mia.log`: my acceptance loop ran at the same time and appended to it. Alone it is green (1 test, 93 s).

### TR-CONTEXT-007: the ten planted-defect runs (2026-11-29)
`python3 tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/tr-context-007-defects.json --python <venv mia312>`; checks: `tests/acceptance/test_context_rule_set.py`, `tests/acceptance/contract/test_if_301_v6_context.py`. Every file restored after each run. No defect NOT CAUGHT.

| Run | Defect | Failing checks (besides the registry check TC-GTB-063 for runs 1 to 5) |
|---|---|---|
| 1 | rule `header` removed from the context entry | TC-GTB-064, TC-GTB-069 (4 subtests), TC-IF-301-44 |
| 2 | rule `category` removed | TC-GTB-064, 065 (3 subtests), TC-IF-301-43, 45 |
| 3 | rule `budget` removed | TC-GTB-066 (6 subtests), TC-IF-301-43 |
| 4 | rule `source_note` removed | TC-GTB-064, 067, TC-IF-301-43 |
| 5 | rule `relation` removed | TC-GTB-068 (2 subtests), TC-IF-301-43 |
| 6 | `header` exception: a `fields` that is no list is also named as `categories.<id>` (in `graph_tables.header_parts`) | TC-GTB-069 |
| 7 | `category` exception: a step of a category C0 names is named again | TC-GTB-064, 065, TC-IF-301-44 |
| 8 | `budget` exception: a boolean counts as a number | TC-GTB-066 |
| 9 | `source_note` exception: a note of only white space counts | TC-GTB-067 |
| 10 | `relation` exception: the ends of a listed relation are judged while C0 names `relations` | TC-GTB-068, TC-IF-301-44 |

For `budget` and `source_note` there is no "one cause, one item" exception in the text; runs 8 and 9 remove the subtle condition of each rule instead (a boolean is not a number, REQ-GTB-070; white space is no note, REQ-GTB-071). For Phase 4: whether that reading of TR-CONTEXT-007 holds.

## T-03 notes
- `CONTEXT_HEADER = ("categories", "relations", "budget")`, each stored and read only when the graph has it (ASM-15, REQ-WFM-170's "reads without the three keys"); one helper `_header(graph, kind)` for the trial header of `_first_refusal`, the header of `_write` and `read_graph`. A workflow graph keeps its three fields (unit test with a stray `budget`).
- The context step check of `_first_refusal` passes `categories=graph_tables.category_schemas(graph)` (REQ-WFM-171), the same function the rule `category` uses.
- Reused the behaviour of `ContextGraphModel` of round 06, not its code.

## Open questions for Phase 4 (T-03)
- **Q-2.** TC-WFM-191 was green after T-02 already: the rule `category` refuses the step before the model's record check runs, so the model's own check with the graph's categories is not reachable through `save_graph`. Its unit test calls `_first_refusal` directly. Is that enough evidence for REQ-WFM-171's "check each step against the categories of that graph's header", or is the rule report the check the requirement means?

## Merge of `goal/v4` after EDIT (2026-11-29, `4d48f26c`)
- Conflicts: `graph_model.py` `read_graph` (EDIT's `_member_tables`, `_pinned`, `member(tables, pin)` and kind line kept; T-03's `_header` in the return), two doc blocks of `architecture.sysml` (both sides kept; model block regenerated, 792 node requirements; `check_sysml.sh` 0 errors, `check_sysml_model.py` OK). `deferred.md`, `review-log.md` merged cleanly; no protected file conflicted.
- Checks after the merge (feedback): `tests/test_graph*.py` 19 modules OK; `test_context_*`, `test_core_*`, `test_rules_*` 10 modules OK; IF-301 v1, v2, v4, v5, v6 OK; IF-104 v1 10, v2 33 OK; node suite 346 pass, 0 fail, 29 skipped; unit suite 2708 OK (4 skipped, 2 expected failures).
- Red as planned (D-655) until Plan step 4 part 2: 11 cases of the IF-104 v3 contract suite and TC-API-075; one cause, EDIT's fixture `ctx.one` without a context header and source notes, refused by the eight rules (golden 13 "before CONTEXT's merge" vs golden 16).

## T-04 notes
- `graph_profiles._CONTEXT` is REQ-API-067's entry (`editable` true, `types_from` `"header"`, `node_types` [], `node_fields` [source], `connection_fields` [relation, source]; labels and messages of round 06). `CONTEXT_LATER` (REQ-API-072's reason) is gone with it: no caller was left. The workflow profile is unchanged.
- REQ-API-068: the route already fills missing header keys from the newest stored version (`GraphReader.sent_graph`, EDIT's T-02: stored header, then the sent `description` and header fields of the stored kind). No change; TC-API-070's versions 2 and 3 pass through it.
- TD-120's target (D-656): `GraphModel.record_refusal(graph)` is a public wrapper of `_first_refusal` (the same `graph_tables.check_record` with `category_schemas` of the graph's own header); it answers None for a kind without member tables (A-230 stand-in note: `demo.one` answered 500) and for the fake tables. Route 8 (`GraphWriter.check`) calls it only when the rule report is empty (D-657, Q-5) and adds `refused: {rule, detail}`; otherwise the answer is unchanged.
- **TD-120's checks:** TC-IF-104-35 (golden 17, files and PostgreSQL) and the TD-120 part of TC-API-070 (plan.b with an empty tool); the page part is TC-GA-043 (T-05). Its record in `deferred.md` stays `open` and closes (`done`) at CONTEXT's merge, as A-230 states.
- **REQ-WFM-171 through the API (answer to T-03's Q-2, for Phase 4):** route 8 now runs the model's record check itself, so the context step check with the graph's own categories is reachable through the API, but only when no rule is broken; with the eight rules a context step that breaks its category is named by the rule `category` first (TC-API-070's `t.ice`), so the API path shows REQ-WFM-171's refusal for workflow steps (TC-API-070, golden 17) and would show it for a context step only where rule and record check disagree. The direct unit test of T-03 stays the evidence for the context side.
- New unit tests `tests/test_graph_api_context.py`: `record_refusal` names what the save refuses; a kind without member tables (registry patched with `demo`) gets 200 `{"rules": []}`; a broken rule hides the refusal; the context entry has no reason.

### T-04 planted defect (2026-11-29)
`python3 tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/t04-defects.json --python <venv mia312>`: route 8 without the record check (`refused = None`). Caught by TC-API-070, TC-IF-104-35 [files], TC-IF-104-35 [postgres]. File restored.

## T-05 notes
- `edit-model.js`: `profileFor(profile, working)` turns a profile with `types_from: "header"` into one with the working copy's categories as step types (header order, name or ID, start content `{type}`, the category's fields then `node_fields`); any other profile is returned unchanged, so the workflow editor is untouched. The text fields of such a profile get `multiline: true`, which `edit-panel.js` makes a textarea (D-659); numbers stay inputs, the relation a select. `relationsBetween` and `connectionFields` replace a choice of the list `relations` by the relations the two ends allow (an existing connection keeps its stored relation choosable, as EDIT's `choiceOptions` keeps any stored value). `workingCopy(graph, profile)` holds the header fields the graph has; `setHeader` and `copyDefinitions` give one `change_header` entry per changed field, so undo, the check and Keep work as for a step change.
- `editor.js`: the type choice and the relation choice are recomputed on every render and when the ends change (also by `connect`); `[data-connect-note]` exists only for a header profile; the header part (`edit-panel.js` `headerPart`) sits after `connect`, before `form`; the header text follows the working copy (undo, copy) and keeps refused text with its message until the header changes; `copyDefinitions(fromGraphId, categoryIds, relationNames)` reads the other graph through route 4 and the copy sources are the other graphs of the same kind from route 3. Route 8's `refused` (D-656) is shown as `[data-refused]` in place of "No rule is broken." and withholds Keep with EDIT's note; this is EDIT's render path, changed by two conditions only.
- Not touched: `viewer.js`, `drawing.js`, `app.js` (REPLAY's T-02), `api.js` (the routes needed were there), the backend, protected material.
- Reused the behaviour of round 06 (`profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions` at `079eb7e9`), rewritten test-first; where REQ-GA-051 differs from round 06 (a definition the header has is named, not an error) the requirement wins.

### T-05 planted defects (2026-11-29)
`python3 tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/t05-defects.json --python <node-check>`, where `<node-check>` is a 4-line wrapper that runs `node --test "$1"` and prints `FAIL: <TC id>` per `not ok` line (the tool reads unittest output only). TC-GA-048, 049 fail in every run because they are red before T-06. Every file restored. No defect NOT CAUGHT.

| Defect | Caught by |
|---|---|
| REQ-GA-046: the step types from the stored graph, not the working copy | TC-GA-042 |
| REQ-GA-047: a category's step without the profile's node fields (no source note) | TC-GA-043 |
| D-656: Keep offered beside a record refusal | TC-GA-043 |
| REQ-GA-048: relations not filtered by the ends | TC-GA-044 |
| REQ-GA-049: the header text does not follow the working copy (undo) | TC-GA-045 |
| REQ-GA-050: header text with another key is taken | TC-GA-046 |
| REQ-GA-051: a category the header has is copied again | TC-GA-047 |

## Open questions for Phase 4 (T-05)
Behaviour the page now has that no requirement states (P25); CONTEXT has no decision number left, so these wait for the owner:
- **Q-3.** A category or relation asked for in the copy that the other graph does not have is named ("Not in ctx.other: x."); nothing is added for it. REQ-GA-051 names only what the header already has.
- **Q-4.** A relation is copied even when the header lacks one of its categories (round 06 refused it); the rules `header`/`relation` then speak. Copy the categories along, refuse, or keep as is?
- **Q-5.** The header text accepts any JSON object of the three keys (a key left out removes that field from the working copy, as in round 06); what the fields hold (a `categories` that is no list) is left to the rule `header`, not refused beside the text. REQ-GA-050 says "an object of the three fields"; this reads it as "no other key".
- **Q-6.** User-visible words chosen here: the header part's labels, the change list word "changed header field" for `change_header`, "Already in this graph: ..." for the copy, and the message texts of a refused header text.

## T-06 notes
- **D-856 (first step):** `copyDefinitions` (`edit-model.js`) brings along every category a copied relation names in `from`/`to` that the working copy lacks (by ID, as the relation names it), taken from the other graph and returned as `brought`; the copy message (`editor.js`, one line) adds "Brought along for the relations: <IDs>.". A category asked for by name is not brought twice; an end the other graph does not define either is left to the rules.
- **Look (REQ-GA-052):** `context-look.js` `LOOK`: claim box `--accent-text`, source database `--ok`, topic ellipse `--warn`, default box `--text-muted` (existing tokens; shapes vis-network draws with the label inside). `step-marks.js` `lookOf(step, graph, look)` gives shape, colour and the category's name (its ID when the header lacks it); `adapter.js` `pictureOf` uses it only for `kind: context` (default `look = LOOK`), label `<ID>\n<category name>`, no marks; a workflow graph's picture is unchanged (unit test). `drawing.js`: one new function `categoryColour` called from `visNode`, which sets the border to the token's resolved colour and width 2 for a node with `color` (a context step only), and `tokens()` gains `look` (a token resolved once per scheme, so a light/dark change recolours).
- **Legends (REQ-GA-053, D-658):** new `graph_app/legend.js` (`legendOf`, `showLegend`): a context graph lists the categories of its steps in header order, then categories its steps use that the header lacks (default look, ID as name); a workflow graph lists data, transform, master as used, with `kindOf`'s word and shape, no colour; another kind: none, the place hidden. Its place: `ul[data-legend]` in the picture area after the drawing (`viewer.js`), filled in `draw()` and `drawWorkingCopy()`, emptied on a 401; `graph.css` sets it over the picture's lower left corner with a swatch per shape.
- **Text (REQ-GA-054):** legend names through `createTextNode`, the swatch colour is a token name of the page's table only; labels stay plain text (`font.multi: false`); no `innerHTML` anywhere in `graph_app` (grep).
- **Shared modules changed (REPLAY changes `drawing.js`, `viewer.js`, `app.js` in parallel):** `drawing.js` (the function `categoryColour`, its one call in `visNode`, `look` in `tokens()` with the helper `once`), `viewer.js` (import of `legend.js`, the `legend` element and its place in the picture area, three `showLegend` calls), `adapter.js` (the `look` argument and the context branch of `pictureOf`), `step-marks.js` (the new export `lookOf`), `graph.css` (the legend rules at the end), `editor.js` (the copy message line, D-856). Not touched: `app.js`, the backend, protected material.
- Free test changed: `tests/js/graph-app-files.test.mjs` lists `legend.js`.
- `specs/mia/architecture.sysml`: the part `contextEditing` names T-06's modules (status stays `partly` until T-07).

### T-06 planted defects (2026-11-29)
Each planted by hand on a backup copy and restored (checksum compared).

| Defect | Caught by |
|---|---|
| D-856: the categories a copied relation needs left behind (`bringAlong` not called) | the new unit test of `graph-context-edit.test.mjs` (TC-GA-047 stays green, as expected: it copies the categories itself) |
| REQ-GA-053, D-658: the workflow legend left out (`legendOf` returns null for every kind but context) | TC-GA-049 |
| TR-CONTEXT-009: the legend item's name set with `innerHTML` (the category name, one field of the header) | TC-GA-050 in Firefox, for all four markup payloads (the legend text no longer holds the payload; the `img` payload left the text empty) |

## Open questions for Phase 4 (T-06)
Behaviour that no requirement states (P25):
- **Q-7.** The look table's shapes and colours (claim box, source database, topic ellipse, default box; existing tokens `--accent-text`, `--ok`, `--warn`, `--text-muted`) and that the colour is the step's border (width 2), not its fill, so the text keeps the contrast of every other step. To be judged by the owner in Validate.
- **Q-8.** A category a step uses that the header lacks is listed in the legend after the header's categories, with the default look and its ID as name (REQ-GA-053 says "each category of its steps (header order)").
- **Q-9.** The legend sits over the picture's lower left corner (at most 45 % wide, 40 % high, scrolls); its words for the workflow kinds are `kindOf`'s ("data", "processing", "loop-controlling").
- **Q-10 (D-856).** A copied relation brings a missing category by the ID it names; if the header has a category of the same name under another ID, the copy adds a second category with that name (the rule `header` decides whether that is allowed). The message words "Brought along for the relations: ..." are unspecified text.

## T-07 notes
- **D-858 (first step):** `copyDefinitions` (`edit-model.js`, `bringAlong`) no longer brings a category a copied relation names when the working copy's header has a category of the same name under another ID; it is named in the new answer field `clashes` (`{id, name, as}`), nothing is added for it, and the relation itself is still copied (it waits for the owner, as D-858 says; the rules `header`/`relation` speak). The copy message (`editor.js`, the same line as D-856) adds "Not brought along: <id>, this graph has the name <name> as <ID here>." per clash. Unit test first (`tests/js/graph-context-edit.test.mjs`, red on `clashes` undefined, then green); TC-GA-047 green (8 of 8 of `context_edit_page.test.mjs`).
- **TC-GA-051** passed before T-07 (at T-06) and passes now (Firefox, `test_context_browser.py` 2 of 2); shown able to fail below. No difference found, so no product change for it.
- **Finding (regress, T-06's):** `tests/acceptance/test_graph_view_files.py` TC-GA-032 (REQ-GA-015, styles from the tokens) red on this branch, green on `goal/v4`: T-06's legend swatch had `border-radius: 2px` in `graph.css`. The failing check is the existing protected TC-GA-032 (no new test needed); fixed to `border-radius: 20%` (relative, no token bypass); TC-GA-032 green, JS unit tests 296 of 296. T-06 had run VIEW's node page checks, not this Python file check.
- `specs/mia/architecture.sysml`: the part `contextEditing`'s doc names D-858; its `@Implementation` status left at `partly` (no Status edits in this session; for Verify/Commit to set `built`). `check_sysml.sh` 0 errors, `check_sysml_model.py` OK.

### T-07 planted defects (2026-11-29)
D-858, by hand on a backup copy, restored (checksum compared): the name clash check off (`const same = false && …` in `bringAlong`) -> caught by the new unit test of `graph-context-edit.test.mjs`; TC-GA-047 stays green, as expected (it copies no relation into a name clash).

TC-GA-051: `python3 tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/t07-defects.json --python <venv mia312>`; every file restored; no defect NOT CAUGHT.

| Part | Defect | Caught by (failing assertion) |
|---|---|---|
| AC-1 | the page's Restore sends `version + 1` (restoring version 1 restores version 2, no version 3) | TC-GA-051: "the status bar does not show 'version 3'" |
| rule graphs | the refused restore of `rule.budget` checks the graph without its relations | TC-GA-051: `differences` not empty (`budget`: restore names `relation` beside `budget`) |
| rule graphs | a refused restore of every `rule.*` graph drops the restored version's header fields | TC-GA-051 |

### SMOKE-CONTEXT-001 runs (2026-11-29, on copies only, `tests/smoke/smoke_context.py --files DIR`)
Stores built by a scratch script (not committed): sound graphs saved through `GraphModel` (`ctx.lookup`, `ctx.one` v2, `plan.b`, `plan.sound`), broken ones as a sound version 1 plus a raw version 2 written around the checks (`put_raw_context`, `edit_fixtures.put_raw_version`). Every store's file checksums equal before and after each run (nothing written).

| Store | Graphs | Result | Listed |
|---|---|---|---|
| test store that breaks it (5 broken + 4 sound) | 9 | red, exit 1, "5 graph(s) found" | exactly the five planted: `ctx.edgenote` no source note on e1; `ctx.nocat` no categories; `ctx.stepnote` no source note on c.boil; `plan.emptymaster`, `plan.emptytool` empty toolbox_id on step.b |
| clean copy (the 4 sound graphs) | 4 | green, exit 0 | nothing |
| copy of the owner's data: the living MVP's data volume `mia-live-data-7752f431-20261129-212129`, its `db` folder copied into scratch with `podman unshare cp -r` (read only on the volume; the files belong to the container's user), then `graph_store_transfer.move_store` into a fresh folder (26 records copied); both copies checked | 1 | green, exit 0 | nothing |

The live volume `mia_mia-data` was not touched; no mia-live container was started, stopped or refreshed. **Note for the owner (not a finding of the rules):** the living MVP's store holds a single graph (`verify.single`, workflow); it is no copy of the owner's graphs in `mia_mia-data`, so this run says nothing about them. Deploy's run on the target before the release (TR-CONTEXT-010) stays the one that checks the live store.

### Regression set
Two runs of `bash tools/regress.sh --out <scratch> --base goal/v4` (no other regress.sh running; no podman cache error).
- Run 1 (before the `graph.css` fix): unit suite 2712 tests, 1 error: `test_chat_review` `test_the_status_says_waiting_while_a_question_is_open`, an `OSError: Directory not empty` in its `tearDown` (`tempfile` cleanup race, not of T-07; the module alone 8 of 8 OK); acceptance not OK: `test_decide_guard.py`, `test_judge_calibration.py` (known) and `test_graph_view_files.py` (TC-GA-032, the finding above; green on `goal/v4`). Against `goal/v4`: CONTEXT's six acceptance scripts new and OK; `test_graph_loader.py`, `test_rules_rule_set.py`, `test_run_graph_order.py`, `test_stored_graph_run.py` red on `goal/v4` (the eight rules not there), OK here; `test_tiny_profile.py` exists only on `goal/v4` (TINY merged after this branch left it).
- Run 2 (after the fix, nothing edited during it): unit suite 2712 tests OK (4 skipped, 2 expected failures); 89 acceptance scripts, not OK only the known reds `test_decide_guard.py`, `test_judge_calibration.py` (AttributeError `behaviour.FUNCTIONS`, red on `goal/v4` too).
- Also: JS unit tests 296 of 296; node acceptance and contract checks 76 pass, 0 fail, 30 skipped.

## Open questions for Phase 4 (all of CONTEXT, collected at T-07)
- **T-01 Q-1** (D-652, A-228 drafted): `fields_to_schema` stricter than the v6 mock (a field path through another field, a field described twice, `options` no list, `above` not a finite number); A-228's install or relaxing is the owner's.
- **T-02, TR-CONTEXT-007's reading:** for `budget` and `source_note` there is no "one cause, one item" exception in the text; runs 8 and 9 removed the subtle condition of each rule (a boolean is no number, white space is no note) instead. Does that reading hold?
- **T-03 Q-2 / T-04, REQ-WFM-171's path:** the model's context step check with the graph's own categories is not reachable through `save_graph` (the rule `category` refuses first); through route 8 it runs only when no rule is broken. The evidence for the context side is T-03's direct unit test of `_first_refusal`. Enough for REQ-WFM-171?
- **T-04, `record_refusal`:** the public `GraphModel.record_refusal` (route 8's record check, TD-120's target) is not yet in `architecture.sysml`'s operation listing of the graph model.
- **T-05's readings, accepted by D-857** (Q-3 "Not in <graph>: x.", Q-5 header text keys, Q-6 the visible words): listed for Verify as interpretations; Q-4 decided by D-856 (copy brings categories along).
- **T-06's readings, accepted by D-858** (Q-7 the look table and the colour as the border, Q-8 the header-less category last in the legend, Q-9 the legend's place and words, Q-10 decided: built in T-07).
- **T-07, new unspecified text (P25):** the clash message "Not brought along: <id>, this graph has the name <name> as <ID here>."; and that the relation itself is still copied when one of its categories clashes (D-858's "the relation then waits for the owner" read as "copied, its end left to the rules").
- **T-07:** `contextEditing`'s `@Implementation` status in `architecture.sysml` still `partly`; this session edits no status.
