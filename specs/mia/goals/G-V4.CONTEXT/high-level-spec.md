# High-Level Specification: G-V4.CONTEXT – context graphs in the graph app

**Status:** Draft (agent, 2026-11-28), for the owner's review; nothing here is decided beyond the decisions it names
**Top-level spec:** `top-level-spec.md` (FR-75; REQ-GA-006)   **Owner:** Stefan Reiterer   **Date:** 2026-11-28
**Basis:** the validated prototype round 06 (`../G-V4/prototype/rounds/06/`, branch `prototype/g-v4`; all outcome rows met, D-645; carry-over D-640), round 05's editor profile (CP21), the decisions D-429, D-631 to D-634, D-639 to D-644, the drafts A-225 (IF-301 v6) and A-226 (CONTEXT's part of IF-104 v3, inside EDIT's A-210).

## 1. Big parts and technology
CONTEXT adds no node and no new technology. It gives the context kind what the workflow kind already has: a description of its steps for the editor, its rules in the one registry, and a header that is kept with the graph. A context graph's **header** holds its own categories (types of step with their fields), relations (types of connection with the categories they may join) and token budget, versioned with the graph and re-used by copying (D-632). The editor itself (working copy, undo, keep, restore, conflicts, forms from a profile) is EDIT's (D-631); CONTEXT's Implement starts after EDIT's core is merged.

| Part (node) | Purpose in CONTEXT | Technology | New / existing | Decided in |
|---|---|---|---|---|
| N-3.2 Workflows and context graphs | the header fields of a context graph and their record check; the field language and the schema derived from it; the eight rules of the context kind in the registry; `toolbox_id` not empty | `graph_tables.py` and `graph_rule_set.py` (Python 3.12, pure functions), adapted from `graph_context_proto.py`; offered through **IF-301 v6** (A-225); schemas checked with `jsonschema` (DEP-3) | existing, changed | D-633, D-634, D-639, A-225 |
| N-2.3 Workflow management (graph model) | keeps and reads back the header fields of a context graph; checks each context step against the categories of its own graph's header | `GraphModel` in `graph_model.py`: the header fields per kind (`HEADER` per kind) instead of the copy in `ContextGraphModel` (prototype finding 3) | existing, changed | D-640 |
| N-2.1 API and accounts | the context kind's entry of the `kinds` answer (its profile); the header in the graph body of check and save; `change_header` entries; restore with the rule report | the routes of IF-104 v3 are EDIT's (A-210, D-631); CONTEXT adds the context entry of the profile table and the header fields of the body, as A-226 drafts them | existing, changed by EDIT; CONTEXT's additions | D-631, D-643, A-226 |
| N-5 Graph app (page) | the context profile in EDIT's editor (types from the header, the source note on every item, the relation chosen from those the two ends allow); the header edited as JSON text and copied from another context graph; shape, words and colour per category from a page-side table | plain JavaScript modules, no build step (REQ-GA-009), vendored vis-network 10.1.2; adapted from round 06's `profileFor`, `relationsBetween`, `setHeader`, `copyDefinitions` | existing (EDIT's core), changed | D-631, D-639 (F9, F11), D-640 |

### Key decisions and alternatives
| Decision | Alternatives considered | Rationale | Record |
|---|---|---|---|
| Categories, relations and budget live in each graph's header, versioned with it, re-used by copy | a shared catalogue; a starter set | D-429 (3), (4): each graph its own list; a copied category belongs to the graph that received it | D-632 |
| The field list (CP21) is the one description of a type of step; the JSON schema is derived from it on the backend | the JSON schema as the only description, forms generated from a subset | the owner kept the field list; the prototype showed both agree once the types are closed (CP26: 0 of 20 samples differ after F2) | D-633, D-639 F2 |
| The context kind has eight rules: `header`, step identity, connection ends, duplicate connection, category and fields, budget, source note, typed relations | three rules (v4); no order or cycle rule | FR-75 "the structural rules … and the rules for categories and budgets, written in one place"; one cause, one item | D-634, D-639 F6, D-641 |
| Categories are open (fields beyond the list kept as "other" text); the workflow types stay closed | both closed | knowledge items vary; FR-92's "other" text box | D-639 F10 |
| Category editing in CONTEXT: the header as JSON text plus copy from another graph, in the working copy; a form per category comes with BUILDER | a form now; a copy route that writes a version | the smallest editing that the prototype validated; undo and the live rule check apply to a copy (ASM-16) | D-639 F11 |
| Shape, words and colour per category come from a page-side table | VIEW's FR-50; fields in the header | D-429 (6) | D-639 F9 |
| Header changes are entries of the record of changes (`change_header`, also `description`) | versions without entries | NFR-20 of REPLAY: every kept version can be explained | D-639 F7, D-641 (5) |
| No migration of context graphs kept before this design; Deploy's preflight confirms none are in the live store | a migration step | D-429: the stored form is empty in real use | D-639 F4 |

## 2. Dependencies
| ID | Kind | What | Pin / version | Why we need it | If it fails or changes | Used by | Update policy | Contract tests (what we rely on) |
|---|---|---|---|---|---|---|---|---|
| DEP-1 | tool | Python | 3.12 (venv `/home/maldun/prog/Python/venvs/mia312`) | the tables, the rules, the model, the routes | as CORE | HR-001 to HR-005 | compatible range 3.12 to < 3.15 | the whole test suite on 3.12 |
| DEP-2 | library | vis-network (vendored, `graph_app/vendor/`) | 10.1.2, as VIEW's DEP-2 | draws the context graph with the look per category | the vendored file stays | HR-006 | exact | the page tests on the vendored file |
| DEP-3 | library | jsonschema (with referencing) | 4.23.0 (`requirements.txt`) | checks a step against the schema derived from its category | the record checks refuse nothing or everything; caught by the contract suite | HR-002 | exact | IF-301 golden 37 to 42 and the CP26 agreement check |
| DEP-4 | library (dev only) | Playwright for Python with its Firefox build | 1.64.1 (`requirements-browser.txt`), as VIEW's DEP-5 and DEP-6 | the browser walk of AC-1 | the browser check skips with a message; the owner's demonstration stays | HR-007 | exact | as VIEW |
| DEP-5 | interface | IF-301 v5 (RUN, A-187 and A-189) | RUN's draft at `362180c7` | A-225 is written on it | A-225 is rebased (D-644: unchanged so far) | HR-003 | applied after RUN's merge | the v1 to v5 suites pass unchanged (checked 2026-11-28 with the tightened `toolbox_id`) |
| DEP-6 | interface | EDIT's editor core and IF-104 v3 (A-210 with A-226 merged in) | EDIT's merge into `goal/v4` | the working copy, forms from a profile, keep and restore, the `kinds` route | CONTEXT's Implement waits (D-631) | HR-004, HR-005, HR-007 | follows EDIT | IF-104 v3 contract suite (EDIT's) |

