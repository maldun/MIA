"""
Browser checks of the graph editor (G-V4.EDIT, level browser, stage 2): TC-GA-054, 058, 060, 066 to 073 of specs/mia/goals/G-V4.EDIT/test-spec.md,
under TR-EDIT-003 (throw-away stores), TR-EDIT-005 (the real page in Firefox) and TR-EDIT-008 (the injected text), with TR-VIEW-010 to 013 for
places, requests, keys and colours. TC-GA-072's assertion on Keep's requests changed by amendment A-270 (G-V4.EDITPLUS: the arrangement save
after Keep). Firefox of Playwright for Python 1.64.1 (requirements-browser.txt), headless, 1500 x 900, scale 1, en-US, a new
context per check; VIEW's server helper unchanged (tests/helpers/graph_view_server.py: the real provider and graph_app/ on one origin, a seeded
throw-away store, anna the owner, ben the second account). The checks read only the hooks of specs/mia/goals/G-V4.EDIT/page-interface-note.md,
VIEW's hooks (specs/mia/goals/G-V4.VIEW/page-interface-note.md), visible text and what the API answers. They wait on page state; the only fixed wait
is TC-GA-058's 2 s hold. A hook that is not there fails the check within HOOK ms with its name. Skipped with the reason where Playwright or its
Firefox is missing, never passed.
TC-GA-067's Tab part and TC-GA-069 press Tab through `tab`: headed Firefox goes from the page's last control to its toolbar and from there to the page's start;
headless Firefox keeps the focus on the last control. So a Tab that leaves the focus where it was, outside the body and not cancelled by the page,
counts as reaching the address bar, and the focus is put on the body, from where the next Tab starts at the top of the page (D-679, amendment A-212).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_edit_browser.py
"""
import glob
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path.insert(0, os.path.join(TESTS, "helpers"))

from markers import mark          # noqa: E402
import graph_view_server          # noqa: E402

STEP = 10000                      # ms, VIEW's step timeout (TR-VIEW-008), for page state of a page that has the hook
HOOK = 5000                       # ms, the wait for an editor hook: short, so a check fails fast while the page is not built
NEAR = 2                          # px, TC-GA-058's tolerance
VIEWPORT = {"width": 1500, "height": 900}      # TR-EDIT-005: the width at which the owner judged layout B
PASSWORDS = graph_view_server.PASSWORDS
HOSTILE = '<img src=x onerror=alert(1)> step "quoted" & more'
LONG = ("a long text " * 13)[:150] + "\n" + ("b" * 149)       # TR-EDIT-008: 300 characters with a new line
PAYLOADS = (HOSTILE, "<script>alert(1)</script>", '"><b>x</b>', "&lt;i&gt;", LONG)
PARTS = ["rules", "add-step", "connect", "form", "changes", "keep", "discard"]       # REQ-GA-079's order
EDITOR_CONTROLS = ("#edit-start", "#edit-undo", "#edit-redo", "#restore-shown", "[data-restore]", "[data-area=side-panel]", "[data-part]",
                   "dialog[data-confirm]", "#edit-keep", "#edit-discard")
