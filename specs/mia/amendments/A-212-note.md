# A-212: Tab past the last control in the headless browser (G-V4.EDIT, 2026-11-29)

Status: **drafted** (2026-11-29), for the owner's approval; the box below is the owner's to tick. Written outside the implementing session (TR-EDIT-007).

- From: D-679 (owner, 2026-11-29) and T-06's stop condition (`792d532b`, `specs/mia/goals/G-V4.EDIT/implementation-log.md`, section T-06): TC-GA-067's Tab part and TC-GA-069 walk the page with Tab and need to get from the side panel back to the page's start. Headed Firefox goes from the last control to its toolbar (the address bar) and with the next Tab to the page's start; Playwright 1.64.1's headless Firefox 157 keeps the focus on the last control (probe `x a b b b b`; on the graph page `#history-open`). With REQ-GA-079's and 083's order, the two checks can only pass on a page with a focus trap, which keeps keyboard users from the browser's toolbar.
- What changes (protected, `tests/acceptance/test_graph_edit_browser.py`), only the Tab handling of TC-GA-067 and 069:
  - a new helper `tab(page)`: one Tab press; when the focus is on the same element afterwards (not the body) and the page did not cancel the Tab (`defaultPrevented` of the keydown, read through a capture listener on `window`, which runs before any listener of the page), the Tab counts as reaching the address bar: the focus goes to the body (`body.tabIndex = -1; body.focus(); body.removeAttribute('tabindex')`), so the next Tab starts at the top of the page, as in headed Firefox.
  - `focus_trail` (TC-GA-067) and `reach` (TC-GA-069; also its Tab at a list's end) press Tab through `tab`. ArrowDown inside a list is unchanged: there an unmoved focus is the list's end, not the page's.
  - the module docstring names the emulation, D-679 and A-212; the docstrings of `focus_trail` and `reach` name `tab`.
- Not changed: every expectation, order, limit and marker; TC-GA-069's single Tab that leaves the value field (it applies the value, it does not walk to the page's end); every other check of the file; VIEW's and IF-104's checks.
- Other plan files: TR-EDIT-007 (`test-requirements.md`) names TC-GA-067 and 069 as changed by A-212, Status back to Draft with a History line (the owner approves again). `test-spec.md`: a paragraph on the page's end in headless Firefox, a note in TC-GA-067's scenario ("from the address bar") and in TC-GA-069's Given, each with a History note. The body focus is the checks' only step that is not a key press (TR-VIEW-012 via TR-EDIT-005): it moves the focus only to the body, never to a control, so no control is reached without a key.
- How: draft in `specs/mia/amendments/A-212/tests/acceptance/`, installed by the owner with `tools/apply_amendment_a212.sh` (look first, then `--do`).

## Why the emulation lets no trap and no wrong order pass

- It acts only when a Tab moved nothing and the page did not cancel it, which is exactly headless Firefox's own behaviour at the page's end. Then it puts the focus on the body, never on a control: whatever the checks reach afterwards they reach by Tab from the top of the page, in the page's own order.
- **A focus trap** (the page sends the focus from the last control back to its first) moves the focus itself, so `tab` never acts: the pass of `focus_trail` never comes back to the body and TC-GA-067 reads the walk from where the focus stood (step.write in the step list), so Edit, Undo and Redo come after the picture and the order check fails. A page that **cancels** Tab at the last control (focus stays, `defaultPrevented`) gets no body either: TC-GA-067 never reaches Edit, TC-GA-069 never gets back to the step list. Without the `defaultPrevented` test that second trap would look like headless Firefox's end and pass; with it, it fails.
- **A wrong order** (the actions row after the picture, VIEW's old order) still goes through the page's order after the body: TC-GA-067's first-reached order is checked as before and fails.
- TC-GA-069 checks that every step can be done by keyboard (REQ-GA-085), not the order: on the cycling-trap page and on the wrong-order page it passes, as it would in headed Firefox without the amendment (its `reach` Tabs on until the control comes). The order and the trap are TC-GA-067's to catch (REQ-GA-083), and it does.
- What it cannot tell apart: a page that keeps the focus on its last control without cancelling the Tab is, for headless Firefox, its normal end; in headed Firefox the same page goes to the toolbar. So nothing a person meets in the real browser is let through.
- Option not taken (would change more than the Tab handling, so outside D-679): `focus_trail` could require the pass from body to body to close (two body marks); with the emulation a correct page always closes it, and a cycling trap would then fail whatever the starting focus. TC-GA-067 catches the trap today only because its walk starts mid-page.

## The diff (installed -> draft)

```diff
--- installed: tests/acceptance/test_graph_edit_browser.py
+++ draft: specs/mia/amendments/A-212/tests/acceptance/test_graph_edit_browser.py
@@ -7,6 +7,9 @@
 VIEW's hooks (specs/mia/goals/G-V4.VIEW/page-interface-note.md), visible text and what the API answers. They wait on page state; the only fixed wait
 is TC-GA-058's 2 s hold. A hook that is not there fails the check within HOOK ms with its name. Skipped with the reason where Playwright or its
 Firefox is missing, never passed.
+TC-GA-067's Tab part and TC-GA-069 press Tab through `tab`: headed Firefox goes from the page's last control to its toolbar and from there to the page's start;
+headless Firefox keeps the focus on the last control. So a Tab that leaves the focus where it was, outside the body and not cancelled by the page,
+counts as reaching the address bar, and the focus is put on the body, from where the next Tab starts at the top of the page (D-679, amendment A-212).
 Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_edit_browser.py
 """
 import glob
@@ -475,8 +478,19 @@
         self.assertEqual(page.locator("[data-area=side-panel]").count(), 0)
         self.assertEqual(round(page.locator("[data-area=picture]").bounding_box()["width"]), wide)
 
+    def tab(self, page):
+        """one Tab, with the page's end as headed Firefox has it (D-679, A-212): a Tab that leaves the focus on the same element (not the body), and that
+        the page did not cancel, reached the address bar; the focus then goes to the body, so the next Tab starts at the top of the page. A page that
+        moves the focus itself (a trap that sends it back to the top) or cancels the Tab never gets the body, so the pass from body to body never closes"""
+        page.evaluate("() => { window.__tabEvent = null; addEventListener('keydown', e => { window.__tabEvent = e; }, {capture: true, once: true}); }")
+        before = page.evaluate_handle("() => document.activeElement")
+        page.keyboard.press("Tab")
+        if page.evaluate("""h => { const a = document.activeElement, e = window.__tabEvent;
+                return a === h && a !== document.body && a !== document.documentElement && !!e && !e.defaultPrevented; }""", before):
+            page.evaluate("() => { const b = document.body; b.tabIndex = -1; b.focus(); b.removeAttribute('tabindex'); }")
+
     def focus_trail(self, page, limit=200):
-        """Tab only: the group of the focused element after each press, for one full pass from the address bar (body) back to it"""
+        """Tab only (`tab`): the group of the focused element after each press, for one full pass from the address bar (body) back to it"""
         describe = """() => { const a = document.activeElement;
             if (!a || a === document.body || a === document.documentElement) return 'body';
             if (a.id === 'edit-start') return 'edit'; if (a.id === 'edit-undo') return 'undo'; if (a.id === 'edit-redo') return 'redo';
@@ -492,7 +506,7 @@
             return a.tagName.toLowerCase(); }"""
         trail = []
         for _ in range(limit):
-            page.keyboard.press("Tab")
+            self.tab(page)
             trail.append(page.evaluate(describe))
             if trail.count("body") == 2:
                 break
@@ -594,7 +608,7 @@
             self.assertEqual(COLOUR_LITERAL.findall(text), [], os.path.relpath(path, REPO))
 
     def reach(self, page, selector, list_item=None, limit=120):
-        """Tab (and ArrowDown inside the list `list_item`) until the focused element matches `selector`; the focus is read after every key (TR-VIEW-012)"""
+        """Tab (`tab`; ArrowDown inside the list `list_item`) until the focused element matches `selector`; the focus is read after every key (TR-VIEW-012)"""
         focused = lambda: page.evaluate("""() => { const a = document.activeElement; if (!a || a === document.body) return 'body';
             return a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') + [...a.attributes].filter(x => x.name.startsWith('data-')).map(x => '[' + x.name + '=' + x.value + ']').join(''); }""")
         matches = lambda: page.evaluate("s => !!document.activeElement && document.activeElement.matches(s)", selector)
@@ -603,9 +617,12 @@
             if matches():
                 return
             in_list = list_item and page.evaluate("s => !!document.activeElement && document.activeElement.matches(s)", list_item)
-            page.keyboard.press("ArrowDown" if in_list else "Tab")
+            if in_list:
+                page.keyboard.press("ArrowDown")
+            else:
+                self.tab(page)
             if in_list and focused() == trail[-1]:
-                page.keyboard.press("Tab")                                 # the list's end
+                self.tab(page)                                             # the list's end
             trail.append(focused())
         self.fail("%s not reached by keyboard; focus went %s" % (selector, trail[-12:]))
 
```

## Scratch evidence (2026-11-29, not in the repository)

Scratch copy `/home/maldun/.claude-work/jobs/380e92d6/tmp/scratch-a212` (`git archive` of `goal/v4.edit` at `ba7bb976`, the draft installed there), `/home/maldun/prog/Python/venvs/mia312/bin/python`, Playwright 1.64.1, headless Firefox 157.0.

| Page | Run | TC-GA-067 | TC-GA-069 |
|---|---|---|---|
| T-06's page, draft installed | 3 runs | green 3 of 3 | green 3 of 3 |
| T-06's page, the installed (unchanged) file | 1 | red | red (T-06's stop, reproduced) |
| (a) wrong order: `root.insertBefore(actionsRow, leftColumn)` removed in `graph_app/editor.js` (VIEW's order, actions row after the picture) | 1 | **red**: first-reached order `[29, 30, 31, 9, 13, 15]` (Edit, Undo, Redo after the steps and the picture) | green (no order check, see above) |
| (b) focus trap: Tab on the last control focuses the page's first control (`preventDefault`) | 1 | **red**: order `[27, 28, 29, 0, 2, 4]`, the pass never returns to the body | green (no trap check, see above) |
| (b2) Tab cancelled on the last control, the focus stays | 1 | **red**: "Tab never reached edit" (trail ends on `history`) | **red**: the step list not reached, focus stays on `#history-open` |
| T-06's page, whole draft file | 1 | 11 of 11 green (TC-GA-054, 058, 060, 066 to 073) | |

The defects were made in the scratch copy's `graph_app/editor.js` only and undone afterwards (compared byte for byte with `ba7bb976`).

- Approval: [X] the owner