No new dependency is added.

## 3. High-level requirements
Hard bounds: **none proposed.** The prototype's checks of a context graph take milliseconds; no user task depends on a time limit. The kinds `rule`, `measure` and `constraint` follow RULES' approved high-level spec (D-416).

### HR-001 – The header of a context graph
- Kind: rule
- Parent: FR-75
- Text: The Workflow management shall keep the categories, the relations and the budget of a context graph in the graph's header, versioned with the graph, and shall give them back with every version it reads.
- Rationale: D-632; the product's save path dropped them (prototype finding 3).
- Depends on: DEP-1
- Status: Draft

### HR-002 – One description of a type of step
- Kind: rule
- Parent: FR-75
- Text: The Graph tables shall derive the schema of every type of step, a category of a context graph and a workflow type alike, from its field list, and shall check every step on keep against the schema of its type.
- Rationale: D-633: the editor's forms and the backend's checks come from the same list and cannot disagree.
- Depends on: DEP-1, DEP-3
- Status: Draft

### HR-003 – The rules of the context kind in the one registry
- Kind: rule
- Parent: FR-75
- Text: The registry of kinds shall hold the eight rules of the context kind in the order of IF-301 v6, and every check, keep and restore of a context graph shall report every broken rule with its parts.
- Rationale: FR-75 "written in one place together with the workflow rules"; D-634, D-639 F6, D-641.
- Depends on: DEP-1, DEP-5
- Status: Draft

### HR-004 – Problems shown while editing
- Kind: rule
- Parent: FR-75
- Text: While the owner edits a context graph, the page shall show the rule report of the working copy and shall not let the owner keep a working copy that breaks a rule.
- Rationale: FR-75 "the problem is shown while editing"; the prototype showed it through the check route (CP28).
- Depends on: DEP-6
- Status: Draft

### HR-005 – Categories and relations re-used by copy
- Kind: rule
- Parent: FR-75
- Text: The owner shall be able to copy categories and relations from another context graph into the working copy, and a copied name that clashes with one the graph has shall be named and not copied.
- Rationale: D-632: re-use is by copy; the prototype's `copyDefinitions` (CP29).
- Depends on: DEP-6
- Status: Draft

### HR-006 – Content of a context graph is text
- Kind: constraint
- Parent: FR-75
- Text: The page shall show every field, category name, relation name and source note of a context graph as text, and shall never run or interpret it as markup.
- Rationale: TLS 3.5: the content may come from documents and web text and is untrusted data; BUILDER later fills context graphs from such text.
- Depends on: DEP-2
- Status: Draft

### HR-007 – Measure: AC-1 end to end (OC-1)
- Kind: measure
- Parent: FR-75
- Text: The owner's walk of AC-1 on `ctx.lookup` shall end with a kept version and a restored earlier version, and every refused change on the way shall be refused with the same rules while editing, on keep and on restore.
- Method: the browser walk adapted from `cp28_browser.py`, plus one graph per rule of the context kind through check, keep and restore, on the files backend.
- Metric: 0 differences between the reports of the three entry points; versions and restore as for a workflow graph (the same version numbers, history and record of changes).
- Rationale: OC-1; validated in the prototype (D-645).
- Reference: Fedora host, Python 3.12, Firefox of DEP-4.
- Detail in: the test requirements of this subgoal.
- Status: Draft