COLOUR_LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(")

_playwright = _browser = _timeout = None


def setUpModule():
    global _playwright, _browser, _timeout
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise unittest.SkipTest("Playwright for Python is not installed (pip install -r requirements-browser.txt, TR-EDIT-005)")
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


def content(graph):
    """description, steps and connections of a graph or working copy, sorted by ID, for an exact comparison"""
    return {"description": graph.get("description"),
            "nodes": sorted(({"id": n["id"], "data": n.get("data", {})} for n in graph["nodes"]), key=lambda n: n["id"]),
            "edges": sorted(({"id": e["id"], "from": e["from"], "to": e["to"], "data": e.get("data", {})} for e in graph["edges"]), key=lambda e: e["id"])}


class EditBrowserCheck(unittest.TestCase):

    def setUp(self):
        try:
            self.server = graph_view_server.start()
        except RuntimeError as err:
            self.fail(str(err))
        self.addCleanup(self.server.stop)
        self.requests, self.dialogs, self.checks = [], [], []

    # ---- the page, as VIEW's checks open it (TR-VIEW-008, 011), at TR-EDIT-005's size

    def page(self, user="anna", color_scheme="light"):
        """a new context logged in as `user` through /api/login, the page loaded at /graph/, every request, browser dialog and check answer recorded"""
        context = _browser.new_context(viewport=VIEWPORT, device_scale_factor=1, locale="en-US", color_scheme=color_scheme)
        self.addCleanup(context.close)
        context.set_default_timeout(STEP)
        answer = context.request.post(self.server.url + "/api/login", data=json.dumps({"user": user, "password": PASSWORDS[user]}),
                                      headers={"Content-Type": "application/json", "Origin": self.server.origin})
        self.assertEqual(answer.status, 200, "login as %s" % user)
        page = context.new_page()
        page.on("request", lambda r: self.requests.append((r.method, r.url)))
        page.on("dialog", lambda d: (self.dialogs.append((d.type, d.message)), d.dismiss()))
        page.on("response", lambda r: self.checks.append(r) if r.request.method == "POST" and r.url.split("?")[0].endswith("/check") else None)
        page.goto(self.server.url + "/graph/")
        page.wait_for_selector("[data-area=graph-list]")
        return page

    def call(self, page, method, path, body=None):
        """an API call with the page's session, outside the page (not in the request record); (status, answer)"""
        answer = page.context.request.fetch(self.server.url + path, method=method, data=None if body is None else json.dumps(body),
                                            headers={"Content-Type": "application/json", "Origin": self.server.origin})
        try:
            return answer.status, answer.json()
        except Exception:
            return answer.status, answer.text()

    def stored(self, page, graph_id, version=None):
        """the read answer of route 4 for the current version or `version`"""
        status, answer = self.call(page, "GET", "/api/v2/graphs/%s%s" % (graph_id, "" if version is None else "?version=%d" % version))
        self.assertEqual(status, 200, answer)
        return answer

    def open(self, page, graph_id):
        page.click('[data-graph-id="%s"]' % graph_id)
        self.settled(page)

    def settled(self, page):
        page.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true", timeout=STEP)   # TR-VIEW-010

    def view(self, page, call):
        return page.evaluate("() => window.graphViewTest.%s" % call)

    def step_item(self, page, step_id):
        """the step list's item of `step_id` (VIEW's hook), found by attribute so that any ID works"""
        items = page.locator("[data-step-id]")
        for i in range(items.count()):
            if items.nth(i).get_attribute("data-step-id") == step_id:
                return items.nth(i)
        self.fail("no [data-step-id] for %r" % step_id)

    def shows(self, page, text):
        """waits until the status bar holds `text` (VIEW's status bar: graph ID, version n, ...)"""
        try:
            page.wait_for_function("t => (document.querySelector('[data-area=status-bar]') || {innerText: ''}).innerText.includes(t)", arg=text, timeout=STEP)
        except _timeout:
            self.fail("the status bar does not show %r: %r" % (text, page.locator("[data-area=status-bar]").inner_text()))

    def show_version(self, page, n):
        """version `n` chosen in the history row, the history opened first where it is closed"""
        if not page.locator('[data-version="%d"]' % n).is_visible():
            page.click("#history-open")
        page.click('[data-version="%d"]' % n)

    def holds(self, page, selector, text):
        """waits until the first element of `selector` holds `text`; returns its text"""
        try:
            page.wait_for_function("([s, t]) => { const e = document.querySelector(s); return !!e && e.textContent.includes(t); }", arg=[selector, text], timeout=STEP)
        except _timeout:
            self.fail("%s does not hold %r" % (selector, text))
        return page.locator(selector).first.inner_text()

    # ---- the editor's hooks (page-interface-note.md section 3)

    def need(self, page, selector, state="attached"):
        """the first element of `selector`, waited for at most HOOK ms; a missing hook fails the check with its name"""
        try:
            page.wait_for_selector(selector, state=state, timeout=HOOK)
        except _timeout:
            self.fail("%s not found (%s within %d ms; page-interface-note.md section 3)" % (selector, state, HOOK))
        return page.locator(selector).first

    def gone(self, page, selector):
        """waits until no element of `selector` is visible"""
        try:
            page.wait_for_selector(selector, state="hidden", timeout=STEP)
        except _timeout:
            self.fail("%s is still shown" % selector)

    def panel(self, page, part=None):
        """the side panel, or one of its parts"""
        return self.need(page, "[data-area=side-panel]" + ("" if part is None else " [data-part=%s]" % part))

    def edit(self, page):
        """Edit chosen on the shown version: the side panel and the test hook are there"""
        self.need(page, "#edit-start", "visible").click()
        self.panel(page)
        try:
            page.wait_for_function("() => window.graphEditTest && window.graphEditTest.working() !== undefined", timeout=HOOK)
        except _timeout:
            self.fail("window.graphEditTest not found (page-interface-note.md section 3)")

    def working(self, page):
        return page.evaluate("() => window.graphEditTest.working()")

    def entries(self, page):
        return page.evaluate("() => window.graphEditTest.entries()")

    def count_entries(self, page, n):
        """waits until the session holds `n` entries (the page has applied the change and drawn it)"""
        try:
            page.wait_for_function("n => window.graphEditTest.entries().length === n", arg=n, timeout=STEP)
        except _timeout:
            self.fail("expected %d entries, the page has %d" % (n, len(self.entries(page))))

    def add_step(self, page, step_type):
        """a step of `step_type` added through the side panel; returns its new ID"""
        before = {n["id"] for n in self.working(page)["nodes"]}
        self.need(page, "select[data-add-type]").select_option(step_type)
        self.need(page, "#add-step").click()
        page.wait_for_function("n => window.graphEditTest.working().nodes.length === n", arg=len(before) + 1, timeout=STEP)
        new = [n["id"] for n in self.working(page)["nodes"] if n["id"] not in before]
        self.assertEqual(len(new), 1, new)
        return new[0]

    def fill(self, locator, value):
        """a value set as the owner sets it: chosen in a select, typed in an input or textarea, applied on its change event (section 3)"""
        if locator.evaluate("e => e.tagName") == "SELECT":
            locator.select_option(value)
        else:
            locator.fill(value)
            locator.dispatch_event("change")

    def connect_by_form(self, page, source, target, **fields):
        """a connection added through the connection form, with its fields"""
        n = len(self.working(page)["edges"])
        self.need(page, "select[data-connect=from]").select_option(source)
        self.need(page, "select[data-connect=to]").select_option(target)
        for name, value in fields.items():
            self.fill(self.need(page, '[data-connect-field="%s"]' % name), value)
        self.need(page, "#connect-add").click()
        page.wait_for_function("n => window.graphEditTest.working().edges.length === n", arg=n + 1, timeout=STEP)

    def set_field(self, page, step_id, name, value):
        """a field of a step changed through its form in the side panel; the step chosen in the step list first (REQ-GA-080)"""
        self.step_item(page, step_id).click()
        self.fill(self.need(page, '[data-area=side-panel] [data-form-field="%s"]' % name), value)

    def confirm(self, page, question, yes):
        """the in-page confirmation: its question read, then Yes or No chosen; returns the question's text"""
        dialog = self.need(page, "dialog[data-confirm]", "visible")
        text = dialog.inner_text()
        self.assertIn(question, text)
        dialog.locator("[data-confirm-yes]" if yes else "[data-confirm-no]").click()
        self.gone(page, "dialog[data-confirm]")
        return text

    def drag(self, page, start, end, shift=False):
        """a mouse drag from page point `start` to `end` in small steps, as VIEW's TC-GA-037 drags; `shift`: the Shift key held for the whole drag (REQ-GA-220)"""
        if shift:
            page.keyboard.down("Shift")
        page.mouse.move(start["x"], start["y"])
        page.mouse.down()
        page.mouse.move((start["x"] + end["x"]) / 2, (start["y"] + end["y"]) / 2, steps=5)
        page.mouse.move(end["x"], end["y"], steps=5)
        page.mouse.up()
        if shift:
            page.keyboard.up("Shift")

    def not_written(self, requests):
        """the requests of `requests` that are neither a GET nor a check (REQ-GA-043 changed)"""
        return [(m, u) for m, u in requests if m != "GET" and not (m == "POST" and u.split("?")[0].endswith("/check"))]

    # ---- the checks

    @mark.req("REQ-GA-220", "REQ-GA-060")
    def test_TC_GA_054_connect_by_dragging_and_by_the_form(self):
        """TC-GA-054 (changed by A-401): in edit mode a Shift-drag from var.in to var.out opens the connection form with both ends; confirm adds it, cancel adds nothing;
        outside edit mode the drag moves the step and opens no form; the form adds var.in -> var.out with role order and offers exactly the steps.
        Example: Shift-drag var.in onto var.out -> from = var.in, to = var.out; Add -> one more connection var.in -> var.out in the working copy."""
        # Given the owner, cp2.multi opened (version 4: var.in -> step.write -> var.out, e1, e2)
        page = self.page()
        self.open(page, "cp2.multi")
        self.edit(page)
        here, there = self.view(page, "domPosition('var.in')"), self.view(page, "domPosition('var.out')")
        # When in edit mode the owner drags from var.in to var.out with Shift held
        self.drag(page, here, there, shift=True)
        # Then the connection form has both ends filled
        self.assertEqual(self.need(page, "select[data-connect=from]", "visible").input_value(), "var.in")
        self.assertEqual(self.need(page, "select[data-connect=to]").input_value(), "var.out")
        # And confirming adds exactly one connection var.in -> var.out to the working copy
        self.need(page, "#connect-add").click()
        self.count_entries(page, 1)
        added = [(e["from"], e["to"]) for e in self.working(page)["edges"] if e["id"] not in ("e1", "e2")]
        self.assertEqual(added, [("var.in", "var.out")])
        # When the owner drags the same way again and cancels
        self.drag(page, here, there, shift=True)
        self.assertEqual(self.need(page, "select[data-connect=to]").input_value(), "var.out")
        self.need(page, "#connect-cancel").click()
        # Then nothing is added
        self.assertEqual(len(self.working(page)["edges"]), 3)
        self.assertEqual(len(self.entries(page)), 1)
        # And a drag from a step onto itself opens no form and adds nothing (edge input)
        self.drag(page, there, {"x": there["x"] + 3, "y": there["y"] + 3}, shift=True)
        ends = (page.locator("select[data-connect=from]").input_value(), page.locator("select[data-connect=to]").input_value())
        self.assertNotEqual(ends, ("var.out", "var.out"))
        self.assertEqual(len(self.working(page)["edges"]), 3)
        # When the owner leaves edit mode (Discard, one change: "Drop 1 change?" answered Yes) and drags var.in onto var.out's place
        self.need(page, "#edit-discard").click()
        self.confirm(page, "Drop 1 change?", yes=True)
        self.gone(page, "[data-area=side-panel]")
        self.settled(page)
        here, there = self.view(page, "domPosition('var.in')"), self.view(page, "domPosition('var.out')")
        self.drag(page, here, there)
        # Then the step moved there and no connection form is in the page
        self.assertNear(self.moved_to(page, "var.in", there), there, "var.in dragged outside edit mode")
        self.assertEqual(page.locator("[data-area=side-panel], select[data-connect]").count(), 0)
        # When in edit mode the owner uses the form: from var.in, to var.out, role order
        self.edit(page)
        offered = [sorted(page.locator("select[data-connect=%s] option" % end).evaluate_all("os => os.map(o => o.value)")) for end in ("from", "to")]
        self.connect_by_form(page, "var.in", "var.out", role="order")
        # Then one connection with those ends and data.role order is added
        added = [(e["from"], e["to"], e["data"].get("role")) for e in self.working(page)["edges"] if e["id"] not in ("e1", "e2")]
        self.assertEqual(added, [("var.in", "var.out", "order")])
        # And the from and to choices list exactly the working copy's step IDs
        steps = sorted(n["id"] for n in self.working(page)["nodes"])
        self.assertEqual(offered, [steps, steps])
        # And outside Keep nothing was written
        self.assertEqual(self.not_written(self.requests), [])

    def moved_to(self, page, step_id, target):
        """waits until `step_id` is within NEAR px of page point `target`, then returns where it is (the check asserts the place)"""
        try:
            page.wait_for_function("([id, x, y, d]) => { const p = window.graphViewTest.domPosition(id); return Math.abs(p.x - x) <= d && Math.abs(p.y - y) <= d; }",
                                   arg=[step_id, target["x"], target["y"], NEAR], timeout=HOOK)
        except _timeout:
            pass                               # the assertion below names the place the step has instead
        # page state, not a sleep: the step's place unchanged over 10 animation frames (a press right after a drop was read as a pan, tried once)
        page.evaluate("""id => new Promise(done => { let last = null, same = 0, n = 0; const tick = () => {
            const p = JSON.stringify(window.graphViewTest.domPosition(id)); same = p === last ? same + 1 : 0; last = p; n += 1;
            if (same >= 10 || n > 300) done(n); else requestAnimationFrame(tick); }; requestAnimationFrame(tick); })""", step_id)
        return self.view(page, "domPosition('%s')" % step_id)

    def assertNear(self, place, target, what):
        self.assertTrue(abs(place["x"] - target["x"]) <= NEAR and abs(place["y"] - target["y"]) <= NEAR,
                        "%s: at (%.1f, %.1f), expected (%.1f, %.1f) +-%d px" % (what, place["x"], place["y"], target["x"], target["y"], NEAR))

    @mark.req("REQ-GA-064")
    def test_TC_GA_058_a_placed_step_can_be_moved_again(self):
        """TC-GA-058: step.check dragged by 100 px twice ends 200 px from its first place and stays there 2 s; a step with a saved place dragged by
        100 px moves 100 px (+-2 px). The viewer only, no editing session.
        Example: domPosition('step.check') (x, y) -> after two drags (x + 200, y), still there 2 s later."""
        # Given sample.code opened and settled, no saved arrangement
        page = self.page()
        self.open(page, "sample.code")
        start = self.view(page, "domPosition('step.check')")
        reference = self.view(page, "domPosition('var.in')")
        places = self.view(page, "positions()")
        # When step.check is dragged by 100 px to the right
        self.drag(page, start, {"x": start["x"] + 100, "y": start["y"]})
        first = self.moved_to(page, "step.check", {"x": start["x"] + 100, "y": start["y"]})
        self.assertNear(first, {"x": start["x"] + 100, "y": start["y"]}, "after the first drag")
        # And dragged again by 100 px from where it was dropped
        self.drag(page, first, {"x": first["x"] + 100, "y": first["y"]})
        target = {"x": start["x"] + 200, "y": start["y"]}
        second = self.moved_to(page, "step.check", target)
        # Then it is 200 px right of its first place
        self.assertNear(second, target, "after the second drag (a dropped step must not stay fixed, REQ-GA-064)")
        # And it was moved, not the view: var.in kept its place (a pan would move every step by the same 100 px)
        self.assertNear(self.view(page, "domPosition('var.in')"), reference, "var.in")
        # And it is still there 2 s later (the one fixed wait of TR-EDIT-005: the hold the scenario names)
        page.wait_for_timeout(2000)
        self.assertNear(self.view(page, "domPosition('step.check')"), target, "2 s after the second drag")
        # Given the same graph with a saved arrangement: the places of the first opening, saved through route 11 as the owner
        status, answer = self.call(page, "PUT", "/api/v2/graphs/sample.code/arrangement", {"positions": places})
        self.assertEqual(status, 200, answer)
        page.reload()
        page.wait_for_selector("[data-area=graph-list]")
        self.open(page, "sample.code")
        saved = self.view(page, "domPosition('step.check')")
        # When the saved step is dragged by 100 px
        self.drag(page, saved, {"x": saved["x"] + 100, "y": saved["y"]})
        # Then it moves by 100 px
        moved = self.moved_to(page, "step.check", {"x": saved["x"] + 100, "y": saved["y"]})
        self.assertNear(moved, {"x": saved["x"] + 100, "y": saved["y"]}, "a step with a saved place (fixed: true until settled)")

    @mark.req("REQ-GA-068", "REQ-GA-069")
    def test_TC_GA_060_discard_and_leaving_ask_first(self):
        """TC-GA-060: with two changes Discard asks "Drop 2 changes?"; No keeps the session, Yes shows version 4 outside edit mode; with none it leaves
        without asking; with one change choosing sample.code or version 2 asks "Drop 1 change?", a reload raises beforeunload; with no change nothing asks.
        Example: two data steps added, Discard -> dialog[data-confirm] reads "Drop 2 changes?"; No -> working copy and entries unchanged."""
        # Given cp2.multi in edit mode with two changes
        page = self.page()
        self.open(page, "cp2.multi")
        self.edit(page)
        self.add_step(page, "data")
        self.add_step(page, "data")
        self.count_entries(page, 2)
        before = (self.working(page), self.entries(page))
        # When the owner chooses Discard and answers No
        self.need(page, "#edit-discard").click()
        self.confirm(page, "Drop 2 changes?", yes=False)
        # Then the session is as it was
        self.assertTrue(page.locator("[data-area=side-panel]").is_visible())
        self.assertEqual((self.working(page), self.entries(page)), before)
        # When Discard again, answered Yes
        self.need(page, "#edit-discard").click()
        self.confirm(page, "Drop 2 changes?", yes=True)
        # Then version 4 is shown outside edit mode
        self.gone(page, "[data-area=side-panel]")
        self.shows(page, "version 4")
        self.assertEqual(sorted(self.view(page, "labels()")), ["step.write", "var.in", "var.out"])
        # When with no change the owner chooses Edit and Discard
        self.edit(page)
        self.need(page, "#edit-discard").click()
        # Then the session ends without a question
        self.gone(page, "[data-area=side-panel]")
        self.assertEqual(page.locator("dialog[data-confirm]:visible").count(), 0)
        # Given one change
        self.edit(page)
        self.add_step(page, "data")
        self.count_entries(page, 1)
        # When the owner picks sample.code in the list and answers No
        page.click('[data-graph-id="sample.code"]')
        self.confirm(page, "Drop 1 change?", yes=False)
        # Then cp2.multi stays in edit mode with its change
        self.shows(page, "cp2.multi")
        self.assertTrue(page.locator("[data-area=side-panel]").is_visible())
        self.assertEqual(len(self.entries(page)), 1)
        # When the owner picks version 2 in the history and answers No
        self.show_version(page, 2)
        self.confirm(page, "Drop 1 change?", yes=False)
        self.assertEqual(len(self.entries(page)), 1)
        # When the page is reloaded: the browser's leave warning (beforeunload), dismissed so the page stays
        with page.expect_event("dialog", timeout=HOOK) as warned:
            page.evaluate("() => setTimeout(() => location.reload(), 0)")
        self.assertEqual(warned.value.type, "beforeunload")
        self.assertEqual(len(self.entries(page)), 1)
        # When the owner picks sample.code and answers Yes
        page.click('[data-graph-id="sample.code"]')
        self.confirm(page, "Drop 1 change?", yes=True)
        # Then sample.code is open, outside edit mode
        self.settled(page)
        self.shows(page, "sample.code")
        self.assertEqual(page.locator("[data-area=side-panel]").count(), 0)
        # And with no change nothing asks: another graph, another version, a reload
        asked = len(self.dialogs)
        self.edit(page)
        self.open(page, "cp2.multi")
        self.shows(page, "cp2.multi")
        self.edit(page)
        self.show_version(page, 2)
        self.settled(page)
        self.shows(page, "version 2")
        page.reload()
        page.wait_for_selector("[data-area=graph-list]")
        self.assertEqual(page.locator("dialog[data-confirm]:visible").count(), 0)
        self.assertEqual(self.dialogs[asked:], [])

    @mark.req("REQ-GA-079", "REQ-GA-080")
    def test_TC_GA_066_layout_b(self):
        """TC-GA-066: at 1500 x 900 in edit mode the side panel is right of the picture with its seven parts in REQ-GA-079's order; the left column
        has the step list, the hint and no input; a step chosen there shows its form in the side panel; outside edit mode no side panel, picture as wide as before.
        Example: side panel x >= picture x + width; [data-part] order rules, add-step, connect, form, changes, keep, discard."""
        # Given cp2.multi at 1500 x 900, outside edit mode: no side panel, the picture's width as VIEW draws it
        page = self.page()
        self.open(page, "cp2.multi")
        self.assertEqual(page.locator("[data-area=side-panel]").count(), 0)
        wide = round(page.locator("[data-area=picture]").bounding_box()["width"])
        # When the owner chooses Edit
        self.edit(page)
        panel = self.panel(page)
        # Then the side panel, labelled "Editing", is right of the picture
        self.assertIn("Editing", (panel.get_attribute("aria-label") or "") + panel.inner_text())
        picture, box = page.locator("[data-area=picture]").bounding_box(), panel.bounding_box()
        self.assertGreaterEqual(round(box["x"]), round(picture["x"] + picture["width"]))
        # And it holds the seven parts in this order, top to bottom
        parts = panel.locator("[data-part]")
        self.assertEqual(parts.evaluate_all("ps => ps.map(p => p.dataset.part)"), PARTS)
        tops = [parts.nth(i).bounding_box()["y"] for i in range(len(PARTS))]
        self.assertEqual(tops, sorted(tops))
        # And the left column holds the step list and the hint, and no input
        column = page.locator("[data-area=left-column]")
        self.assertEqual(sorted(column.locator("[data-step-id]").evaluate_all("s => s.map(e => e.dataset.stepId)")), ["step.write", "var.in", "var.out"])
        self.assertEqual(column.locator("[data-edit-hint]").inner_text().strip(), "The form is in the side panel on the right.")
        self.assertEqual(column.locator("input, select, textarea").count(), 0)
        # When the owner picks var.in in the step list
        self.step_item(page, "var.in").click()
        # Then its form is in the side panel, its heading naming the step
        form = self.panel(page, "form")
        self.holds(page, "[data-area=side-panel] [data-part=form]", "var.in")
        self.assertEqual(form.locator('[data-form-field="value"]').count(), 1)
        # When the owner leaves edit mode (no change, so Discard does not ask)
        self.need(page, "#edit-discard").click()
        # Then the side panel is gone and the picture is as wide as before
        self.gone(page, "[data-area=side-panel]")
        self.assertEqual(page.locator("[data-area=side-panel]").count(), 0)
        self.assertEqual(round(page.locator("[data-area=picture]").bounding_box()["width"]), wide)

    def tab(self, page):
        """one Tab, with the page's end as headed Firefox has it (D-679, A-212): a Tab that leaves the focus on the same element (not the body), and that
        the page did not cancel, reached the address bar; the focus then goes to the body, so the next Tab starts at the top of the page. A page that
        moves the focus itself (a trap that sends it back to the top) or cancels the Tab never gets the body, so the pass from body to body never closes"""
        page.evaluate("() => { window.__tabEvent = null; addEventListener('keydown', e => { window.__tabEvent = e; }, {capture: true, once: true}); }")
        before = page.evaluate_handle("() => document.activeElement")
        page.keyboard.press("Tab")
        if page.evaluate("""h => { const a = document.activeElement, e = window.__tabEvent;
                return a === h && a !== document.body && a !== document.documentElement && !!e && !e.defaultPrevented; }""", before):
            page.evaluate("() => { const b = document.body; b.tabIndex = -1; b.focus(); b.removeAttribute('tabindex'); }")

    def focus_trail(self, page, limit=200):
        """Tab only (`tab`): the group of the focused element after each press, for one full pass from the address bar (body) back to it"""
        describe = """() => { const a = document.activeElement;
            if (!a || a === document.body || a === document.documentElement) return 'body';
            if (a.id === 'edit-start') return 'edit'; if (a.id === 'edit-undo') return 'undo'; if (a.id === 'edit-redo') return 'redo';
            const panel = document.querySelector('[data-area=side-panel]');
            if (panel && panel.contains(a)) {
                const first = [...panel.querySelectorAll('button, input, select, textarea, a[href], [tabindex]')]
                    .find(e => !e.disabled && e.tabIndex >= 0 && e.getClientRects().length > 0);
                return a === first ? 'panel-first' : 'panel'; }
            for (const [area, name] of [['left-column', 'steps'], ['picture', 'picture'], ['history-row', 'history'], ['status-bar', 'status'],
                                        ['actions-row', 'actions'], ['graph-list', 'graphs']]) {
                const el = document.querySelector('[data-area=' + area + ']');
                if (el && el.contains(a)) return name === 'steps' && !a.dataset.stepId ? 'left-column' : name; }
            return a.tagName.toLowerCase(); }"""
        trail = []
        for _ in range(limit):
            self.tab(page)
            trail.append(page.evaluate(describe))
            if trail.count("body") == 2:
                break
        marks = [i for i, t in enumerate(trail) if t == "body"]
        if len(marks) >= 2:
            return trail[marks[0] + 1:marks[1]]           # one pass from the start of the page to its end
        return trail[marks[0] + 1:] if marks else trail

    @mark.req("REQ-GA-082", "REQ-GA-083")
    def test_TC_GA_067_rule_report_and_keep_in_view_tab_order(self):
        """TC-GA-067: with a transform form open and the side panel scrolled to its end, the rule report and Keep are inside its visible box; Tab from
        the address bar reaches Edit, Undo, Redo, the step list, the picture, the side panel's first control, and only then history and status bar.
        Example: rules and keep boxes within the panel's box after scrollTop = scrollHeight; trail edit < undo < redo < steps < picture < panel-first < history."""
        # Given layout B in edit mode, two changes and one undone (so Undo and Redo are both enabled and take the focus), step.write's form open
        page = self.page()
        self.open(page, "cp2.multi")
        self.edit(page)
        self.add_step(page, "data")
        self.add_step(page, "data")
        self.count_entries(page, 2)
        self.need(page, "#edit-undo").click()
        self.count_entries(page, 1)
        self.step_item(page, "step.write").click()
        self.need(page, '[data-area=side-panel] [data-form-field="toolbox_id"]')
        # When the side panel (and whatever scrolls inside it) is scrolled to its end
        panel = self.panel(page)
        panel.evaluate("p => [p, ...p.querySelectorAll('*')].forEach(e => { if (e.scrollHeight > e.clientHeight) e.scrollTop = e.scrollHeight; })")
        # Then the rule report and Keep are inside the panel's visible box and inside the window
        box = panel.bounding_box()
        top, bottom = max(box["y"], 0), min(box["y"] + box["height"], VIEWPORT["height"])
        for part in ("rules", "keep"):
            seen = self.panel(page, part).bounding_box()
            self.assertTrue(seen and seen["y"] >= top - 1 and seen["y"] + seen["height"] <= bottom + 1,
                            "%s at %s, the panel shows y %.0f to %.0f" % (part, seen, top, bottom))
        # When the owner presses Tab from the address bar through the page
        trail = self.focus_trail(page)
        # Then the focus reaches Edit, Undo, Redo, the step list, the picture, the side panel's first control in this order
        order = ["edit", "undo", "redo", "steps", "picture"]
        for name in order + ["history"]:
            self.assertIn(name, trail, "Tab never reached %s; trail %s" % (name, trail))
        first_panel = next((i for i, t in enumerate(trail) if t.startswith("panel")), None)
        self.assertIsNotNone(first_panel, "Tab never reached the side panel; trail %s" % trail)
        self.assertEqual(trail[first_panel], "panel-first", trail)
        firsts = [trail.index(name) for name in order] + [first_panel]
        self.assertEqual(firsts, sorted(firsts), "trail %s" % trail)
        # And the history and the status bar come only after the side panel
        later = [i for i, t in enumerate(trail) if t in ("history", "status")]
        self.assertTrue(all(i > first_panel for i in later), "trail %s" % trail)

    def token_colours(self, page):
        """the colours of every colour token of graph_app/tokens.css as the browser resolves them in the shown theme (TR-VIEW-013)"""
        with open(os.path.join(REPO, "graph_app", "tokens.css"), encoding="utf-8") as f:
            names = sorted(set(re.findall(r"(--[\w-]+)\s*:\s*(?:#|rgb|hsl|var\(--)", f.read())))
        return set(page.evaluate("""names => names.flatMap(n => ['background-color', 'color'].map(prop => {
            const p = document.createElement('div'); p.style.setProperty(prop, 'var(' + n + ')'); document.body.append(p);
            const c = getComputedStyle(p).getPropertyValue(prop); p.remove(); return c; }))""", names)) - {"rgba(0, 0, 0, 0)"}

    def colours_of(self, locator):
        """(background, text colour) of an element as shown: the background of the nearest element that has one"""
        return tuple(locator.evaluate("""e => { let b = e; while (b && /rgba\\(.*, 0\\)$|transparent/.test(getComputedStyle(b).backgroundColor)) b = b.parentElement;
            return [b ? getComputedStyle(b).backgroundColor : 'none', getComputedStyle(e).color]; }"""))

    @mark.req("REQ-GA-084")
    def test_TC_GA_068_the_editor_in_light_and_dark(self):
        """TC-GA-068: with mia.theme dark and light and a confirmation open, background and text colour of the side panel, a form field, the rule report
        and the confirmation equal token values of that theme; the editor's style sheets hold no colour literal.
        Example: mia.theme = dark -> the side panel's background is one of the dark tokens' colours, as the browser resolves var(--...)."""
        seen = {}
        for choice, system in (("dark", "light"), ("light", "dark")):        # the saved choice wins over the system's scheme (TC-GA-040)
            # Given layout B in edit mode in the chosen theme, var.in's form open, one change, the Discard confirmation open
            page = self.page(color_scheme=system)
            page.evaluate("(c) => localStorage.setItem('mia.theme', c)", choice)
            page.reload()
            page.wait_for_selector("[data-area=graph-list]")
            self.open(page, "cp2.multi")
            self.edit(page)
            self.add_step(page, "data")
            self.step_item(page, "var.in").click()
            field = self.need(page, '[data-area=side-panel] [data-form-field="value"]')
            self.need(page, "#edit-discard").click()
            dialog = self.need(page, "dialog[data-confirm]", "visible")
            # When the colours of the four parts are read
            tokens = self.token_colours(page)
            shown = {name: self.colours_of(locator) for name, locator in
                     (("side panel", self.panel(page)), ("form field", field), ("rule report", self.panel(page, "rules")), ("confirmation", dialog))}
            # Then each background and text colour is a token colour of that theme
            for name, (background, text) in shown.items():
                self.assertIn(background, tokens, "%s background in %s" % (name, choice))
                self.assertIn(text, tokens, "%s text in %s" % (name, choice))
            seen[choice] = shown["side panel"]
        # And the two themes give different side panels (the check can fail)
        self.assertNotEqual(seen["dark"], seen["light"])
        # And no style sheet of the page except tokens.css names a colour of its own
        for path in sorted(glob.glob(os.path.join(REPO, "graph_app", "**", "*.css"), recursive=True)):
            if os.path.basename(path) == "tokens.css" or os.sep + "vendor" + os.sep in path:
                continue
            with open(path, encoding="utf-8") as f:
                text = re.sub(r"/\*.*?\*/", "", f.read(), flags=re.S)
            self.assertEqual(COLOUR_LITERAL.findall(text), [], os.path.relpath(path, REPO))

    def reach(self, page, selector, list_item=None, limit=120):
        """Tab (`tab`; ArrowDown inside the list `list_item`) until the focused element matches `selector`; the focus is read after every key (TR-VIEW-012)"""
        focused = lambda: page.evaluate("""() => { const a = document.activeElement; if (!a || a === document.body) return 'body';
            return a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') + [...a.attributes].filter(x => x.name.startsWith('data-')).map(x => '[' + x.name + '=' + x.value + ']').join(''); }""")
        matches = lambda: page.evaluate("s => !!document.activeElement && document.activeElement.matches(s)", selector)
        trail = [focused()]
        for _ in range(limit):
            if matches():
                return
            in_list = list_item and page.evaluate("s => !!document.activeElement && document.activeElement.matches(s)", list_item)
            if in_list:
                page.keyboard.press("ArrowDown")
            else:
                self.tab(page)
            if in_list and focused() == trail[-1]:
                self.tab(page)                                             # the list's end
            trail.append(focused())
        self.fail("%s not reached by keyboard; focus went %s" % (selector, trail[-12:]))

    def choose_by_keys(self, page, value, limit=40):
        """the focused select set to `value` with Home and ArrowDown only"""
        page.keyboard.press("Home")
        for _ in range(limit):
            if page.evaluate("() => document.activeElement.value") == value:
                return
            page.keyboard.press("ArrowDown")
        self.fail("option %r not reached in %s" % (value, page.evaluate("() => [...document.activeElement.options].map(o => o.value)")))

    @mark.req("REQ-GA-085")
    def test_TC_GA_069_editing_by_keyboard(self):
        """TC-GA-069: with key presses only the owner opens cp2.multi, chooses Edit, adds a data step, sets its value, connects it to step.write through
        the form, undoes and redoes the connection, keeps: version 5 holds the step and the connection.
        Example: new step d with value "hello" and connection d -> step.write -> GET cp2.multi gives version 5 with both."""
        # Given the page, no mouse event sent from here on
        page = self.page()
        # When the owner reaches cp2.multi in the graph list and presses Enter
        self.reach(page, '[data-graph-id="cp2.multi"]', list_item="[data-graph-id]")
        page.keyboard.press("Enter")
        self.settled(page)
        self.shows(page, "cp2.multi")
        # And reaches Edit and presses Enter
        self.need(page, "#edit-start")
        self.reach(page, "#edit-start")
        page.keyboard.press("Enter")
        self.panel(page)
        # And chooses the type data and adds the step
        self.reach(page, "select[data-add-type]")
        self.choose_by_keys(page, "data")
        self.reach(page, "#add-step")
        page.keyboard.press("Enter")
        self.count_entries(page, 1)
        new = [n["id"] for n in self.working(page)["nodes"] if n["id"] not in ("var.in", "step.write", "var.out")]
        self.assertEqual(len(new), 1, new)
        # And picks the new step in the step list and types its value (JSON text "hello"), applied when the focus leaves the field
        self.reach(page, '[data-step-id="%s"]' % new[0], list_item="[data-step-id]")
        page.keyboard.press("Enter")
        self.reach(page, '[data-area=side-panel] [data-form-field="value"]')
        page.keyboard.press("Control+a")
        page.keyboard.type('"hello"')
        page.keyboard.press("Tab")
        self.count_entries(page, 2)
        # And connects it to step.write through the connection form
        self.reach(page, "select[data-connect=from]")
        self.choose_by_keys(page, new[0])
        self.reach(page, "select[data-connect=to]")
        self.choose_by_keys(page, "step.write")
        self.reach(page, "#connect-add")
        page.keyboard.press("Enter")
        self.count_entries(page, 3)
        # And undoes and redoes the connection
        self.reach(page, "#edit-undo")
        page.keyboard.press("Enter")
        self.count_entries(page, 2)
        self.reach(page, "#edit-redo")
        page.keyboard.press("Enter")
        self.count_entries(page, 3)
        # And keeps
        self.reach(page, "#edit-keep")
        page.keyboard.press("Enter")
        self.shows(page, "version 5")
        # Then version 5 holds the new step with its value and the connection to step.write
        answer = self.stored(page, "cp2.multi")
        self.assertEqual(answer["version"], 5)
        self.assertEqual([n["data"].get("value") for n in answer["graph"]["nodes"] if n["id"] == new[0]], ["hello"])
        self.assertEqual([(e["from"], e["to"]) for e in answer["graph"]["edges"] if e["id"] not in ("e1", "e2")], [(new[0], "step.write")])

    @mark.req("REQ-GA-086")
    def test_TC_GA_070_another_account_sees_no_editing_control(self):
        """TC-GA-070 (HR-009): as the second account, cp2.multi current and version 2 show none of Edit, Undo, Redo, Restore, "Restore this version"
        or the side panel.
        Example: ben on cp2.multi version 2 -> #edit-start, [data-restore], #restore-shown, [data-area=side-panel] count 0."""
        # Given (so that the check can fail, TR-EDIT-006): on the same server the owner sees Edit on cp2.multi
        owner = self.page("anna")
        self.open(owner, "cp2.multi")
        self.need(owner, "#edit-start", "visible")
        # Given the second account, cp2.multi opened at its current version
        page = self.page("ben")
        self.open(page, "cp2.multi")
        for shown in ("current", "version 2"):
            if shown == "version 2":
                # When it opens the history and shows version 2
                self.show_version(page, 2)
                self.settled(page)
                self.shows(page, "version 2")
            # Then no editing control and no side panel is in the page
            found = {selector: page.locator(selector).count() for selector in EDITOR_CONTROLS}
            self.assertEqual({s: n for s, n in found.items() if n}, {}, shown)
            self.assertEqual(page.get_by_role("button", name=re.compile(r"^(Edit|Undo|Redo|Restore|Keep|Discard)\b")).count(), 0, shown)
            self.assertNotIn("Restore this version", page.locator("body").inner_text(), shown)

    def elements(self, page):
        """how many img, script and b elements the page holds (TR-EDIT-008: a payload that became markup adds one)"""
        return page.evaluate("() => ['img', 'script', 'b'].map(t => document.getElementsByTagName(t).length)")

    @mark.req("REQ-GA-087")
    def test_TC_GA_071_content_in_the_editor_is_text(self):
        """TC-GA-071: the payloads of TR-EDIT-008 as step IDs, field values, a tool and connection names are shown exactly as stored in the step choices,
        the form, the other-fields text and the changes; no element of a payload is created; no dialog opens.
        Example: step <script>alert(1)</script> -> option text '<script>alert(1)</script>'; script elements counted before and after are equal."""
        # Given sample.code (VIEW's hostile step) in edit mode, the page's elements counted
        page = self.page()
        self.open(page, "sample.code")
        self.edit(page)
        counted = self.elements(page)
        # When the owner opens the step choices, the hostile step's form and adds a connection from it
        offered = page.locator("select[data-connect=from] option").evaluate_all("os => os.map(o => o.textContent)")
        self.step_item(page, HOSTILE).click()
        heading = self.holds(page, "[data-area=side-panel] [data-part=form]", HOSTILE)
        self.connect_by_form(page, HOSTILE, "var.out")
        # Then the name is literal in the choices, the form and the changes
        self.assertIn(HOSTILE, offered)
        self.assertIn(HOSTILE, heading)
        self.assertIn(HOSTILE, self.panel(page, "changes").inner_text())
        # And no element was created and no dialog opened
        self.assertEqual(self.elements(page), counted)
        self.assertEqual(page.locator("img[src=x]").count(), 0)
        self.assertEqual(self.dialogs, [])
        # Given a graph holding the payloads: a new version of chat saved through route 9 as the owner (the server helper seeds only the fixtures)
        nodes = [{"id": p, "data": {"type": "data", "value": p}} for p in PAYLOADS[:4]] + [{"id": "long.text", "data": {"type": "data", "value": LONG}},
                                                                                          {"id": "step.tool", "data": {"type": "transform", "toolbox_id": PAYLOADS[1]}}]
        edges = [{"id": "e1", "from": PAYLOADS[0], "to": "step.tool", "data": {"as": PAYLOADS[2]}},
                 {"id": "e2", "from": "step.tool", "to": "long.text", "data": {"as": PAYLOADS[3]}}]
        status, answer = self.call(page, "PUT", "/api/v2/graphs/chat", {"graph": {"description": "payloads of TR-EDIT-008", "nodes": nodes, "edges": edges}})
        self.assertEqual(status, 200, answer)
        self.need(page, "#edit-discard").click()
        self.confirm(page, "Drop 1 change?", yes=True)
        self.open(page, "chat")
        self.edit(page)
        counted = self.elements(page)
        # When the owner opens the step choices
        offered = page.locator("select[data-connect=from] option").evaluate_all("os => os.map(o => o.textContent)")
        # Then every payload step ID is offered literally
        for p in PAYLOADS[:4]:
            self.assertIn(p, offered)
        for n, p in enumerate(PAYLOADS[:4] + ("long.text",)):
            # When the owner picks the step and opens its form
            self.step_item(page, p).click()
            value = self.need(page, '[data-area=side-panel] [data-form-field="value"]')
            # Then the value field holds the payload as stored (the JSON text of the stored string)
            self.assertEqual(json.loads(value.input_value()), PAYLOADS[n])
            # When the owner types the payload into the other-fields text (a stored graph cannot hold it there: closed types refuse unknown keys)
            other = self.need(page, "[data-area=side-panel] textarea[data-other-fields]")
            typed = json.dumps({"type": "data", "note": PAYLOADS[n]})
            self.fill(other, typed)
            # Then the other-fields text shows it literally, whether the page takes it or names it refused
            self.assertIn(json.dumps(PAYLOADS[n])[1:-1], other.input_value())
            # When the owner changes its value through the form
            self.fill(value, json.dumps("changed %d" % n))
            # Then the change names the step literally
            self.holds(page, "[data-area=side-panel] [data-part=changes]", p)
            # And no element of a payload was created and no dialog opened
            self.assertEqual(self.elements(page), counted, p)
            self.assertEqual(self.dialogs, [], p)
        # When the owner opens the processing step's form and the connections' names
        self.step_item(page, "step.tool").click()
        # Then the tool is shown as stored
        self.assertEqual(self.need(page, '[data-area=side-panel] [data-form-field="toolbox_id"]').input_value(), PAYLOADS[1])
        # And no element was created and no dialog opened, also not on any page of the walk
        self.assertEqual(self.elements(page), counted)
        self.assertEqual(page.locator("img[src=x]").count(), 0)
        self.assertEqual(self.dialogs, [])

    @mark.req("REQ-GA-088")
    def test_TC_GA_072_ac_1_in_the_browser(self):
        """TC-GA-072 (HR-008): the walk of AC-1 on cp2.multi ends with version 5 holding exactly the kept changes and version 6 equal in content to
        version 2; no write request before Keep; each rule-breaking working copy gets the same rules from check and from keep.
        Example: add step A, A's other fields {"type": "transform", "toolbox_id": "t1"}, var.in -> A, var.in value, undo 2, redo 1, cycle, undo, Keep
        -> version 5 = version 4 + A + var.in -> A with entries add_step, change_step, add_connection; Restore 2 -> version 6 = version 2."""
        # Given a fresh store with cp2.multi at version 4, the owner, every request recorded
        page = self.page()
        self.open(page, "cp2.multi")
        self.edit(page)
        # When the owner adds a step and a connection, changes a field through the other-fields text and one through its form
        a = self.add_step(page, "data")
        self.step_item(page, a).click()
        self.fill(self.need(page, "[data-area=side-panel] textarea[data-other-fields]"), json.dumps({"type": "transform", "toolbox_id": "t1"}))
        self.count_entries(page, 2)
        self.connect_by_form(page, "var.in", a)
        self.count_entries(page, 3)
        self.set_field(page, "var.in", "value", '"y"')
        self.count_entries(page, 4)
        # And tries a value the form refuses (not JSON)
        kept = self.working(page)
        self.set_field(page, "var.in", "value", "{broken")
        self.need(page, '[data-area=side-panel] [data-form-error="value"]', "visible")
        self.assertEqual(self.working(page), kept)
        # And undoes two changes and redoes one
        for button, n in (("#edit-undo", 3), ("#edit-undo", 2), ("#edit-redo", 3)):
            self.need(page, button).click()
            self.count_entries(page, n)
        # And tries a connection that makes a cycle (var.out -> step.write) and sees the rule
        self.connect_by_form(page, "var.out", "step.write")
        self.count_entries(page, 4)
        self.need(page, '[data-area=side-panel] [data-rule="cycle"]', "visible")
        self.assertTrue(self.need(page, "#edit-keep").is_disabled())
        self.assertEqual(self.need(page, "[data-keep-note]", "visible").inner_text().strip(), "Fix the rules above to keep")
        # And undoes it and keeps
        self.need(page, "#edit-undo").click()
        self.count_entries(page, 3)
        self.need(page, "[data-rules-ok]")
        at_keep = self.working(page)
        before_keep = len(self.requests)
        self.need(page, "#edit-keep").click()
        self.gone(page, "[data-area=side-panel]")
        self.shows(page, "version 5")
        # Then version 5 is exactly version 4 with A and var.in -> A, the working copy as kept, and its record lists the three entries
        version4, version5 = self.stored(page, "cp2.multi", 4)["graph"], self.stored(page, "cp2.multi", 5)
        self.assertEqual(version5["version"], 5)
        self.assertEqual(content(version5["graph"]), content(at_keep))
        self.assertEqual(content(at_keep)["nodes"], content({"nodes": version4["nodes"] + [{"id": a, "data": {"type": "transform", "toolbox_id": "t1"}}], "edges": []})["nodes"])
        self.assertEqual([(e["from"], e["to"]) for e in at_keep["edges"] if e["id"] not in ("e1", "e2")], [("var.in", a)])
        status, changes = self.call(page, "GET", "/api/v2/graphs/cp2.multi/changes")
        self.assertEqual([e["op"] for e in changes[-1]["entries"]], ["add_step", "change_step", "add_connection"])
        # And before Keep the page sent only reads and checks; Keep sent one save and then one arrangement save (A-270, REQ-GA-043 changed)
        self.assertEqual(self.not_written(self.requests[:before_keep]), [])
        for _ in range(STEP // 50):          # the arrangement save follows the save's answer: wait on the request record, at most STEP ms
            if len(self.not_written(self.requests[before_keep:])) >= 2:
                break
            page.wait_for_timeout(50)
        kept = self.not_written(self.requests[before_keep:])
        self.assertEqual([m for m, u in kept], ["PUT", "PUT"])
        self.assertEqual(kept[1][1].split("?")[0], self.server.url + "/api/v2/graphs/cp2.multi/arrangement")
        # When the owner restores version 2 from the history
        if not page.locator('[data-version="2"]').is_visible():
            page.click("#history-open")
        self.need(page, '[data-restore="2"]', "visible").click()
        self.shows(page, "version 6")
        # Then version 6 has the content of version 2
        self.assertEqual(content(self.stored(page, "cp2.multi", 6)["graph"]), content(self.stored(page, "cp2.multi", 2)["graph"]))
        # And every rule-breaking working copy the page checked gets the same rules when sent as a keep (refused, nothing stored)
        broken = [(r.request.post_data_json, r.json()["rules"]) for r in self.checks if r.ok and r.json()["rules"]]
        self.assertTrue(broken, "the cycle was never checked")
        for sent, rules in broken:
            status, answer = self.call(page, "PUT", "/api/v2/graphs/cp2.multi", {"graph": sent["graph"]})
            self.assertEqual((status, answer.get("error")), (422, "rules_broken"), answer)
            self.assertEqual(answer["rules"], rules)
        self.assertEqual(self.stored(page, "cp2.multi")["version"], 6)

    @mark.req("REQ-GA-089")
    def test_TC_GA_073_ac_2_in_the_browser(self):
        """TC-GA-073: two pages as the owner edit cp2.multi version 4; the first keeps (version 5); the second's Keep says the graph changed to
        version 5, its working copy deep-equals the one before, no version 6 exists.
        Example: second Keep -> [data-edit-message] names version 5; graphEditTest.working() unchanged; versions list ends at 5."""
        # Given two pages as the owner, both editing cp2.multi at version 4, each with one change
        first, second = self.page(), self.page()
        for page in (first, second):
            self.open(page, "cp2.multi")
            self.shows(page, "version 4")
            self.edit(page)
            self.add_step(page, "data")
            self.count_entries(page, 1)
        # When the first keeps
        self.need(first, "#edit-keep").click()
        # Then it makes version 5
        self.shows(first, "version 5")
        # When the second keeps
        before = (self.working(second), self.entries(second))
        self.need(second, "#edit-keep").click()
        # Then it is told the graph changed to version 5
        message = self.need(second, "[data-area=side-panel] [data-edit-message]", "visible")
        second.wait_for_function("() => /\\b5\\b/.test(document.querySelector('[data-edit-message]').textContent)", timeout=STEP)
        self.assertRegex(message.inner_text(), r"\b5\b")
        # And its working copy and entries are exactly as before, still in edit mode
        self.assertEqual((self.working(second), self.entries(second)), before)
        self.assertTrue(second.locator("[data-area=side-panel]").is_visible())
        # And there is no version 6
        status, versions = self.call(second, "GET", "/api/v2/graphs/cp2.multi/versions")
        self.assertEqual([v["version"] for v in versions], [1, 2, 3, 4, 5])


if __name__ == "__main__":
    unittest.main()
