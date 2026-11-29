# A-213: One check at Edit, the status bar's edit state, IF-104 v3's `change_header`, TD-100 (G-V4.EDIT, 2026-11-29)

Status: **drafted** (2026-11-29), for the owner's approval; the box below is the owner's to tick. Written outside the implementing session (TR-EDIT-007).

- From: the owner's Verify decisions D-680, D-681, D-682 (2026-11-29, `specs/mia/review-log.md`) on the findings V-1, V-2, V-3, V-5 and V-9 of `specs/mia/goals/G-V4.EDIT/verification-report.md` (`0f1e202e`).
- What changes:
  1. **D-681 (V-3), one check when Edit starts.** New requirement REQ-GA-090 (group EC, Draft): when an editing session starts, the page sends the working copy once to route 8 and shows that report; until a check answered the panel does not say "No rule is broken.". New page check TC-GA-074 (`tests/acceptance/graph_edit_page.test.mjs`): on `sample.broken` (its `e2` ends at the missing `var.gone`) Edit sends one check and names `connection_endpoints`, Keep disabled with "Fix the rules above to keep"; while the held check has not answered no `[data-rules-ok]`; on `cp2.multi` one check and "No rule is broken.". `page-interface-note.md`: `edit()` resolves after that start check.
  2. **D-682 (V-5 part), the status bar's edit state.** The text is set by `graphStatus` in `graph_app/store-note.js` (always ending `· read-only`, VIEW's REQ-GA-017) and written by `viewer.js` (lines 35, 129, 172); the editor never changes it, so it says "read-only" during and after a session. Proposed: REQ-GA-017 (changed) (group LY, Draft; VIEW's Approved text stays in force until approved): "The Graph app shall show in the status bar the shown graph's ID, the shown version, who stored it and when, and its edit state." The term **edit state** (Terms table): `editing` while a session runs on the version shown; `editable` outside a session where the page offers Edit for it (the owner, the current version, an editable kind); `read-only` otherwise. Example: `cp2.multi · workflow · version 5 · stored by anna · <time> · editable` after Keep. New page check TC-GA-075. VIEW's TC-GA-021 stays (VIEW's page without the editor offers no Edit: `read-only`). The unit test `tests/js/store-note.test.mjs` (not protected) changes test-first in T-08 if `graphStatus` changes.
  3. **D-682 (V-9), IF-104 v3 interpretation.** `contracts/IF-104-graph-api.md` section "v3 Entries": an editor's `change_header` plays back only when its `target` is `description` or a header field of the stored kind and its `before` equals the stored value (`null` when absent), otherwise `422 changes_do_not_match`; section "v3 Graph body": with several header fields sent for a kind without them, `field` names the first in the order `categories`, `relations`, `budget`. Golden 15 is extended, a version-history row added. **The mocks must change** so mock and real side agree: the real side already does both (`graph_api_v2.py` `_header_changed`, `sent_graph`); both v3 mocks already name the first field in contract order, but neither checks `before` nor the target of a `change_header`. Drafted: `replay` in `tests/helpers/mocks/if_104_v3_graph_api.py` and `.mjs` checks both (the JS twin compares as JSON values with sorted keys). TC-IF-104-32 (Python and JS suites) extended by `budget` plus `relations` -> `field: "relations"`, a stale `before` and a `categories` entry -> 422 `changes_do_not_match` with no version, and the right `before` -> version 6 of kind `editor`.
  4. **D-680 (V-1, V-2), deferral TD-100** in `specs/mia/deferred.md` (format of TD-94/95): requirements HR-008 and REQ-GA-073 (both fit: HR-008's text asks for the same refusals while editing and on Keep; REQ-GA-073's rationale says the rule report names an unknown key), interim criterion, target, owner, trigger the Plan of G-V4.CONTEXT's T-04 or 2026-12-31, whichever first, Decision D-680, Sign-off `[ ]`, Status open.
  5. **Test requirements** (protected `specs/mia/goals/G-V4.EDIT/test-requirements.md`): TR-EDIT-007's exceptions name A-213's changed files and checks (TC-GA-074, 075 added; TC-IF-104-32 extended; the two v3 suites and the two v3 mocks); TR-EDIT-001 and TR-EDIT-004 get TC-GA-074 and 075 in `Applies to` (every check needs a test requirement, M41). All three back to Draft with a History line, for the owner to approve again.
  6. Unprotected plan files (edited in place): `requirements.md` (REQ-GA-090, REQ-GA-017 (changed), the term, the groups EC and LY), `test-spec.md` (rows and scenarios TC-GA-074, 075, TC-IF-104-32's row and scenario, an A-213 paragraph), `page-interface-note.md` (`edit()`, the status bar, a History section), `plan.md` (task T-08, and that the verification report is signed after T-08 and a short re-verify).
- Not changed: every other check of the three test files; VIEW's checks (TC-GA-021 included); the browser checks (`test_graph_edit_browser.py`); the product code (T-08 does it); the real backend (V-9 needs nothing there); REQ-API-076 and 078 (the interpretation lives in the contract); HR-008 and REQ-GA-073 (TD-100 names them; adding `Relaxed: TD-100` and `Target:` to them is left for the merge, as D-502 did for TD-91 to TD-95 in the node files).
- How: drafts in `specs/mia/amendments/A-213/` (mirroring the installed paths), installed by the owner with `tools/apply_amendment_a213.sh` (look first, then `--do`; it runs the v3 suites and the page checks afterwards).

## Open points for the owner
- REQ-GA-017 (changed) also changes the text **before** a session: the owner opening the current version of an editable graph now sees `editable`, not `read-only`. D-682 named "during and after an editing session"; after Keep or Discard the page is in the same state as before Edit, so one rule for both is the only one that removes "read-only" after a session. Alternatives: drop the word entirely where Edit is offered, or other words. A decision number is free from D-684.
- TD-100's number: MIGRATION's handover on `goal/v4` gave it the block "deferrals TD-100 and up" (D-560); no branch uses TD-100 yet (checked 2026-11-29 on every local branch). If MIGRATION needs deferrals, it starts after TD-100, or TD-100 is renumbered before EDIT's merge.
- `specs/mia/deferred.md` on `goal/v4.edit` ends at TD-95; TD-96 to TD-99 are on `goal/v4`. TD-100 is appended after TD-95 here; at the merge it goes after TD-99.
- The group EC now has 16 requirements (lint L0-GROUP warned at 15 already).

## Scratch evidence (2026-11-29, not in the repository)
Scratch copy `/tmp/claude-1000/-home-maldun-prog-Python-MIA--claude-worktrees-goal-v4/9d168a46-cce1-4dc0-898c-e312f2176660/scratchpad/a213` (`git archive` of `goal/v4.edit` at `a99aa1c3`, the drafts installed there), `/home/maldun/prog/Python/venvs/mia312/bin/python`, node 22, no model runs.

| Check | Current code, drafts installed |
|---|---|
| TC-GA-074 | **red**: `"No rule is broken." shown before any check answered` (Edit sends no check) |
| TC-GA-075 | **red**: the status bar holds `read-only` where `editable` is expected (first step, `cp2.multi` version 4) |
| the other 11 checks of `graph_edit_page.test.mjs` | green |
| TC-IF-104-32 extended, with the installed (unchanged) mocks | Python: mock **red** (`not refused: change_header with a before that is not the stored text`), files and PostgreSQL green; JS: mock **red** |
| TC-IF-104-32 extended, with the drafted mocks | Python 15 of 15 OK (mock, files, PostgreSQL); JS 5 pass, 5 skipped (the real side is Python's) |
| `node --test "tests/js/*.test.mjs" "tests/acceptance/*.test.mjs" "tests/acceptance/contract/*.test.mjs"` | 341 pass, 2 fail (TC-GA-074, 075), 29 skipped; the worktree without the drafts: 341 pass, 0 fail, 29 skipped |
| A throw-away fix in the scratch copy's `editor.js` (start check through `redrawAndCheck`, a "checking" line until the first answer, the edit-state word set in `showOffers`), undone afterwards | `graph_edit_page.test.mjs` 13 of 13 green: the new checks can be met |

The browser checks were not run: A-213 changes no browser check and no product code. `check_sysml_model.py`: OK, unchanged. `trace_check.py` with the drafts installed: one new error, `TD-100: requirement REQ-GA-073 is not in any requirements.md` (the goal's `requirements.md` is not read; it clears when REQ-GA-073 moves into N-5's file at the merge), and the usual "open deferral not listed" warnings for a new deferral (17).

- Approval: [ ] the owner

## The diffs (installed -> draft)

```diff
--- installed: contracts/IF-104-graph-api.md
+++ draft: specs/mia/amendments/A-213/contracts/IF-104-graph-api.md
@@ -30,11 +30,13 @@
 
 ## v3 Graph body (routes 4, 8, 9)
 - A **graph** of kind `context` also carries its header fields `categories`, `relations` and `budget` (IF-301 v6) at the top: route 4 returns them when the stored header has them.
-- The body of routes 8 and 9 is `{"graph": {"description"?, "nodes", "edges", "categories"?, "relations"?, "budget"?}}`. For a stored graph of kind `context` a header field is taken when sent and kept when not sent; route 8 reports the rule `header` first (IF-301 v6). For a graph of any other kind a sent header field is refused (`400 bad_request` with `field`).
+- The body of routes 8 and 9 is `{"graph": {"description"?, "nodes", "edges", "categories"?, "relations"?, "budget"?}}`. For a stored graph of kind `context` a header field is taken when sent and kept when not sent; route 8 reports the rule `header` first (IF-301 v6). For a graph of any other kind a sent header field is refused (`400 bad_request` with `field`); when several are sent, `field` names the first in the order `categories`, `relations`, `budget`, whatever their order in the body (interpretation, A-213, D-682).
 
 ## v3 Entries (routes 7, 9)
 A new `op` **`change_header`**: `target` the field name (`categories`, `relations`, `budget`, `description`), `before` and `after` its value (`null` when absent); one entry per changed field, after the step and connection entries. It applies to every kind (a changed `description` of a workflow graph gets one too). Derived entries (no `changes` sent) include it; an editor's list whose play-back does not give the sent header and description is `changes_do_not_match`. IF-302 `graph_changes` is unchanged (it checks only that `entries` is a list). Why: a header or description change made a version with no entry, which REPLAY cannot play back (round 06 finding 7, NFR-20).
 
+**Interpretation (A-213, D-682): playing back an editor's `change_header` entry.** An entry of an editor's list (route 9 with `changes`) plays back only when its `target` is `description` or a header field of the stored graph's kind, and its `before` equals that field's value in the graph the entries before it give (`null` when the field is absent; equal as JSON values). Otherwise the list is `422 changes_do_not_match` and no version is written. This is the rule v2 already applies to a step's `before` on the real side; the v3 mocks apply it to `change_header` too. Why: an entry whose `before` is not what was stored would let REPLAY play back a history that never happened (Verify V-9 of G-V4.EDIT).
+
 ## v3 Kinds the editor cannot change (routes 9, 10, 14)
 Before any other check of the body (after session, `Origin` and owner), the kind of the stored graph (route 14: of both graphs) is looked up in the same answer as route 12: a kind that is not in it is refused `422 unknown_kind` with `kind`; a kind whose entry is `editable: false` is refused `422 not_editable` with `kind` and `reason`. Route 14 refuses two different kinds first, `422 kinds_differ` with `from_kind` and `to_kind`. Routes 4 to 7 and 11 stay open for such a graph: it can be looked at, and its arrangement saved (the arrangement is not a version, FR-74). Route 8 stays open too (it stores nothing).
 
@@ -62,7 +64,7 @@
 12. Copy refusals: copying `a` into `plan.b` again gives 409 `name_taken`; into `cp2.multi` itself 422 `same_graph`; into `ctx.one` 422 `kinds_differ` with `from_kind: "workflow"`, `to_kind: "context"`; none writes a version.
 13. Not editable (before CONTEXT's merge): `owner` saving or restoring `ctx.one` gets 422 `not_editable` with `kind: "context"` and the reason; reading it and saving its arrangement work.
 14. Unknown kind: a graph of kind `plan` written into the store's files by a newer program is listed with `kind: "plan"` and read without an error; saving or restoring it gives 422 `unknown_kind` with `kind: "plan"`.
-15. Header entry: `owner` saves `cp2.multi` with only a new `description`: a new version, `changes` lists one `change_header` entry with `target: "description"` and the old and new text; sending `categories` for `cp2.multi` gives 400 `bad_request` with `field: "categories"`.
+15. Header entry: `owner` saves `cp2.multi` with only a new `description`: a new version, `changes` lists one `change_header` entry with `target: "description"` and the old and new text; sending `categories` for `cp2.multi` gives 400 `bad_request` with `field: "categories"`, and sending `budget` and `relations` (in this order) gives `field: "relations"`. On version 5, an editor's list with a `change_header` of `description` whose `before` is not the stored text, or with a `change_header` of `categories` (not a header field of a workflow graph), is 422 `changes_do_not_match` with no version written; the same list with the stored text as `before` and without the `categories` entry is version 6 of kind `editor` (A-213).
 16. Context header (after CONTEXT's merge): `owner` saves `ctx.one` with one category added and nothing else: a new version whose `read_graph` shows the category, `changes` lists one `change_header` entry with `target: "categories"`; a save without `categories` keeps them.
 
 ## Not in v3
@@ -187,3 +189,4 @@
 | v1 | 2026-10-31 | the wire of the routes (bodies, cookie, error body), a JavaScript mock of the routes for the Graph app and the same contract cases on them (N-5 Q-3, D-122); the operations are unchanged | A-36 |
 | v2 | 2026-11-22 | the routes of the stored form under `/api/v2` (read, versions, arrangement, changes, check, save, restore, me, store), the fields `problems` and `steps` (with `changed_since_trusted` and `code`), owner-only changes, the record of changes; Python and JS mocks and suites of their own; v1 unchanged | A-171 |
 | v3 | 2026-11-28 | routes `kinds`, `toolbox`, `copy-step`; the header of a context graph in the graph body; the entry `change_header`; the refusals `unknown_kind`, `not_editable`, `kinds_differ`, `bad_request` for header fields; the context entry fixed until G-V4.CONTEXT; v3 mocks and suites; v1 and v2 unchanged | A-210 (with A-226), agreed D-612 |
+| v3 (interpretation) | 2026-11-29 | the play-back of an editor's `change_header` entry (target a header field of the stored kind, `before` the stored value) and the first header field named in `bad_request`, as the real side does; both v3 mocks follow it; golden 15 and TC-IF-104-32 extended; routes, bodies and answers unchanged | A-213 (D-682) |
```

```diff
--- installed: tests/helpers/mocks/if_104_v3_graph_api.py
+++ draft: specs/mia/amendments/A-213/tests/helpers/mocks/if_104_v3_graph_api.py
@@ -3,7 +3,8 @@
 Extends `if_104_v2_graph_api.GraphApiV2Mock` with what v3 adds (`contracts/IF-104-graph-api.md`, section "v3"):
 - route 12 `kinds` (any session) from the registry of kinds and the editor's profiles; route 13 `toolbox` (any session); route 14 `copy_step`;
 - the header fields `categories`, `relations`, `budget` of a context graph in the graph body of check and save, refused for any other kind;
-- the entry `change_header` (derived, and accepted in an editor's list), one per changed header field or description;
+- the entry `change_header` (derived, and accepted in an editor's list), one per changed header field or description; an editor's entry plays
+  back only for a header target of the stored kind and from its stored `before` (interpretation, A-213, D-682);
 - the guard of a kind the editor cannot change on save, restore and copy (`unknown_kind`, `not_editable`), before any other check of the body.
 
 Fidelity (beyond the v2 mock's, which hold here too: three rules, no record checks, a counter for the time):
@@ -85,9 +86,13 @@
 
 
 def replay(graph, change):
-    """v2's play-back of one entry, plus `change_header`"""
+    """v2's play-back of one entry, plus `change_header`: only a header target of the graph's kind, and only from its stored value
+    (IF-104 v3 interpretation, A-213, D-682; ValueError otherwise, which the save answers `changes_do_not_match`)"""
     if change.get("op") != "change_header":
         return apply_change(graph, change)
+    stored = header_of(graph)
+    if change.get("target") not in stored or change.get("before") != stored[change["target"]]:
+        raise ValueError("change_header %r does not fit" % (change.get("target"),))
     out = _clone(graph)
     if change["after"] is None:
         out.pop(change["target"], None)
```

```diff
--- installed: tests/helpers/mocks/if_104_v3_graph_api.mjs
+++ draft: specs/mia/amendments/A-213/tests/helpers/mocks/if_104_v3_graph_api.mjs
@@ -1,6 +1,7 @@
 // Mock of IF-104 v3, the editor's routes of the graph API (protected, amendment A-210; the v2 mock stays unchanged beside it). The JavaScript
 // twin of if_104_v3_graph_api.py: GraphApiV2Mock plus route 12 `kinds`, route 13 `toolbox`, route 14 `copy-step`, the header fields of a
-// context graph in the body of check and save (refused for any other kind), `change_header` entries, and the guard of a kind the editor
+// context graph in the body of check and save (refused for any other kind), `change_header` entries (an editor's only for a header target of
+// the stored kind and from its stored `before`, A-213), and the guard of a kind the editor
 // cannot change on save, restore and copy before any other check of the body. Fidelity as the Python twin: three rules, a fixed registry and
 // toolbox, a counter for the time. Test setup (not routes): as v2; `registry`, `profiles` and `toolboxEntries` may be changed by a test.
 import { GraphApiV2Mock, canonical as canonicalV2, derive as deriveV2, ruleReport } from './if_104_v2_graph_api.mjs';
@@ -51,6 +52,10 @@
   return out;
 }
 const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
+/** equal as JSON values, whatever the order of an object's keys (the Python twin compares with ==) */
+const sortedKeys = (v) => (Array.isArray(v) ? v.map(sortedKeys)
+  : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortedKeys(v[k])])) : v);
+const sameValue = (a, b) => JSON.stringify(sortedKeys(a ?? null)) === JSON.stringify(sortedKeys(b ?? null));
 export function canonical(graph) {
   const { description, ...rest } = headerOf(graph);
   return canonicalV2(graph) + JSON.stringify(Object.keys(rest).sort().map((k) => [k, rest[k]]));
@@ -65,10 +70,13 @@
   return out;
 }
 const link = (e) => ({ from: e.from, to: e.to, data: clone(e.data ?? {}) });
-/** play back one entry (v2's ops and change_header) */
+/** play back one entry (v2's ops and change_header); a change_header only for a header target of the graph's kind and only from its stored
+ * value (IF-104 v3 interpretation, A-213, D-682): otherwise it throws, which the save answers changes_do_not_match */
 export function replay(graph, c) {
   const g = clone(graph);
   if (c.op === 'change_header') {
+    const stored = headerOf(graph);
+    if (!Object.hasOwn(stored, c.target) || !sameValue(c.before, stored[c.target])) throw new Error(`change_header ${c.target} does not fit`);
     if (c.after === null || c.after === undefined) delete g[c.target]; else g[c.target] = clone(c.after);
     return g;
   }
```

```diff
--- installed: tests/acceptance/contract/test_if_104_v3_graph_api.py
+++ draft: specs/mia/amendments/A-213/tests/acceptance/contract/test_if_104_v3_graph_api.py
@@ -393,8 +393,10 @@
     @mark.req("IF-104", "REQ-API-076", "REQ-API-077")
     @each_store
     def test_description_change_is_one_header_entry_and_header_fields_are_refused_for_a_workflow(self, api):
-        """TC-IF-104-32 golden 15: a save that changes only the description is a new version with one change_header entry; a header field sent for a workflow graph is refused naming the field.
-        Example: cp2.multi at 4 with description "steps of the first round" gives version 5, entry change_header description; categories gives 400 bad_request."""
+        """TC-IF-104-32 golden 15: a save that changes only the description is a new version with one change_header entry; a header field sent for a workflow graph is refused naming the field
+        (the first in contract order); an editor's change_header plays back only for a header field of the kind and from its stored value (interpretation, A-213, D-682).
+        Example: cp2.multi at 4 with description "steps of the first round" gives version 5, entry change_header description; categories gives 400 bad_request;
+        budget and relations give field relations; before "a small workflow" on version 5 or a change_header of categories give 422 changes_do_not_match; the right before gives version 6."""
         # Given the golden store, cp2.multi at version 4 with the description "a small workflow", and anna
         golden_store(api)
         anna = api.login("anna", "pw-anna")
@@ -414,6 +416,32 @@
         # And the categories are refused naming the field, with no version 6
         self.assertEqual((refused.status, refused.code, refused.detail), (400, "bad_request", {"field": "categories"}))
         self.assertEqual(len(api.versions(anna, "cp2.multi")), 5)
+        # When anna sends budget and relations (in this order) for the workflow graph (A-213)
+        both = dict(described)
+        both["budget"], both["relations"] = {"tokens": 10}, []
+        refused = error_of(lambda: api.save(anna, "cp2.multi", both), "budget and relations sent for a workflow graph")
+        # Then the first of them in contract order is named (categories, relations, budget), not the first in the body
+        self.assertEqual((refused.status, refused.code, refused.detail), (400, "bad_request", {"field": "relations"}))
+        # When anna keeps a new description on version 5 with an editor's list whose change_header names the old text of version 4 as before
+        third = dict(described, description="the third description")
+        entry = {"op": "change_header", "target": "description", "before": "steps of the first round", "after": "the third description", "reason": None}
+        stale = error_of(lambda: api.save(anna, "cp2.multi", third, expected_version=5, changes=[dict(entry, before="a small workflow")]),
+                         "change_header with a before that is not the stored text")
+        # And with the right before plus a change_header of categories, which a workflow graph does not have
+        foreign = error_of(lambda: api.save(anna, "cp2.multi", third, expected_version=5,
+                                            changes=[entry, {"op": "change_header", "target": "categories", "before": None, "after": None, "reason": None}]),
+                           "change_header of a header field the kind does not have")
+        # Then both lists are refused as not matching, and no version is written
+        self.assertEqual((stale.status, stale.code), (422, "changes_do_not_match"))
+        self.assertEqual((foreign.status, foreign.code), (422, "changes_do_not_match"))
+        self.assertEqual(len(api.versions(anna, "cp2.multi")), 5)
+        # When anna keeps it with the stored text as before and nothing else
+        kept = api.save(anna, "cp2.multi", third, expected_version=5, changes=[entry])
+        # Then version 6 is written, its record of kind editor holding that one entry
+        self.assertEqual(kept, {"version": 6, "changed": True, "logged": True, "entries": 1})
+        last = api.changes(anna, "cp2.multi")[-1]
+        self.assertEqual((last["version"], last["kind"], last["from_version"]), (6, "editor", 5))
+        self.assertEqual(last["entries"], [dict(entry, n=1)])
 
 
 if __name__ == "__main__":
```

```diff
--- installed: tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
+++ draft: specs/mia/amendments/A-213/tests/acceptance/contract/test_if_104_v3_graph_api.test.mjs
@@ -190,7 +190,7 @@
 });
 
 // mark.req("IF-104", "REQ-API-076", "REQ-API-077")
-each('TC-IF-104-32 golden 15: a description-only save is one change_header entry; categories for a workflow graph are bad_request', async (api) => {
+each('TC-IF-104-32 golden 15: a description-only save is one change_header entry; categories for a workflow graph are bad_request; change_header plays back from the stored value (A-213)', async (api) => {
   // Given the golden store, cp2.multi at version 4, and anna
   goldenStore(api);
   await login(api, 'anna');
@@ -206,4 +206,25 @@
   // And the categories are refused naming the field, with no version 6
   assert.deepEqual([refused.status, refused.body], [400, { error: 'bad_request', field: 'categories' }]);
   assert.equal((await call(api, 'GET', G('cp2.multi', '/versions'))).body.length, 5);
+  // When anna sends budget and relations (in this order) for the workflow graph (A-213, D-682)
+  const both = await call(api, 'PUT', G('cp2.multi'), { graph: { ...described, budget: { tokens: 10 }, relations: [] } });
+  // Then the first of them in contract order is named (categories, relations, budget), not the first in the body
+  assert.deepEqual([both.status, both.body], [400, { error: 'bad_request', field: 'relations' }]);
+  // When anna keeps a new description on version 5 with a change_header whose before is version 4's text, then with one of categories
+  const third = { ...described, description: 'the third description' };
+  const entry = { op: 'change_header', target: 'description', before: 'steps of the first round', after: 'the third description', reason: null };
+  const stale = await call(api, 'PUT', G('cp2.multi'), { graph: third, expected_version: 5, changes: [{ ...entry, before: 'a small workflow' }] });
+  const foreign = await call(api, 'PUT', G('cp2.multi'), { graph: third, expected_version: 5,
+    changes: [entry, { op: 'change_header', target: 'categories', before: null, after: null, reason: null }] });
+  // Then both lists are refused as not matching, and no version is written
+  assert.deepEqual([stale.status, stale.body.error], [422, 'changes_do_not_match']);
+  assert.deepEqual([foreign.status, foreign.body.error], [422, 'changes_do_not_match']);
+  assert.equal((await call(api, 'GET', G('cp2.multi', '/versions'))).body.length, 5);
+  // When anna keeps it with the stored text as before and nothing else
+  const kept = await call(api, 'PUT', G('cp2.multi'), { graph: third, expected_version: 5, changes: [entry] });
+  // Then version 6 is written, its record of kind editor holding that one entry
+  assert.deepEqual([kept.status, kept.body], [200, { version: 6, changed: true, logged: true, entries: 1 }]);
+  const sixth = (await call(api, 'GET', G('cp2.multi', '/changes'))).body.at(-1);
+  assert.deepEqual([sixth.version, sixth.kind, sixth.from_version], [6, 'editor', 5]);
+  assert.deepEqual(sixth.entries, [{ n: 1, ...entry }]);
 });
```

```diff
--- installed: tests/acceptance/graph_edit_page.test.mjs
+++ draft: specs/mia/amendments/A-213/tests/acceptance/graph_edit_page.test.mjs
@@ -1,5 +1,5 @@
-// Node checks of the graph editor page (G-V4.EDIT, stage 1): TC-GA-052, 053, 055, 056, 057, 059, 061 to 065 of
-// specs/mia/goals/G-V4.EDIT/test-spec.md, under TR-EDIT-001, 002, 004, 009. The real page modules (graph_app/viewer.js, editor.js, api.js;
+// Node checks of the graph editor page (G-V4.EDIT, stage 1): TC-GA-052, 053, 055, 056, 057, 059, 061 to 065, 074, 075 of
+// specs/mia/goals/G-V4.EDIT/test-spec.md, under TR-EDIT-001, 002, 004, 009 (TC-GA-074 and 075 added by amendment A-213, D-681, D-682). The real page modules (graph_app/viewer.js, editor.js, api.js;
 // page-interface-note.md, D-668) run on the fake DOM over the IF-104 v3 JS mock, only through its routes; the checks read DOM text, attributes,
 // the editor controller's state() and what the page hands to the drawing, never pixels (TR-EDIT-004). Only the rules step_identity,
 // connection_endpoints and cycle are used (D-669).
@@ -481,3 +481,120 @@
     assert.equal(shown(root, '#restore-shown'), false, `${id}: Restore this version`);
   }
 });
+
+/** holds the answer of the next check request (route 8) until `release()` is called; the request is recorded when it is answered */
+function holdNextCheck(mock) {
+  const routes = mock.fetch;
+  let release;
+  const gate = new Promise((resolve) => { release = resolve; });
+  mock.fetch = async (input, init = {}) => {
+    const url = new URL(String(input), mock.origin);
+    if ((init.method ?? 'GET').toUpperCase() !== 'POST' || !url.pathname.endsWith('/check')) return routes(input, init);
+    mock.fetch = routes;
+    await gate;
+    return routes(input, init);
+  };
+  return () => release();
+}
+
+test('TC-GA-074 REQ-GA-090: Edit checks the stored graph once, so the side panel shows its real rule report from the start', async () => {
+  // Example: sample.broken (connection e2 ends at the missing step var.gone): Edit -> one check; while it has not answered no "No rule is broken.";
+  // then [data-rule=connection_endpoints] with its text and parts, no [data-rules-ok], Keep disabled with "Fix the rules above to keep";
+  // cp2.multi (breaks no rule): Edit -> one check, [data-rules-ok].
+  // Given sample.broken at version 1 open, as the owner; the mock's check answers the rules step_identity, connection_endpoints and cycle
+  const { root, mock, viewer, editor } = await opened(['sample.broken', 'cp2.multi'], 'sample.broken');
+  const stored = fixtureVersions().filter((v) => v.graph.id === 'sample.broken').at(-1).graph;
+  const report = ruleReport(stored);
+  // (the stored version breaks exactly connection_endpoints, as the mock's rule set reports it, so the check below can fail)
+  assert.deepEqual(report.map((r) => r.rule), ['connection_endpoints']);
+  // When the owner chooses Edit, while the check route holds its answer
+  const before = checks(mock);
+  const release = holdNextCheck(mock);
+  const editing = editor.edit();
+  await settle();
+  // Then the side panel does not say "No rule is broken." before a check has answered
+  assert.ok(!root.querySelector('[data-rules-ok]'), '"No rule is broken." shown before any check answered');
+  // When the check answers
+  release();
+  await editing;
+  // Then exactly one check was sent at the start of the session, with nothing changed
+  assert.equal(checks(mock), before + 1);
+  assert.equal(editor.state().editing, true);
+  assert.deepEqual(editor.state().entries, []);
+  // And the side panel names connection_endpoints with its text and parts, and not "No rule is broken."
+  assert.equal(root.querySelectorAll('[data-rule]').length, 1);
+  const shownRule = textOf(root, '[data-rule="connection_endpoints"]');
+  for (const part of [report[0].text, ...report[0].parts]) assert.ok(shownRule.includes(part), `${part} in ${shownRule}`);
+  assert.ok(!root.querySelector('[data-rules-ok]'), '"No rule is broken." shown beside a broken rule');
+  // And Keep is disabled with the words "Fix the rules above to keep"
+  assert.equal(offered(root, '#edit-keep'), false);
+  assert.equal(textOf(root, '[data-keep-note]').trim(), 'Fix the rules above to keep');
+  // When the owner discards (nothing changed, so nothing asks), opens cp2.multi and chooses Edit
+  await editor.discard();
+  await viewer.open('cp2.multi');
+  const beforeMulti = checks(mock);
+  await editor.edit();
+  // Then one check was sent and the side panel says that no rule is broken
+  assert.equal(checks(mock), beforeMulti + 1);
+  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
+  assert.ok(root.querySelector('[data-rules-ok]'), 'no [data-rules-ok] for a graph that breaks no rule');
+  // And only reads and checks were sent
+  assert.deepEqual(writes(mock), []);
+});
+
+/** the edit-state words of REQ-GA-017 (changed) that the status bar's text holds; exactly one is expected */
+const EDIT_STATES = ['editing', 'editable', 'read-only'];
+const statesIn = (root) => EDIT_STATES.filter((word) => textOf(root, '[data-area=status-bar]').includes(word));
+
+test('TC-GA-075 REQ-GA-017: the status bar says editing during a session, editable where Edit is offered, read-only elsewhere', async () => {
+  // Example: anna on cp2.multi v4 -> "... · version 4 · ... · editable"; Edit -> "editing"; a change -> "editing"; Discard (Yes) -> "editable";
+  // Edit, a change, Keep -> version 5, "editable"; version 2 shown -> "read-only"; ctx.one (not editable) -> "read-only"; ben on cp2.multi -> "read-only".
+  // Given cp2.multi at version 4 and ctx.one open from the mock, as the owner
+  const { root, viewer, editor } = await opened(['cp2.multi', 'ctx.one'], 'cp2.multi');
+  // Then before Edit the status bar names version 4 and says editable, not read-only
+  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 4'));
+  assert.deepEqual(statesIn(root), ['editable']);
+  // When the owner chooses Edit
+  await editor.edit();
+  // Then the status bar says editing
+  assert.deepEqual(statesIn(root), ['editing']);
+  // When the owner makes a change
+  await editor.addStep('data');
+  // Then it still says editing
+  assert.deepEqual(statesIn(root), ['editing']);
+  // When the owner discards and answers Yes
+  const left = editor.discard();
+  await settle();
+  await answerConfirm(root, true);
+  await left;
+  // Then version 4 is shown again and the status bar says editable
+  assert.equal(editor.state().editing, false);
+  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 4'));
+  assert.deepEqual(statesIn(root), ['editable']);
+  // When the owner edits again, makes a change and keeps
+  await editor.edit();
+  await editor.addStep('data');
+  await editor.keep();
+  // Then version 5 is shown outside edit mode and the status bar says editable
+  assert.equal(editor.state().editing, false);
+  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'));
+  assert.deepEqual(statesIn(root), ['editable']);
+  // When the owner shows the older version 2
+  await viewer.openHistory();
+  await viewer.showVersion(2);
+  // Then the status bar says read-only (Edit is offered only on the current version)
+  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 2'));
+  assert.deepEqual(statesIn(root), ['read-only']);
+  // When the owner opens ctx.one, whose kind is not editable
+  await viewer.open('ctx.one');
+  await settle();
+  // Then the status bar says read-only
+  assert.deepEqual(statesIn(root), ['read-only']);
+  // When the second account ben opens cp2.multi
+  const other = await editorPageWith({ mock: await seededV3Mock(['cp2.multi'], { login: 'ben' }) });
+  await other.viewer.start();
+  await other.viewer.open('cp2.multi');
+  await settle();
+  // Then its status bar says read-only
+  assert.deepEqual(statesIn(other.root), ['read-only']);
+});
```

```diff
--- installed: specs/mia/goals/G-V4.EDIT/test-requirements.md
+++ draft: specs/mia/amendments/A-213/specs/mia/goals/G-V4.EDIT/test-requirements.md
@@ -15,7 +15,7 @@
 | 4 | CR | Ability to fail, protected material, the injected text | TR-EDIT-006, TR-EDIT-007, TR-EDIT-008 |
 
 ### TR-EDIT-001 – Exact values
-- Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065, SMOKE-EDIT-001
+- Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065, TC-GA-074, TC-GA-075, SMOKE-EDIT-001
 - Requirement: REQ-API-070
 - Group: EX
 - Kind: unit
@@ -24,7 +24,8 @@
 - Credibility aspect: reference accuracy
 - Verified by: known answer
 - Sign-off: skimmed as a group
-- Status: Approved
+- Status: Draft
+- History: was Approved; 2026-11-29 TC-GA-074 and TC-GA-075 added to Applies to by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again
 
 ### TR-EDIT-002 – The golden store and VIEW's fixture graphs
 - Applies to: TC-IF-104-28 to TC-IF-104-32, TC-API-071 to TC-API-080, TC-WFM-192, TC-GA-052 to TC-GA-063, TC-GA-065 to TC-GA-073
@@ -49,7 +50,7 @@
 - Status: Approved
 
 ### TR-EDIT-004 – The page on the IF-104 v3 mock
-- Applies to: TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065
+- Applies to: TC-GA-052, TC-GA-053, TC-GA-055 to TC-GA-057, TC-GA-059, TC-GA-061 to TC-GA-065, TC-GA-074, TC-GA-075
 - Requirement: REQ-GA-061
 - Group: EP
 - Kind: setup
@@ -57,7 +58,8 @@
 - Rationale: the mock is only as good as its contract suite (decomposition rule); a JS mock cannot run the Python rule set, so the page checks stay inside the three rules the contract suite compares (D-669).
 - Credibility aspect: stand-in fidelity
 - Verified by: the IF-104 v3 contract suite on both sides
-- Status: Approved
+- Status: Draft
+- History: was Approved; 2026-11-29 TC-GA-074 and TC-GA-075 added to Applies to by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again
 
 ### TR-EDIT-005 – The real page in Firefox
 - Applies to: TC-GA-054, TC-GA-058, TC-GA-060, TC-GA-066 to TC-GA-073, TC-GA-039 (changed)
@@ -82,16 +84,16 @@
 - Status: Approved
 
 ### TR-EDIT-007 – Protected material
-- Applies to: TC-GA-039 (changed), TC-GA-058, TC-GA-067 (changed), TC-GA-069 (changed), TC-IF-104-28 to TC-IF-104-32
+- Applies to: TC-GA-039 (changed), TC-GA-058, TC-GA-067 (changed), TC-GA-069 (changed), TC-IF-104-28 to TC-IF-104-31, TC-IF-104-32 (changed), TC-GA-074, TC-GA-075
 - Requirement: REQ-GA-064
 - Group: CR
 - Kind: setup
-- Text: The protected checks of IF-104 v1 and v2 and of VIEW shall stay byte-identical to `goal/v4` except TC-GA-039 in `tests/acceptance/test_graph_view_browser.py`, which changes only by amendment A-211 (D-670; TC-GA-026 stays, REQ-GA-064 is met inside `drawing.js`), written outside the implementing session; the v3 suite files count only when byte-identical to those of EDIT's red commit (`plan-baseline-edit`), except `tests/acceptance/test_graph_edit_browser.py`, whose TC-GA-067 (Tab part) and TC-GA-069 change only by amendment A-212 (D-679: a Tab that leaves the focus on the same element, not cancelled by the page, counts as reaching the address bar and puts the focus on the body; this is the checks' only step that is not a key press, TR-VIEW-012), written outside the implementing session.
+- Text: The protected checks of IF-104 v1 and v2 and of VIEW shall stay byte-identical to `goal/v4` except TC-GA-039 in `tests/acceptance/test_graph_view_browser.py`, which changes only by amendment A-211 (D-670; TC-GA-026 stays, REQ-GA-064 is met inside `drawing.js`), written outside the implementing session; the v3 suite files count only when byte-identical to those of EDIT's red commit (`plan-baseline-edit`), except `tests/acceptance/test_graph_edit_browser.py`, whose TC-GA-067 (Tab part) and TC-GA-069 change only by amendment A-212 (D-679: a Tab that leaves the focus on the same element, not cancelled by the page, counts as reaching the address bar and puts the focus on the body; this is the checks' only step that is not a key press, TR-VIEW-012), written outside the implementing session; and except, by amendment A-213 (D-681, D-682), written outside the implementing session: `tests/acceptance/graph_edit_page.test.mjs` (TC-GA-074 and TC-GA-075 added, nothing else of the file changed), the v3 suites `tests/acceptance/contract/test_if_104_v3_graph_api.py` and `test_if_104_v3_graph_api.test.mjs` (only TC-IF-104-32 extended by the cases of IF-104 v3's interpretation of `change_header` and of the first header field named) and the v3 mocks `tests/helpers/mocks/if_104_v3_graph_api.py` and `if_104_v3_graph_api.mjs` (only the play-back of an editor's `change_header` entry).
 - Rationale: REQ-GA-043 and REQ-GA-064 change VIEW's behaviour; nothing else of v1, v2 or VIEW may change, and the implementing session must not adjust a check to its code.
 - Credibility aspect: reviewer independence
 - Verified by: the diff of the protected folders against `goal/v4` and `plan-baseline-edit` at Verify
-- Status: Approved
-- History: was Approved; 2026-11-29 TC-GA-067 and 069 added to the exceptions by amendment A-212 (D-679, T-06's stop condition), back to Draft for the owner to approve again
+- Status: Draft
+- History: was Approved; 2026-11-29 TC-GA-067 and 069 added to the exceptions by amendment A-212 (D-679, T-06's stop condition), back to Draft for the owner to approve again; 2026-11-29 TC-GA-074, TC-GA-075 and TC-IF-104-32 with the two v3 suite files and the two v3 mocks added to the exceptions by amendment A-213 (D-681, D-682), back to Draft for the owner to approve again
 
 ### TR-EDIT-008 – The injected text
 - Applies to: TC-GA-071
```

```diff
--- installed: specs/mia/deferred.md
+++ draft: specs/mia/amendments/A-213/specs/mia/deferred.md
@@ -634,3 +634,18 @@
 - Decision: D-502 (3), 2026-11-25
 - Sign-off: [X]
 - Status: open
+
+## TD-100 – A record check's refusal shows only on Keep, not in the rule report while editing
+- Kind: defer
+- Requirement: HR-008 ("every refused change shall be refused with the same rules while editing and on keep") and REQ-GA-073 (its rationale: the rule report names an unknown key of a closed type) of G-V4.EDIT (Verify V-1 and V-2 of G-V4.EDIT)
+- Interim criterion: route 8 `check` reports the workflow rules only; a change that a record check refuses (for example `schema_break` for the old type's keys after a type change) is offered for Keep and then refused on Keep with `refused`, its rule and detail, which the page names while keeping the working copy (REQ-GA-067, TC-GA-059); a step with an empty `toolbox_id` is kept until G-V4.CONTEXT's REQ-GTB-067 is merged, and after that refused on Keep the same way
+- Target: route 8 also reports the record check's refusal, so the page shows it in the rule report and withholds Keep before the owner tries (a contract case of IF-104 and a page check)
+- Reason: the owner accepted V-1 and V-2 as deviations for now, to be fixed after the merge of G-V4.EDIT (D-680); route 8 is also changed by G-V4.CONTEXT (T-04, the API's context entries), so the fix is planned together with it
+- Effort: about half a day (route 8 runs the record check of the sent graph and answers its refusal beside the rules; IF-104 v3 text, both mocks and a suite case; the page shows the refusal like a broken rule)
+- Risk of the gap: the owner is offered Keep for a change that Keep refuses, or keeps a processing step without a tool until REQ-GTB-067 is merged. Mitigation: the refusal is named on Keep and nothing of the working copy is lost; nothing is stored that the record check refuses
+- Owner: Stefan Reiterer
+- Trigger: the Plan of G-V4.CONTEXT's T-04 (the API's context entries), or 2026-12-31, whichever first
+- Target check: specified only
+- Decision: D-680, 2026-11-29
+- Sign-off: [ ]
+- Status: open
```

