# Prototype report: G-V4, round 06 (G-V4.CONTEXT, MVP)

Status: Prototype (reviewable draft, no product guarantees until parts are `real`) · Location: `specs/mia/goals/G-V4/prototype/rounds/06/` · Code: worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4`, branch `prototype/g-v4`
Scope: the step-0 decisions of G-V4.CONTEXT (D-630 to D-638) tried once before its requirements (`run.md`, authorized by the owner 2026-11-28) · Budget: 5 checkpoints of about an hour · State: CP26 to CP29 done; CP30 is this report and `validation.md`, for the owner

## Question
Does the design decided at CONTEXT's step 0 work end to end, and what must Plan write down? The design: each context graph carries its own categories, relations and budget in its header, re-used by copying (D-632); a category is described by CP21's field list, and the JSON schema the store checks is derived from it (D-633); the context kind has seven rules (D-634); round 05's editor edits a context graph (EDIT builds the real core later, D-631).

## Hard requirements (top-level only)
FR-75 of `specs/mia/goals/G-V4.CONTEXT/top-level-spec.md` (fingerprint `aee3c554e186`), OC-1 of `specs/mia/goals/G-V4.CONTEXT/goal.md`, AC-1.

## What was built
- **Merge of `goal/v4.context`** (`b57fd767`) into `prototype/g-v4` (`fde2ef73`), so the round has D-630 to D-638 and the amended specs. Product modules (`graph_model.py`, `graph_tables.py`, `graph_rule_set.py`, `storage.py`) are not changed by this round; `graph_context_proto.py` wraps them.
- **CP26: the header** (`graph_context_proto.py`, `proto_checks/cp26_check.py`, 18 checks).
  - A context graph's header holds `categories` (ID, name, field list), `relations` (name, allowed source and target categories) and `budget`. `ContextGraphModel` keeps them, and reads them back per version.
  - `fields_to_schema` turns a field list into a JSON schema. The store's node check is fed from the header (`check_record("context_nodes", …, categories=…)`), not from the caller.
  - A header that is not well formed is refused as `schema_break`, naming the part (`categories`, `categories.<id>`, `relations`).
- **CP27: the seven rules** (`graph_context_proto.report`, `proto_checks/cp27_check.py`, 25 checks).
  - The order is `step_identity`, `connection_endpoints`, `duplicate_connection` (the product's), then `category`, `budget`, `source_note`, `relation`.
  - The check route, the keep route, the copy route and the save path all ask the same rules. The kinds answer lists all seven.
- **CP28: one context graph in round 05's editor** (`graph_profiles_proto.py`, `graph_app_v2/edit-model.js`, `app.js`, `index.html`).
  - The kinds answer marks `context` as editable with `types_from: "header"`. `node_fields` adds the source note to every category's fields. The connection fields are a `relation` (choice, `list: "relations"`) and the source note.
  - The page's `profileFor` builds the node types from the open graph's categories. `relationsBetween` offers only the relations allowed between the two chosen steps.
  - Checks: `cp28_check.py` (20 checks, API) and `cp28.test.mjs` (9 checks).
- **CP29: the category list itself** (`edit-model.js` `setHeader`, `copyDefinitions`; `edit-panel.js` `renderHeaderEditor`).
  - The header is edited as JSON text in the working copy, and categories and relations are copied in from another context graph. Both go through undo, the live rule check and keep, like any other change.
  - There is no extra route: a copy is a change of the working copy.
  - Checks: `cp29_check.py` (19 checks), `cp29.test.mjs` (5 checks).
- **Browser walk** (`proto_checks/cp28_browser.py`, headless Firefox through Playwright, 14 checks). It follows AC-1 in the real page:
  - open `ctx.lookup`, Edit, add a claim, see `category` and `source_note` named, fill the form, see every rule hold;
  - see that no relation is offered from a topic to a claim and only `about` from a claim to a topic; add the connection;
  - keep as version 2; copy the category `person` and the relation `knows_about` from `ctx.other`, keep as version 3;
  - restore version 1 as version 4.
  - Screenshots: `cp28-editing.png`, `cp29-header.png`.

## Findings
1. **The design works end to end.** AC-1 runs in the page, and every rule is named while editing and on keep, with nothing written on a refusal. OC-1 holds in the prototype: same versions and restore as a workflow graph, and every structural, category, budget, source and relation rule refused with its name.
2. **One description holds, with one difference for Plan.**
   - Round 05's field list does not give the same answers as `TYPE_SCHEMAS`. Before this round, 4 of 20 samples differed: the workflow types are closed in `TYPE_SCHEMAS`, and the field list lacked `task`. CP26 adds `closed: true` per workflow type and a `task` field (JSON object).
   - Two samples still differ, both an empty tool (`toolbox_id: ""`): the stored schema accepts it, while the field list's `required` refuses it.
   - **For Plan (IF-301):** either tighten `TYPE_SCHEMAS` (`minLength: 1` for `toolbox_id`), so a processing step without a tool can no longer be stored, or let `required` in the field list mean "present" only. The agent recommends tightening, since round 05 finding 11 asked the backend to refuse a processing step without a tool.
3. **The product's save path drops the header extras.** `graph_model.GraphModel` writes only `context_graph_id`, `testbench_id` and `description`. `ContextGraphModel` copies 12 product lines to add them. **For Plan (IF-301 amendment):** header fields per kind in `graph_model` (`HEADER` per kind), and `check_record` takes the categories from the header.
4. **Context graphs kept before this design have no categories and no source notes.** Every node breaks `category`, and every node and connection breaks `source_note`. A restore of such a version is refused the same way. Today only test and prototype stores hold such graphs (D-429: the stored form is empty in real use). **For Plan:** no migration, or a migration step in G-V4.MIGRATION; the agent recommends stating that no context graph exists in the live store before CONTEXT's release, checked at Deploy.
5. **Restore did not name the rules.** A restored version refused by today's rules answered `{"error": "refused", "rule": null}`. Fixed in the prototype's route, which now gives `422 rules_broken` with the report, as a keep does. **For IF-104 v3:** restore answers the rule report like keep (route 10).
6. **A header problem is named only through its steps.** A category with an unknown input kind, or a relation naming a category that does not exist, is refused only when the header check runs, and that runs after the rules. While editing, the first shows up as `category` on that category's steps, and the second is not named at all; on keep the first is named through its steps too, the second as `schema_break relations`. **For Plan:** a header rule first in the context set (an eighth rule, `header`, naming the part), or the header check in the check route before the rules. That changes D-634's list, so it is the owner's decision (`validation.md`).
7. **Header changes leave no entry in the record of changes.** A copy of categories, a new relation or a changed budget is kept as a new version with 0 recorded changes (`graph_changes` knows steps and connections only). Such a version cannot be played back or explained (REPLAY, NFR-20). **For Plan:** a `change_header` entry with the header before and after (REPLAY's and EDIT's record, IF-302); or accept it and say so.
8. **One cause, one item.** An unknown category also broke `relation` on every connection into that step. The relation rule now skips ends whose category is unknown (ASM-14), so the owner reads one item per cause.
9. **The picture still draws a context graph with workflow shapes and words** (round 05 finding 4, confirmed in `cp28-editing.png`): the legend says "ellipse: data step…", and categories are unlabelled boxes. **For Plan:** shape, words and colour per category, from the header or from a page-side table (D-429 (6) chose a page-side table per category); belongs to VIEW's FR-50 for context, or to CONTEXT.
10. **Categories open, workflow types closed.** A context node may carry fields its category does not name; they are edited as "other" JSON text, as FR-92 says. Workflow types stay closed, as `TYPE_SCHEMAS` is (`closed` in the field language, CP26). **For Plan:** confirm that categories are open (the agent recommends it: knowledge items vary).
11. **CP29's question for the owner** (BUILDER TLS: "categories as schemas edited in the editor beyond G-V4.CONTEXT"). The prototype offers the smallest category editing: JSON text of the header plus a copy from another graph, both checked by the rules. **For the owner:** is this the amount CONTEXT owns (form-based category editing comes with BUILDER), or should CONTEXT have a form for categories?
12. **Earlier checks changed by this round** (prototype checks, not protected):
    - `cp21_check.py`, `cp21.test.mjs`, `cp22_check.py`, `cp23_check.py` expected context to be "not editable" (D-602); they now expect it editable, with the unknown kind still refused.
    - `cp19_check.py`, `cp22_check.py` expected round 04's context fixture (no categories) to keep every rule; they now expect it to break `category`, `source_note` and `relation`.
    - `cp8.test.mjs` now lists `task` as a form field of a loop-controlling step.

## Drafts for Plan (Status: Draft; nothing here is agreed)
- **IF-301 amendment (from A-225):**
  - (a) The header of a context graph may hold `categories` (list of `{id, name, fields, need_one_of?}` in the field language), `relations` (list of `{name, from, to}`) and `budget` (positive number). Each is absent or well formed.
  - (b) `check_record` of `context_nodes` reads the categories from the graph's header, and the schema is derived from the field list.
  - (c) The kinds registry: context has the seven rules of D-634 in this order (plus a header rule if the owner takes finding 6).
  - (d) `TYPE_SCHEMAS`, if finding 2 is decided for tightening: `toolbox_id` gets `minLength: 1`.
- **The `kinds` part of IF-104 v3** (shared with EDIT, A-210). Per kind it gives:
  - `rules`, `runs`, `editable` (and `reason` when not);
  - either `node_types` (fixed, workflow) or `types_from: "header"` with `node_fields` (context);
  - `connection_fields` (a choice field can draw from `list: "toolbox"` or `list: "relations"`);
  - the field language `text | json | number | choice` with `required`, `above`, `whole`, `options`, `keep_unknown`, `object`, paths, `need_one_of`, and per type `closed`.
- **Requirement candidates for CONTEXT:**
  - the header extras kept and versioned with the graph;
  - the seven rules, each named with its parts;
  - relations offered by the categories of the two ends;
  - the source note on every item;
  - copying categories and relations from another graph into the working copy (a refused clash names it);
  - a change of categories that leaves items invalid is refused naming them.

## Assumptions and choices the prototype made
| ID | Choice | Alternative | Why |
|---|---|---|---|
| ASM-13 | the source note is the key `source` in the data of every node and connection | a field per category, or a separate list | one place the rule and the form find it; the same for nodes and connections |
| ASM-14 | the relation rule skips an end whose category is unknown | report it under both rules | one cause, one item for the owner (finding 8) |
| ASM-15 | a header without `categories` or `relations` reads as an empty list | refuse such a header | context graphs of round 04 still open; the rules name their steps (finding 4) |
| ASM-16 | categories and relations are copied in the page, into the working copy | a copy route that writes a version | undo and the live rule check apply, and no new route is needed |
| ASM-17 | a header edit is JSON text in the page | a form per category | the smallest editing that tries the rules; the form is the owner's question (finding 11) |

## Prototype tests (run once here; the carry-over decision decides what happens)
| Check | Command | Result |
|---|---|---|
| CP26 header, schema from fields, store check from the header | `/home/maldun/prog/Python/venvs/mia312/bin/python proto_checks/cp26_check.py` | 18 pass, 2026-11-28, Fedora host (the equality line printed 4 differences before closing the types, 2 after) |
| CP27 the seven rules, check and save paths, kinds answer | `… proto_checks/cp27_check.py` | 25 pass (1 failed before ASM-14) |
| CP28 AC-1 through the API, kind guard, copy within the kind | `… proto_checks/cp28_check.py`; `node --test proto_checks/cp28.test.mjs` | 20 pass; 9 pass |
| CP29 header changes, refusals naming items, restore | `… proto_checks/cp29_check.py`; `node --test proto_checks/cp29.test.mjs` | 19 pass; 5 pass |
| AC-1 in the real page, headless Firefox | `… proto_checks/cp28_browser.py` | 14 pass, no script error |
| earlier rounds after this round | `cp8`, `cp9`, `cp10`, `cp11`, `cp19`, `cp21`, `cp22`, `cp23` (`_check.py`) | 24, 19, 20, 21, 14, 15, 12, 13 pass |
| all prototype JS checks | `node --test "proto_checks/*.test.mjs"` | 80 pass |
| product tests of the graph model (product modules unchanged) | `tests/test_graph_model_{context,read,rule_set,save}.py` | OK |

## Carry-over (decided by the owner before Plan step 1b)
| Item | Proposed | Decision |
|---|---|---|
| Header extras and their record checks (`header_problem`, `ContextGraphModel`) | adapt: into `graph_model` and `graph_tables` by the IF-301 amendment | as proposed (D-640) [ ] |
| `fields_to_schema` and the field language with `closed` | carry: one description for both kinds (D-633) | as proposed (D-640) [ ] |
| The seven rules (`report`) | carry into `graph_rule_set` as the context entry of the registry | as proposed (D-640) [ ] |
| `profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions` (page) | adapt: into EDIT's core and the context profile (D-631) | as proposed (D-640) [ ] |
| The kinds answer with `types_from`, `node_fields`, `list: "relations"` | carry: draft of IF-104 v3 `kinds` | as proposed (D-640) [ ] |
| Restore answering the rule report (finding 5) | carry into IF-104 v3 | as proposed (D-640) [ ] |
| Header editor as JSON text (ASM-17) | adapt: kept as CONTEXT's category editor (F11, D-639) | as proposed (D-640) [ ] |
| `cp28_browser.py` walk | adapt as the browser check of AC-1 | as proposed (D-640) [ ] |
