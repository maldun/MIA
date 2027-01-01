"""
Browser checks of G-V4.CTXQUALITY slice S1b (level browser, stage 2): TC-GA-215, TC-GA-216 and the browser part of TC-GA-213 (A-412, A-413) of specs/mia/goals/G-V4.CTXQUALITY/test-spec.md, under
TR-CTQ-019 (pixel moves within 2 px), TR-CTQ-020 (the real backend on a throw-away store), TR-CTQ-022 (Firefox of Playwright 1.64.1, headless, scale 1, en-US;
TC-GA-215 at 1500 x 900 as EDIT's TC-GA-054, TC-GA-216 at 1280 x 800 as VIEW's TC-GA-033; every wait is on page state, no fixed sleep) and TR-CTQ-025.
Written in the red-test step as amendment A-406. The page and the server are VIEW's helper unchanged (tests/helpers/graph_view_server.py: real provider and
graph_app/ on one origin, a seeded throw-away store, anna the owner, ben the second account); `ctx.names` is saved into the store's folder through the
core after the server has started. The checks read VIEW's and EDIT's hooks (window.graphViewTest.domPosition, the side panel, #edit-start) and the hint hook
named in HINT below.
What these checks do not repeat (A-401 and A-402 already ask it): the Shift-drag that opens the form, confirms and cancels it, and the drag from a step onto
itself (TC-GA-054 as changed by A-401); the areas present by label, the later lines RUN and SEARCH with one line and no control, and no `[data-later=EDIT]` or
`[data-later=REPLAY]` in the page (TC-GA-033 and TC-GA-097 as changed by A-402). TC-GA-215 adds what moves, the Shift-drag that moves nothing, the Shift-drag
outside edit mode and the hint; TC-GA-216 adds the controls that stay and the words that must be gone from the two areas.
Skipped with the reason where Playwright or its Firefox is missing, never passed.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_ctxquality_browser.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path[:0] = [REPO, os.path.join(TESTS, "helpers")]

from markers import mark          # noqa: E402
import graph_view_server          # noqa: E402

STEP = 10000                      # ms, VIEW's step timeout (TR-VIEW-008)
HOOK = 5000                       # ms, the wait for a hook the page may not have yet: short, so a check fails fast and names it
NEAR = 2                          # px (TR-CTQ-019)
VIEWPORT_EDIT = {"width": 1500, "height": 900}       # TR-CTQ-022, as TC-GA-054
VIEWPORT_FRAME = {"width": 1280, "height": 800}      # TR-CTQ-022, as TC-GA-033
HINT = "[data-hint=connect]"                         # the hint line of REQ-GA-221, in the side panel (assumed hook, the Implement phase builds it)
PASSWORDS = graph_view_server.PASSWORDS
STEPS = ["n1", "n2", "n3", "n4", "n5", "n6", "n7"]

_playwright = _browser = _timeout = None


def setUpModule():
    global _playwright, _browser, _timeout
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise unittest.SkipTest("Playwright for Python is not installed (pip install -r requirements-browser.txt, TR-CTQ-022)")
    _timeout = PlaywrightTimeout
    _playwright = sync_playwright().start()
    try:
        _browser = _playwright.firefox.launch(headless=True)
    except Exception as err:
        _playwright.stop()
        raise unittest.SkipTest("Playwright's Firefox cannot start (python -m playwright install firefox): %s" % err)
    print("browser: firefox %s" % _browser.version, file=sys.stderr)


def tearDownModule():
    if _browser:
        _browser.close()
    if _playwright:
        _playwright.stop()


def ctx_names():
    """the S1b fixture `ctx.names` as the real store can keep it: seven items of category Item, c1 and c2. The third connection of the fixture (c3, no
    relation) cannot be stored: the rule `relation` of the core refuses a connection without a listed relation, so c3 lives in the JS mock only"""
    def item(item_id, name=None, **more):
        data = {"type": "Item", "source": "S1b fixture"}
        if name is not None:
            data["name"] = name
        data.update(more)
        return {"id": item_id, "data": data}
    proposed = {"run": "b0", "document": "doc.md", "sha256": "0" * 63 + "1", "passages": ["Proposed one is named here."], "original": {"name": "Proposed one"}}
    return {"id": "ctx.names", "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "names, states and relations",
            "categories": [{"id": "Item", "name": "Item", "fields": [{"name": "name", "label": "name", "input": "text"}]}],
            "relations": [{"name": "reported it to", "from": ["Item"], "to": ["Item"]}, {"name": "r" * 60, "from": ["Item"], "to": ["Item"]}],
            "nodes": [item("n1", "Jonathan Cefalu"), item("n2", "a" * 60), item("n3", "b" * 50), item("n4"), item("n5", "<img src=x onerror=alert(1)>"),
                      item("n6", "Proposed one", proposed=proposed), item("n7", "Confirmed one")],
            "edges": [{"id": "c1", "from": "n1", "to": "n6", "data": {"relation": "reported it to", "source": "S1b fixture"}},
                      {"id": "c2", "from": "n6", "to": "n7", "data": {"relation": "r" * 60, "source": "S1b fixture"}}]}


class Page:
    """the server, the page and the drag helpers of both checks (a mixin: the test classes below add unittest.TestCase)"""
    viewport = VIEWPORT_EDIT

    def setUp(self):
        try:
            self.server = graph_view_server.start()
        except RuntimeError as err:
            self.fail(str(err))
        self.addCleanup(self.server.stop)
        import graph_model
        from mia_agent import Storage
        from storage_files import FileBackend
        saved = graph_model.GraphModel(Storage(FileBackend(self.server._folders[0])), author="anna").save_graph(ctx_names())
        self.assertTrue(saved.saved, saved)
        self.requests = []

    # ---- the page, as VIEW's and EDIT's checks open it

    def page(self, user="anna"):
        context = _browser.new_context(viewport=self.viewport, device_scale_factor=1, locale="en-US")
        self.addCleanup(context.close)
        context.set_default_timeout(STEP)
        answer = context.request.post(self.server.url + "/api/login", data=json.dumps({"user": user, "password": PASSWORDS[user]}),
                                      headers={"Content-Type": "application/json", "Origin": self.server.origin})
        self.assertEqual(answer.status, 200, "login as %s" % user)
        page = context.new_page()
        page.on("request", lambda r: self.requests.append((r.method, r.url)))
        page.on("dialog", lambda d: d.dismiss())
        page.goto(self.server.url + "/graph/")
        page.wait_for_selector("[data-area=graph-list]")
        return page

    def open(self, page, graph_id):
        page.click('[data-graph-id="%s"]' % graph_id)
        self.opened(page, graph_id)

    def opened(self, page, graph_id):
        """waits until `graph_id` is the open graph and its picture has settled: `settled` alone is still true from the graph before (A-412)"""
        page.wait_for_function("""(id) => document.querySelector(`[data-graph-id="${id}"]`)?.getAttribute('aria-current') === 'true'
            && window.graphViewTest?.settled === true""", arg=graph_id, timeout=STEP)

    def view(self, page, call):
        return page.evaluate("() => window.graphViewTest.%s" % call)

    def place(self, page, step_id):
        return self.view(page, "domPosition('%s')" % step_id)

    def need(self, page, selector, state="attached"):
        try:
            page.wait_for_selector(selector, state=state, timeout=HOOK)
        except _timeout:
            self.fail("%s not found (%s within %d ms)" % (selector, state, HOOK))
        return page.locator(selector).first

    def edit(self, page):
        self.need(page, "#edit-start", "visible").click()
        self.need(page, "[data-area=side-panel]")

    def ends(self, page):
        """the connection form's two ends as they stand: a drag that connects fills them, a move leaves them alone"""
        return (self.need(page, "select[data-connect=from]").input_value(), self.need(page, "select[data-connect=to]").input_value())

    def drag(self, page, start, end, shift=False):
        """a mouse drag from page point `start` to `end` in small steps as EDIT's TC-GA-054 drags; Shift held for the whole drag with the keyboard's down and up (TR-CTQ-022)"""
        if shift:
            page.keyboard.down("Shift")
        page.mouse.move(start["x"], start["y"])
        page.mouse.down()
        page.mouse.move((start["x"] + end["x"]) / 2, (start["y"] + end["y"]) / 2, steps=5)
        page.mouse.move(end["x"], end["y"], steps=5)
        page.mouse.up()
        if shift:
            page.keyboard.up("Shift")

    def settle_at(self, page, step_id, target):
        """waits until `step_id` is within NEAR px of `target` and then holds its place for 10 animation frames (page state, not a sleep); returns where it is"""
        try:
            page.wait_for_function("([id, x, y, d]) => { const p = window.graphViewTest.domPosition(id); return Math.abs(p.x - x) <= d && Math.abs(p.y - y) <= d; }",
                                   arg=[step_id, target["x"], target["y"], NEAR], timeout=HOOK)
        except _timeout:
            pass                                     # the assertion that follows names the place the step has instead
        page.evaluate("""id => new Promise(done => { let last = null, same = 0, n = 0; const tick = () => {
            const p = JSON.stringify(window.graphViewTest.domPosition(id)); same = p === last ? same + 1 : 0; last = p; n += 1;
            if (same >= 10 || n > 300) done(n); else requestAnimationFrame(tick); }; requestAnimationFrame(tick); })""", step_id)
        return self.place(page, step_id)

    def assertNear(self, place, target, what):
        self.assertTrue(abs(place["x"] - target["x"]) <= NEAR and abs(place["y"] - target["y"]) <= NEAR,
                        "%s: at (%.1f, %.1f), expected (%.1f, %.1f) +-%d px" % (what, place["x"], place["y"], target["x"], target["y"], NEAR))

    @staticmethod
    def shifted(point, dx, dy):
        return {"x": point["x"] + dx, "y": point["y"] + dy}

    def empty_ground(self, page, ids):
        """a point of the picture at least 60 px from every step and 150 px from its edges (so that a drag of 100 px ends inside it); the one farthest from all steps"""
        box = page.locator("[data-area=picture]").bounding_box()
        places = [self.place(page, i) for i in ids]
        best = None
        for x in range(int(box["x"] + 150), int(box["x"] + box["width"] - 150), 40):
            for y in range(int(box["y"] + 150), int(box["y"] + box["height"] - 150), 40):
                near = min(((x - p["x"]) ** 2 + (y - p["y"]) ** 2) ** 0.5 for p in places)
                if best is None or near > best[0]:
                    best = (near, {"x": x, "y": y})
        self.assertIsNotNone(best, "the picture is too small for a drag on empty ground: %s" % box)
        self.assertGreaterEqual(best[0], 60, "no empty ground in the picture (nearest step %.0f px)" % best[0])
        return best[1]


class EditDrags(Page, unittest.TestCase):

    @mark.req("REQ-GA-219")
    def test_TC_GA_215_a_plain_drag_moves_a_step_and_the_view_in_edit_mode(self):
        """TC-GA-215 (plain drag on a context graph): in edit mode a drag on n1 moves it by the distance and a drag on empty ground moves the view; no form opens.
        Example: n1 dragged 100 px to the right ends 100 px (+-2) from where it was, the other six steps stay; the ground dragged 100 px moves all seven by 100 px."""
        # Given the owner, ctx.names opened, in edit mode
        page = self.page()
        self.open(page, "ctx.names")
        self.edit(page)
        before = {i: self.place(page, i) for i in STEPS}
        ends = self.ends(page)
        # When the owner drags n1 by 100 px
        target = self.shifted(before["n1"], 100, 0)
        self.drag(page, before["n1"], target)
        # Then n1 ends 100 px from where it was and every other step has not moved
        self.assertNear(self.settle_at(page, "n1", target), target, "n1 dragged by 100 px in edit mode")
        for i in STEPS[1:]:
            self.assertNear(self.place(page, i), before[i], "%s, not dragged" % i)
        # When the owner drags empty ground by 100 px
        mid = {i: self.place(page, i) for i in STEPS}
        ground = self.empty_ground(page, STEPS)
        self.drag(page, ground, self.shifted(ground, 100, 0))
        # Then the view moved: every step is 100 px from where it was
        moved = self.shifted(mid["n7"], 100, 0)
        self.settle_at(page, "n7", moved)
        for i in STEPS:
            self.assertNear(self.place(page, i), self.shifted(mid[i], 100, 0), "%s after the ground drag" % i)
        # And neither drag filled the connection form, and nothing was written
        self.assertEqual(self.ends(page), ends)
        self.assertEqual([r for r in self.requests if r[0] not in ("GET",) and not r[1].split("?")[0].endswith("/check")], [])

    @mark.req("REQ-GA-219", "REQ-GA-220")
    def test_TC_GA_215_on_the_same_two_steps_a_plain_drag_moves_and_a_shift_drag_connects(self):
        """TC-GA-215 (plain and Shift on cp2.multi): the plain drag of var.in onto var.out moves var.in and fills no form; the same with Shift fills the form and does not move var.in.
        Example: plain: var.in ends where var.out is, the form's ends unchanged; Shift: from var.in, to var.out, var.in where it was (+-2 px).
        The form's confirm and cancel are TC-GA-054's (A-401)."""
        # Given the owner and cp2.multi in edit mode (a new page for each drag, so the two start from the same places)
        plain, shift = self.page(), self.page()
        for page in (plain, shift):
            self.open(page, "cp2.multi")
            self.edit(page)
        here, there = self.place(plain, "var.in"), self.place(plain, "var.out")
        ends = self.ends(plain)
        # When the owner drags var.in onto var.out without Shift
        self.drag(plain, here, there)
        # Then var.in moved there and the form's ends are as before
        self.assertNear(self.settle_at(plain, "var.in", there), there, "var.in dragged without Shift")
        self.assertEqual(self.ends(plain), ends)
        self.assertEqual(len(plain.evaluate("() => window.graphEditTest.working().edges")), 2)
        # When the owner drags var.in onto var.out with Shift held
        here, there = self.place(shift, "var.in"), self.place(shift, "var.out")
        self.drag(shift, here, there, shift=True)
        # Then the form has from var.in and to var.out, and var.in has not moved
        self.assertEqual(self.ends(shift), ("var.in", "var.out"))
        self.assertNear(self.settle_at(shift, "var.in", here), here, "var.in dragged with Shift")

    @mark.req("REQ-GA-220")
    def test_TC_GA_215_outside_edit_mode_a_shift_drag_moves_and_opens_no_form(self):
        """TC-GA-215 (outside edit mode): a Shift-drag of var.in onto var.out outside edit mode moves the step and opens no form.
        Example: cp2.multi shown, not edited: var.in ends where var.out is; no side panel and no connection form in the page."""
        # Given the owner and cp2.multi shown, not in edit mode
        page = self.page()
        self.open(page, "cp2.multi")
        here, there = self.place(page, "var.in"), self.place(page, "var.out")
        # When the owner drags var.in onto var.out with Shift held
        self.drag(page, here, there, shift=True)
        # Then the step moved there and no side panel or connection form is in the page
        self.assertNear(self.settle_at(page, "var.in", there), there, "var.in dragged with Shift outside edit mode")
        self.assertEqual(page.locator("[data-area=side-panel], select[data-connect]").count(), 0)

    @mark.req("REQ-GA-221")
    def test_TC_GA_215_the_hint_says_how_to_connect_only_in_edit_mode(self):
        """TC-GA-215 (hint): in edit mode the panel holds one hint line with "Shift", "drag" and the connection form; outside edit mode there is none.
        Example: [data-area=side-panel] [data-hint=connect] -> one element, e.g. "Hold Shift and drag from one step to another to open the connection form"."""
        # Given the owner and cp2.multi shown: no hint yet
        page = self.page()
        self.open(page, "cp2.multi")
        self.assertEqual(page.locator(HINT).count(), 0)
        # When the owner chooses Edit
        self.edit(page)
        # Then the side panel holds exactly one hint line that names Shift, drag and the form
        self.need(page, "[data-area=side-panel] " + HINT)
        self.assertEqual(page.locator("[data-area=side-panel] " + HINT).count(), 1)
        self.assertEqual(page.locator(HINT).count(), 1)
        text = page.locator(HINT).inner_text()
        self.assertIn("Shift", text)
        self.assertRegex(text.lower(), r"\bdrag")
        self.assertIn("form", text.lower())
        # When the owner discards the session (no change: nothing asks)
        self.need(page, "#edit-discard").click()
        page.wait_for_selector("[data-area=side-panel]", state="detached", timeout=STEP)
        # Then no hint is in the page
        self.assertEqual(page.locator(HINT).count(), 0)


class LaterLines(Page, unittest.TestCase):
    viewport = VIEWPORT_FRAME

    @mark.req("REQ-GA-222")
    def test_TC_GA_216_no_line_names_edit_or_replay_and_their_controls_are_there(self):
        """TC-GA-216: at 1280 x 800 the actions row and the replay part hold no line naming EDIT or REPLAY, and the editor's and the replay's controls are there.
        Example: [data-area=actions-row] has #edit-start and no `.later` line; [data-replay] has its controls and no text naming EDIT or REPLAY.
        (The lines RUN and SEARCH, one line each and no control, and the areas by label are TC-GA-033's, A-402.)"""
        # Given Firefox at 1280 x 800, the owner logged in, cp2.multi opened
        page = self.page()
        self.open(page, "cp2.multi")
        # When the page is inspected
        actions, replay = page.locator("[data-area=actions-row]"), page.locator("[data-replay]")
        # Then the editor's controls and the replay part are there, visible
        self.assertTrue(actions.locator("#edit-start").is_visible(), "the Edit button is not shown")
        self.assertEqual(replay.count(), 1, "the replay part is not in the page")
        self.assertGreater(replay.locator("button, select, input").count(), 0, "the replay part holds no control")
        # And neither area holds a later line, and the page holds no element for one of EDIT and REPLAY
        for name, area in (("actions row", actions), ("replay part", replay)):
            self.assertEqual(area.locator(".later, [data-later]").count(), 0, "%s holds a later line" % name)
        self.assertEqual(page.locator("[data-later=EDIT], [data-later=REPLAY]").count(), 0)
        # And no text of either area names EDIT or REPLAY (the subgoals; the button's own word is Edit)
        for name, area in (("actions row", actions), ("replay part", replay)):
            text = area.first.text_content()
            self.assertIsNone(re.search(r"\b(EDIT|REPLAY)\b|G-V4\.(EDIT|REPLAY)|comes? with", text), "%s names a later subgoal: %r" % (name, text.strip()[:200]))