### HR-008 – Measure: the field lists and the stored schemas agree
- Kind: measure
- Parent: FR-75
- Text: For the workflow types, the schemas derived from the field lists shall accept and refuse exactly the steps that the stored schemas accept and refuse.
- Method: the golden steps of IF-301 and the 20 samples of CP26, plus generated steps per type.
- Metric: 0 differences.
- Rationale: D-633 holds only if the two descriptions never disagree (prototype finding 2).
- Reference: as HR-007.
- Detail in: the test requirements of this subgoal.
- Status: Draft

## 4. Split proposal
### Nodes (decomposition)
No new node. Interfaces that change: **IF-301 v6** (A-225; agreed by every consumer, D-637, D-642 to D-644) and **IF-104 v3** (EDIT's A-210 with A-226; REPLAY's agreement still open, D-644).

### Goals and subgoals
| Proposed goal / subgoal | Outcome it delivers | Top-level items | Why this cut | How it is checked |
|---|---|---|---|---|
| CONTEXT (this) | the owner changes a context graph with its own categories, relations, budget and rules | FR-75, REQ-GA-006 | one leaf after EDIT; about 15 to 20 requirements and five tasks expected (IF-301 v6 in the tables and the rule set; the header in the model; the context profile and the header editor in the page; the look per category; the browser walk) | HR-007, HR-008 |
Keep together: below the split signals (one top-level item, one user task, one supervision). A split into a backend part (IF-301 v6, the model) and a page part would let the backend start before EDIT's merge; it costs a second line of work for a few tasks. The agent recommends keeping together.

## 5. Integration with the existing system
- Changed: `graph_tables.py` (header fields, the field language, `fields_to_schema`, `category_schemas`, `toolbox_id` not empty), `graph_rule_set.py` (the context entry of the registry, the rules `header`, `category`, `budget`, `source_note`, `relation`), `graph_model.py` (`HEADER` per kind, the categories of the header in the context step check), the profile table of the `kinds` answer (EDIT's module) and the page modules of EDIT's core (the context profile, the header editor, the copy, the look per category). The contract `contracts/IF-301-graph-tables.md` to v6 with its suite (protected: through A-225 at G-V4).
- Unchanged: `storage.py`, IF-102, IF-302 (`graph_changes` checks only that `entries` is a list), the document form (`graph_rules.py`, IF-301 `validate`).
- Protected tests: the v1 to v5 suites pass unchanged with the tightened `toolbox_id` (checked 2026-11-28: 422 and 1141 tests). Five test files expect the three context rules of v4 and change with A-225 (found 2026-11-28): `tests/test_graph_rule_set.py` (free), and the **protected** `tests/acceptance/test_rules_rule_set.py`, `tests/acceptance/contract/test_if_301_v4_rule_set.py`, `tests/helpers/mocks/if_301_graph_tables_v4.py` and `tests/helpers/rules_graphs.py`. The protected ones change only by A-225's test amendment, written outside the implementing session.
- Requirement amendments expected: REQ-GTB-024 (the categories come from the header), REQ-GTB-035 (the rules of a context graph: eight), REQ-WFM-155 and 156 (the context rule set on save), REQ-GTB-007 and 008 (`toolbox_id` not empty).
- Notes for other subgoals: EDIT implements IF-104 v3 with A-226 (D-643); BUILDER takes the form per category and proposals of categories; a later VIEW slice takes FR-97.

## 6. Risks and open questions
| Risk / question | Impact | Mitigation / owner |
|---|---|---|
| CONTEXT's Implement waits for EDIT's core, whose Plan resumes only after CONTEXT's Plan | CONTEXT's code starts late | the split of section 4 (backend first) is the alternative; owner |
| A-225 is applied only after RUN's merge (v5) | IF-301 v6 cannot be merged before RUN | RUN is at Verify; D-644 found no rebase needed |
| A-226 needs REPLAY's agreement inside A-210 | `change_header` waits | asked when A-210 goes to G-V4 |
| Who implements which part of IF-104 v3: EDIT the routes and the record of changes, CONTEXT the context entry of the profile and the header fields of the body (this spec's reading of D-631 and D-643) | double or missing work | owner, in the HLS questionnaire |
| Context graphs kept before this design (test and prototype stores) break `category` and `source_note` | none in real use | D-639 F4: Deploy's preflight confirms the live store holds none |
| Content of a context graph is untrusted text | markup injection in the page | HR-006; one check per field kind in step 3 |

## Approval
Reviewed item by item with the owner (review log: `../../review-log.md`). The approval of the whole document is the owner's: tick the box (in Emacs `C-c C-c` on the line) or say so in the chat; the agent then sets the status to Approved and never before.

- [ ] Approved by maldun (owner). Date:
