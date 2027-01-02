"""
Browser checks of G-V4.EDITPLUS (level browser, stage 2): TC-GA-152, 163, 165, 166, 167 of specs/mia/goals/G-V4.EDITPLUS/test-spec.md, under
TR-EDITPLUS-001, 004, 005, 007 (amendment A-270), with TR-VIEW-010 to 013 for places, requests and colours. Firefox of Playwright for Python
(requirements-browser.txt), headless, 1500 x 900 (D-805), scale 1, en-US, a new context per check. The real provider and graph_app/ on one origin:
VIEW's server helper where VIEW's fixture graphs suffice (TC-GA-163, 165), EDITPLUS's (tests/helpers/editplus_server.py) where the check fills the
store or sets a copy. The checks read only the hooks of specs/mia/goals/G-V4.EDITPLUS/page-interface-note.md, EDIT's and VIEW's hooks, visible
text and what the API answers; they wait on page state, never on a fixed time. A hook that is not there fails the check within HOOK ms with
its name. Skipped with the reason where Playwright or its Firefox is missing, never passed.
TC-GA-166 reaches same_graph, kinds_differ and not_editable by rewriting the page's own copy request with Playwright's request routing (D-809).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_editplus_browser.py
"""
import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path[:0] = [REPO, os.path.join(TESTS, "helpers")]

from markers import mark          # noqa: E402
import edit_fixtures as fx        # noqa: E402
import editplus_server            # noqa: E402
import editplus_stores as es      # noqa: E402
import graph_view_data            # noqa: E402
import graph_view_server          # noqa: E402

STEP = 10000                      # ms, VIEW's step timeout (TR-VIEW-008)
HOOK = 5000                       # ms, the wait for an EDITPLUS hook: short, so a check fails fast while the page is not built
NEAR = 1                          # px, TR-EDITPLUS-001: a place read from the drawing
VIEWPORT = {"width": 1500, "height": 900}      # D-805, as EDIT's (D-666)
PASSWORDS = {"anna": "pw-anna", "ben": "pw-ben"}
HOSTILE = graph_view_data.HOSTILE
SENTENCE = "Changing is not possible now: the live store does not answer. What you see is MIA's copy."
SAVE = "[data-area=actions-row] #arrangement-save"
COPY_FORM = "[data-area=left-column] [data-copy-form]"
TARGET = "[data-copy-form] select[data-copy-target]"
NAME = "[data-copy-form] input[data-copy-name]"
COPY = "[data-copy-form] #copy-step"
MESSAGE = "[data-copy-form] [data-copy-message]"
BAND = "[data-status-band]"
TRY_AGAIN = "[data-status-band] [data-notice=live_unreachable] #store-try-again"

_playwright = _browser = _timeout = None


def setUpModule():
    global _playwright, _browser, _timeout
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise unittest.SkipTest("Playwright for Python is not installed (pip install -r requirements-browser.txt, TR-EDITPLUS-007)")
    _timeout = PlaywrightTimeout
    _playwright = sync_playwright().start()
    try:
        _browser = _playwright.firefox.launch(headless=True)
    except Exception as err:                                        # the Firefox build is not installed
        _playwright.stop()
        raise unittest.SkipTest("Playwright's Firefox cannot start (python -m playwright install firefox): %s" % err)
    print("browser: firefox %s" % _browser.version, file=sys.stderr)


def tearDownModule():
    if _browser:
        _browser.close()
    if _playwright:
        _playwright.stop()


class EditPlusBrowserCheck(unittest.TestCase):

    def setUp(self):
        self.requests, self.dialogs = [], []

    def serve(self, server):
        self.server = server
        self.addCleanup(server.stop)
        return server

    # ---- the page, as EDIT's checks open it (TR-EDIT-005), at D-805's size

    def page(self, user="anna", color_scheme="light"):
        """a new context logged in as `user` through /api/login, the page loaded at /graph/, every request and browser dialog recorded"""
        context = _browser.new_context(viewport=VIEWPORT, device_scale_factor=1, locale="en-US", color_scheme=color_scheme)
        self.addCleanup(context.close)
        context.set_default_timeout(STEP)
        answer = context.request.post(self.server.url + "/api/login", data=json.dumps({"user": user, "password": PASSWORDS[user]}),
                                      headers={"Content-Type": "application/json", "Origin": self.server.origin})
        self.assertEqual(answer.status, 200, "login as %s" % user)
        page = context.new_page()
        page.on("request", lambda r: self.requests.append((r.method, r.url)))
        page.on("dialog", lambda d: (self.dialogs.append((d.type, d.message)), d.dismiss()))
        page.goto(self.server.url + "/graph/")
        page.wait_for_selector("[data-area=graph-list]")
        return page

    def call(self, page, method, path, body=None):
        """an API call with the page's session, outside the page; (status, answer)"""
        answer = page.context.request.fetch(self.server.url + path, method=method, data=None if body is None else json.dumps(body),
                                            headers={"Content-Type": "application/json", "Origin": self.server.origin})
        try:
            return answer.status, answer.json()
        except Exception:
            return answer.status, answer.text()

    def versions(self, page, graph_id):
        status, answer = self.call(page, "GET", "/api/v2/graphs/%s/versions" % graph_id)
        self.assertEqual(status, 200, answer)
        return sorted(v["version"] for v in answer)

    def open(self, page, graph_id):
        page.click('[data-graph-id="%s"]' % graph_id)
        self.opened(page, graph_id)

    def opened(self, page, graph_id):
        """waits until `graph_id` is the open graph and its picture has settled: `settled` alone is still true from the graph before (A-412)"""
        page.wait_for_function("""(id) => document.querySelector(`[data-graph-id="${id}"]`)?.getAttribute('aria-current') === 'true'
            && window.graphViewTest?.settled === true""", arg=graph_id, timeout=STEP)

    def hook(self, page, call):
        return page.evaluate("() => window.graphViewTest.%s" % call)

    def computed(self, page, prop, value):
        """the browser's own resolution of a CSS value (TR-VIEW-013)"""
        return page.evaluate("""([prop, value]) => { const p = document.createElement('div'); p.style.setProperty(prop, value);
            document.body.append(p); const c = getComputedStyle(p).getPropertyValue(prop); p.remove(); return c; }""", [prop, value])

    def need(self, page, selector, state="attached"):
        """the first element of `selector`, waited for at most HOOK ms; a missing hook fails the check with its name"""
        try:
            page.wait_for_selector(selector, state=state, timeout=HOOK)
        except _timeout:
            self.fail("%s not found (%s within %d ms; page-interface-note.md of G-V4.EDITPLUS)" % (selector, state, HOOK))
        return page.locator(selector).first

    def holds(self, page, selector, text):
        """waits until the first element of `selector` holds `text`; returns its text"""
        try:
            page.wait_for_function("([s, t]) => { const e = document.querySelector(s); return !!e && e.textContent.includes(t); }", arg=[selector, text], timeout=STEP)
        except _timeout:
            self.fail("%s does not hold %r" % (selector, text))
        return page.locator(selector).first.inner_text()

    def shows(self, page, text):
        self.holds(page, "[data-area=status-bar]", text)

    def select_step(self, page, step_id):
        """the step chosen in VIEW's step list, found by attribute so that any ID works"""
        items = page.locator("[data-step-id]")
        for i in range(items.count()):
            if items.nth(i).get_attribute("data-step-id") == step_id:
                items.nth(i).click()
                return
        self.fail("no [data-step-id] for %r" % step_id)

    def offered(self, page, selector):
        """a control the page offers: there, visible and enabled"""
        el = page.locator(selector)
        return el.count() > 0 and el.first.is_visible() and el.first.is_enabled() and el.first.get_attribute("aria-disabled") != "true"

    def drag(self, page, step_id, dx, dy):
        """the owner drags a step by (dx, dy) screen pixels (VIEW's TC-GA-032 way)"""
        at = self.hook(page, "domPosition(%s)" % json.dumps(step_id))
        page.mouse.move(at["x"], at["y"])
        page.mouse.down()
        page.mouse.move(at["x"] + dx / 2, at["y"] + dy / 2, steps=5)
        page.mouse.move(at["x"] + dx, at["y"] + dy, steps=5)
        page.mouse.up()

    def copy_into(self, page, target, step_id):
        """the copy form of `step_id` (selected in the step list) with `target` chosen, then Copy pressed"""
        self.select_step(page, step_id)
        self.need(page, TARGET, "visible").select_option(target)
        self.need(page, COPY, "visible").click()

    def near(self, got, want, what):
        self.assertTrue(abs(got["x"] - want["x"]) <= NEAR and abs(got["y"] - want["y"]) <= NEAR, "%s: %s vs %s" % (what, got, want))

    # ---- the checks

    @mark.req("REQ-GA-152")
    def test_TC_GA_152_copy_form_and_refusal_as_text(self):
        """TC-GA-152: the hostile step of sample.code copied into plan.b again: the target list, the name field and the refusal show the ID as stored; no element, no dialog.
        Example: name field value == HOSTILE; the refusal (409 name_taken) names HOSTILE as text; img, script, b counts unchanged; no dialog."""
        # Given a throw-away files store with VIEW's sample.code and plan.b; the hostile step copied once into plan.b through route 14
        self.serve(editplus_server.start(lambda b: (graph_view_data.seed(b, ids=["sample.code"]), fx.save_graph(b, fx.plan_b()))))
        page = self.page()
        status, answer = self.call(page, "POST", "/api/v2/graphs/sample.code/copy-step", {"step": HOSTILE, "target": "plan.b"})
        self.assertEqual(status, 200, "route 14 did not copy the hostile step: %s %s" % (status, str(answer)[:120]))
        self.open(page, "sample.code")
        counts = page.evaluate("() => ['img', 'script', 'b'].map((t) => document.querySelectorAll(t).length)")
        # When the owner selects the hostile step and copies it into plan.b again
        self.select_step(page, HOSTILE)
        name = self.need(page, NAME, "visible").input_value()
        options = [o.strip() for o in self.need(page, TARGET).locator("option").all_inner_texts()]
        self.need(page, TARGET).select_option("plan.b")
        self.need(page, COPY, "visible").click()
        message = self.holds(page, MESSAGE, HOSTILE)
        # Then the target list, the name field and the refusal show the step's ID exactly as stored
        self.assertIn("plan.b", options)
        self.assertEqual(name, HOSTILE)
        self.assertIn(HOSTILE, message)
        # And no img, script or b element was made and no dialog opened
        self.assertEqual(page.evaluate("() => ['img', 'script', 'b'].map((t) => document.querySelectorAll(t).length)"), counts)
        self.assertEqual(self.dialogs, [])

    @mark.req("REQ-GA-158")
    def test_TC_GA_163_untrusted_and_missing_borders_in_both_themes(self):
        """TC-GA-163: in light and in dark the untrusted step's border is the theme's --danger and solid, the missing step's its --text-muted and dashed.
        Example: light -> border(HOSTILE) = {colour: var(--danger), dashed: false}, border('var.gone') = {colour: var(--text-muted), dashed: true}; the same in dark."""
        # Given Firefox with sample.code and sample.broken on a throw-away files store
        try:
            self.serve(graph_view_server.start(ids=["sample.code", "sample.broken"]))
        except RuntimeError as err:
            self.fail(str(err))
        page = self.page()
        for theme in ("light", "dark"):
            # When both graphs are shown in the theme chosen in the main app (mia.theme)
            page.evaluate("(c) => localStorage.setItem('mia.theme', c)", theme)
            page.reload()
            page.wait_for_selector("[data-area=graph-list]")
            danger, muted = self.computed(page, "color", "var(--danger)"), self.computed(page, "color", "var(--text-muted)")
            self.open(page, "sample.code")
            if not page.evaluate("() => typeof window.graphViewTest.border === 'function'"):
                self.fail("window.graphViewTest.border(id) not found (page-interface-note.md of G-V4.EDITPLUS)")
            untrusted = self.hook(page, "border(%s)" % json.dumps(HOSTILE))
            self.open(page, "sample.broken")
            missing = self.hook(page, "border('var.gone')")
            # Then the untrusted border has the colour of --danger and is solid, the missing one that of --text-muted and is dashed
            self.assertEqual((untrusted["colour"], untrusted["dashed"]), (danger, False), theme)
            self.assertEqual((missing["colour"], missing["dashed"]), (muted, True), theme)
            # And the two differ
            self.assertNotEqual(untrusted["colour"], missing["colour"], theme)

    @mark.req("HR-015", "REQ-GA-141", "REQ-GA-143")
    def test_TC_GA_165_ac_3_the_arrangement_reopened(self):
        """TC-GA-165 (HR-015): saved places come back for the owner and the second account; the last save counts; a kept step keeps its place; no version, no record entry.
        Example: three steps dragged, saved, reopened -> each within 1 px; ben sees the same; var.out moved again in a second page -> that place; versions 1 to 4 before and after."""
        # Given Firefox on a throw-away store with cp2.multi, the owner logged in
        try:
            self.serve(graph_view_server.start(ids=["cp2.multi"]))
        except RuntimeError as err:
            self.fail(str(err))
        page = self.page()
        self.open(page, "cp2.multi")
        versions, changes = self.versions(page, "cp2.multi"), self.call(page, "GET", "/api/v2/graphs/cp2.multi/changes")[1]
        # When the owner drags the three steps, presses "Save arrangement" and closes the page
        for n, step in enumerate(("var.in", "step.write", "var.out")):
            self.drag(page, step, 40 + 10 * n, 60)
        saved = self.hook(page, "positions()")
        self.need(page, SAVE, "visible").click()
        self.holds(page, BAND, "Arrangement saved")
        page.context.close()
        # Then on opening it again every step is at its saved place, for the owner and for the second account
        for user in ("anna", "ben"):
            again = self.page(user)
            self.open(again, "cp2.multi")
            shown = self.hook(again, "positions()")
            for step in saved:
                self.near(shown[step], saved[step], "%s, %s" % (user, step))
        # When a second owner page moves var.out again and saves, and the first page is opened again
        second = self.page()
        self.open(second, "cp2.multi")
        self.drag(second, "var.out", 0, 80)
        moved = self.hook(second, "positions()")["var.out"]
        self.need(second, SAVE, "visible").click()
        self.holds(second, BAND, "Arrangement saved")
        first = self.page()
        self.open(first, "cp2.multi")
        # Then var.out is at the second place: the last save counts
        self.near(self.hook(first, "positions()")["var.out"], moved, "var.out after the second save")
        # And the arrangement saves wrote no version and no entry of the record of changes
        self.assertEqual(self.versions(first, "cp2.multi"), versions)
        self.assertEqual(self.call(first, "GET", "/api/v2/graphs/cp2.multi/changes")[1], changes)
        # When the owner edits, adds a data step (placed where the drawing puts it), keeps and opens the graph again
        self.need(first, "#edit-start", "visible").click()
        self.need(first, "select[data-add-type]").select_option("data")
        before = set(self.hook(first, "positions()"))
        first.click("#add-step")
        first.wait_for_function("(n) => Object.keys(window.graphViewTest.positions()).length === n", arg=len(before) + 1, timeout=STEP)
        added = [s for s in self.hook(first, "positions()") if s not in before][0]
        placed = self.hook(first, "positions()")[added]
        self.need(first, "#edit-keep", "visible").click()
        self.shows(first, "version 5")
        reopened = self.page()
        self.open(reopened, "cp2.multi")
        # Then the kept step is at its place
        self.near(self.hook(reopened, "positions()")[added], placed, added)

    @mark.req("HR-016", "REQ-GA-149", "REQ-GA-150", "REQ-GA-151")
    def test_TC_GA_166_an_independent_copy_and_refusals_that_write_nothing(self):
        """TC-GA-166 (HR-016): a copy through the page is one new version of plan.b with one add_step entry, independent of the source; each refusal is named and writes nothing.
        Example: copy step.write -> plan.b version 2; step.write changed in cp2.multi and kept (version 5) -> plan.b's copy unchanged; again -> name_taken;
        rewritten to cp2.multi -> same_graph; to ctx.one -> kinds_differ; demo.two n1 to demo.one -> not_editable; versions unchanged."""
        # Given the real v3 backend with the registry that adds demo (as TC-API-073), the golden store with demo.one, demo.two and the toolbox
        import graph_rule_set
        patch = mock.patch.dict(graph_rule_set.KINDS, es.DEMO_KIND)
        patch.start()
        self.addCleanup(patch.stop)
        self.serve(editplus_server.start(lambda b: (es.golden_with_extras(b), fx.put_toolbox(b))))
        page = self.page()
        self.open(page, "cp2.multi")
        source = next(n for n in self.call(page, "GET", "/api/v2/graphs/cp2.multi")[1]["graph"]["nodes"] if n["id"] == "step.write")["data"]
        # When the owner copies step.write of cp2.multi into plan.b
        self.copy_into(page, "plan.b", "step.write")
        self.holds(page, BAND, "plan.b is now version 2")
        # And changes step.write in cp2.multi and keeps
        self.need(page, "#edit-start", "visible").click()
        self.select_step(page, "step.write")
        self.need(page, '[data-form-field="toolbox_id"]', "visible").select_option("a.one")
        self.need(page, "#edit-keep", "visible").click()
        self.shows(page, "version 5")
        # Then plan.b has one new version with step.write as the source had it, and one add_step entry; the change did not reach it
        status, plan = self.call(page, "GET", "/api/v2/graphs/plan.b")
        self.assertEqual((status, plan["version"]), (200, 2), plan)
        self.assertEqual(next(n for n in plan["graph"]["nodes"] if n["id"] == "step.write")["data"], source)
        last = self.call(page, "GET", "/api/v2/graphs/plan.b/changes")[1][-1]
        self.assertEqual([(e["op"], e["target"]) for e in last["entries"]], [("add_step", "step.write")])
        counts = {g: self.versions(page, g) for g in ("cp2.multi", "plan.b", "ctx.one", "demo.one", "demo.two")}
        # When the owner copies it again (name_taken), and three copies whose request the check rewrites on the way (D-809)
        self.copy_into(page, "plan.b", "step.write")
        self.holds(page, MESSAGE, "step.write")
        fired = []

        def rewrite(path, body):
            def handler(route):
                fired.append(path)
                sent = dict(json.loads(route.request.post_data or "{}"), **body)
                route.continue_(url=self.server.url + path, post_data=json.dumps(sent))
            return handler
        for path, body, words in (("/api/v2/graphs/cp2.multi/copy-step", {"target": "cp2.multi"}, ["the same graph"]),
                                  ("/api/v2/graphs/cp2.multi/copy-step", {"target": "ctx.one"}, ["workflow", "context"]),
                                  ("/api/v2/graphs/demo.two/copy-step", {"step": "n1", "target": "demo.one", "name": "n1"}, [es.NO_PROFILE])):
            page.route("**/copy-step", rewrite(path, body))
            before = len(fired)
            self.need(page, COPY, "visible").click()
            # Then each refusal is named in the form
            for word in words:
                self.holds(page, MESSAGE, word)
            self.assertEqual(len(fired), before + 1, "the rewrite of %s did not fire" % path)
            page.unroute("**/copy-step")
        # And no refusal wrote a version; cp2.multi has only the version of the owner's change
        self.assertEqual({g: self.versions(page, g) for g in counts}, counts)
        self.assertEqual(counts["cp2.multi"], [1, 2, 3, 4, 5])

    @mark.req("HR-017", "REQ-GA-153", "REQ-GA-154", "REQ-GA-156", "REQ-API-102", "REQ-API-104")
    def test_TC_GA_167_live_store_first_read_only_when_it_is_gone(self):
        """TC-GA-167 (HR-017): with a copy set, a Keep is shown at once from the copy; with the live store's folder away the page is read-only with its reason,
        a write is refused and nothing changes; after the folder is back and "Try again" the controls come back.
        Example: Keep on cp2.multi v6 -> version 7 shown; folder renamed -> no #edit-start, #arrangement-save, [data-copy-form], the sentence; PUT -> 503; renamed back,
        Try again -> controls offered."""
        # Given the backend reading a files copy, writing a files live store (AC-006, the copy synced first: with a lag the page's Keep is a conflict)
        from storage_files import FileBackend
        live, copy = es.copy_store(self, synced=True)
        self.serve(editplus_server.start(copy=(live, copy)))
        page = self.page()
        self.open(page, "cp2.multi")
        self.shows(page, "version 6")
        # When the owner keeps a change of cp2.multi
        self.need(page, "#edit-start", "visible").click()
        self.need(page, "select[data-add-type]").select_option("data")
        page.click("#add-step")
        self.need(page, "#edit-keep", "visible").click()
        # Then the kept version is shown at once, read from the copy
        self.shows(page, "version 7")
        self.assertEqual(len(FileBackend(copy).versions("graphs", "cp2.multi")), 7)
        # When the live store's folder is taken away and the page reloaded
        os.rename(live, live + ".away")
        self.addCleanup(lambda: os.path.exists(live + ".away") and os.rename(live + ".away", live))
        copy_before = es.records(FileBackend(copy), "cp2.multi")
        page.reload()
        page.wait_for_selector("[data-area=graph-list]")
        self.open(page, "cp2.multi")
        self.select_step(page, "step.write")
        # Then the graph is drawn and the page is read-only with its reason
        self.holds(page, BAND, SENTENCE)
        for control in ("#edit-start", SAVE):
            self.assertFalse(self.offered(page, control), "%s offered with the live store away" % control)
        self.assertFalse(self.offered(page, COPY_FORM), "copy form offered with the live store away")
        # And a write sent anyway is refused, and neither store changes
        graph = self.call(page, "GET", "/api/v2/graphs/cp2.multi")[1]["graph"]
        status, answer = self.call(page, "PUT", "/api/v2/graphs/cp2.multi", {"graph": {k: graph[k] for k in ("description", "nodes", "edges")}})
        self.assertEqual((status, (answer or {}).get("error") if isinstance(answer, dict) else answer), (503, "store_unreachable"))
        self.assertEqual(es.records(FileBackend(copy), "cp2.multi"), copy_before)
        self.assertEqual(len(FileBackend(live + ".away").versions("graphs", "cp2.multi")), 7)
        # When "Try again" is pressed with the folder still away, then the folder is put back and "Try again" pressed
        self.need(page, TRY_AGAIN, "visible").click()
        self.holds(page, BAND, SENTENCE)
        os.rename(live + ".away", live)
        self.need(page, TRY_AGAIN, "visible").click()
        # Then the controls are offered again
        self.need(page, "#edit-start", "visible")
        page.wait_for_function("() => { const b = document.querySelector('#edit-start'); return b && !b.disabled; }", timeout=STEP)
        self.assertTrue(self.offered(page, SAVE), "Save arrangement not offered after the live store came back")


if __name__ == "__main__":
    unittest.main()