class NewGraph(Page, unittest.TestCase):
    viewport = VIEWPORT_FRAME

    @mark.req("REQ-GA-212", "REQ-GA-213", "REQ-GA-214")
    def test_TC_GA_213_a_new_graph_is_made_opened_and_in_view_in_firefox(self):
        """TC-GA-213 (browser part): the owner's "New graph" makes a graph, opens it and brings its entry into the visible part of the list; ben has no button.
        Example: ID zz.new, kind context, at 1280 x 800 with a list longer than its area and the filter cp2 typed -> 200, filter empty, zz.new is the open graph, its entry inside the list's area."""
        # Given a guest's page that has the answers on who is logged in (the viewer and the editor each ask; the editor makes the button after its answer)
        guest = self.page("ben")
        guest.wait_for_function("() => performance.getEntriesByType('resource').filter((e) => e.name.endsWith('/api/v2/me')).length >= 2", timeout=STEP)
        guest.wait_for_selector("[data-graph-id]")
        guest.evaluate("() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))")
        # Then there is no usable button
        self.assertFalse(guest.locator("#new-graph").is_visible(), "ben sees New graph")
        # Given the owner's page
        page = self.page()
        self.need(page, "#new-graph", "visible").click()
        # And a filter that does not match the new graph
        page.wait_for_selector("[data-graph-id]")
        page.fill("#graph-filter", "cp2")
        # When the owner fills in the form and creates the graph
        self.need(page, "[data-new-field=id]", "visible").fill("zz.new")
        page.wait_for_selector("[data-new-field=kind] option[value=context]", state="attached")
        page.locator("[data-new-field=kind]").select_option("context")
        with page.expect_response(lambda r: r.request.method == "POST" and r.url.endswith("/api/v2/graphs")) as answer:
            page.click("#new-graph-create")
        self.assertEqual(answer.value.status, 200)
        # Then it is the open graph and the form is closed
        page.wait_for_function("() => document.querySelector('[data-graph-id=\"zz.new\"]')?.getAttribute('aria-current') === 'true'", timeout=STEP)
        page.wait_for_selector("form[data-new-graph]", state="hidden")
        # And the filter no longer hides it
        self.assertEqual(page.locator("#graph-filter").input_value(), "")
        # And its entry is in the visible part of a list that has to scroll
        where = """() => { const e = document.querySelector('[data-graph-id="zz.new"]'); let s = e.parentElement;
            while (s && s.scrollHeight <= s.clientHeight + 1) s = s.parentElement;
            const a = e.getBoundingClientRect(), b = s?.getBoundingClientRect();
            return { scrolls: Boolean(s?.closest('[data-area=graph-list]')), top: a.top - b?.top, bottom: b?.bottom - a.bottom }; }"""
        try:
            page.wait_for_function("() => { const p = (%s)(); return p.top >= -1 && p.bottom >= -1; }" % where, timeout=HOOK)
        except _timeout:
            pass                                     # the assertions that follow name the place
        place = page.evaluate(where)
        self.assertTrue(place["scrolls"], "the list does not scroll, the check says nothing: %s" % place)
        self.assertGreaterEqual(min(place["top"], place["bottom"]), -1, "zz.new is outside the visible part of the list: %s" % place)


if __name__ == "__main__":
    unittest.main()
