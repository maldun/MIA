"""
Browser checks of the replay part (G-V4.REPLAY, level browser, stage 2): TC-GA-079, 095, 097, 098, 100, 101, 109, 110 and 111 of
specs/mia/goals/G-V4.REPLAY/test-spec.md, under TR-REPLAY-006 (the stores and inputs), TR-REPLAY-010 (the real page in Firefox) and 014, with
TR-VIEW-010 to 013 for places, requests, keys and colours and EDIT's headless Tab rule (A-212). Firefox of Playwright for Python
(requirements-browser.txt), headless, 1280 x 800 (D-711), scale 1, en-US, a new context per check; VIEW's server helper unchanged
(tests/helpers/graph_view_server.py: the real v3 backend and graph_app/ on one origin, a throw-away files store with cp2.multi, anna the owner).
The sequences of TR-REPLAY-002 are kept through routes 9 and 10 (tests/helpers/replay_sequences.json). The checks read only the hooks of
specs/mia/goals/G-V4.REPLAY/page-interface-note.md, VIEW's and EDIT's hooks, visible text and what the API answers; they wait on page state.
A hook that is not there fails the check within HOOK ms with its name. Skipped with the reason where Playwright or its Firefox is missing,
never passed. VIEW's TC-GA-033 runs unchanged in tests/acceptance/test_graph_view_browser.py (REQ-GA-123, D-695).
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_graph_replay_browser.py
"""
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
REPO = os.path.dirname(TESTS)
sys.path.insert(0, os.path.join(TESTS, "helpers"))
sys.path.insert(0, REPO)

from markers import mark          # noqa: E402
import graph_view_server          # noqa: E402
import replay_sequences           # noqa: E402

STEP = 10000                      # ms, VIEW's step timeout (TR-VIEW-008)
HOOK = 5000                       # ms, the wait for a replay hook: short, so a check fails fast while the page is not built
VIEWPORT = {"width": 1280, "height": 800}      # D-711, REQ-GA-118, as TC-GA-033
PASSWORDS = graph_view_server.PASSWORDS
HOSTILE = '<img src=x onerror=alert(1)> "quoted" & more'       # TR-REPLAY-006, REQ-GA-096
MULTI = "/api/v2/graphs/cp2.multi"
CONTROLS = ["#replay-back", "#replay-compare", "#replay-end", "#replay-forward", "#replay-start"]
CHOICES = ["data-replay-from", "data-replay-to"]
ARRANGED = {"var.in": {"x": 0, "y": 0}, "step.write": {"x": 200, "y": 0}, "var.out": {"x": 400, "y": 0}}       # TR-REPLAY-006, TC-GA-100
TOKENS = os.path.join(REPO, "graph_app", "tokens.css")

_playwright = _browser = _timeout = None


def setUpModule():
    global _playwright, _browser, _timeout
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    except ImportError:
        raise unittest.SkipTest("Playwright for Python is not installed (pip install -r requirements-browser.txt, TR-REPLAY-010)")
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


class HttpRoutes:
    """routes 4, 9 and 10 of cp2.multi over HTTP with the page's session, for replay_sequences.keep (outside the page's request record)"""

    def __init__(self, check, page):
        self.check, self.page = check, page

    def read(self, version=None):
        return self.check.stored(self.page, "cp2.multi", version)

    def save(self, sent):
        return self.check.answer(self.page, "PUT", MULTI, sent)

    def restore(self, version, reason):
        return self.check.answer(self.page, "POST", MULTI + "/restore", {"version": version, **({"reason": reason} if reason else {})})


class ReplayBrowserCheck(unittest.TestCase):

    def setUp(self):
        try:
            self.server = graph_view_server.start(ids=["cp2.multi"])
        except RuntimeError as err:
            self.fail(str(err))
        self.addCleanup(self.server.stop)
        self.requests, self.dialogs = [], []

    # ---- the page, as VIEW's checks open it (TR-VIEW-008, 011), at TR-REPLAY-010's size

    def page(self, color_scheme="light"):
        """a new context, anna (the owner) logged in through /api/login, the page loaded at /graph/, every request and browser dialog recorded"""
        context = _browser.new_context(viewport=VIEWPORT, device_scale_factor=1, locale="en-US", color_scheme=color_scheme)
        self.addCleanup(context.close)
        context.set_default_timeout(STEP)
        answer = context.request.post(self.server.url + "/api/login", data=json.dumps({"user": "anna", "password": PASSWORDS["anna"]}),
                                      headers={"Content-Type": "application/json", "Origin": self.server.origin})
        self.assertEqual(answer.status, 200, "login")
        page = context.new_page()
        page.on("request", lambda r: self.requests.append((r.method, r.url)))
        page.on("dialog", lambda d: (self.dialogs.append((d.type, d.message)), d.dismiss()))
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

    def answer(self, page, method, path, body):
        status, answer = self.call(page, method, path, body)
        if status != 200:
            raise AssertionError("setup: %s %s refused with %d: %s" % (method, path, status, answer))      # TR-REPLAY-006: the rule named
        return answer

    def stored(self, page, graph_id, version=None):
        status, answer = self.call(page, "GET", "/api/v2/graphs/%s%s" % (graph_id, "" if version is None else "?version=%d" % version))
        self.assertEqual(status, 200, answer)
        return answer

    def keep(self, page, name):
        """sequence `name` of TR-REPLAY-002 kept on cp2.multi through routes 9 and 10 as the owner"""
        return replay_sequences.keep(HttpRoutes(self, page), name)

    def settled(self, page):
        page.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true", timeout=STEP)   # TR-VIEW-010

    def open_history(self, page, version=None):
        """cp2.multi opened, its history opened and `version` (default: the current one) shown"""
        page.click('[data-graph-id="cp2.multi"]')
        self.settled(page)
        page.click("#history-open")
        if version is not None:
            page.click('[data-version="%d"]' % version)
            self.settled(page)

    # ---- the replay part's hooks (page-interface-note.md section 3)

    def need(self, page, selector, state="attached"):
        """the first element of `selector`, waited for at most HOOK ms; a missing hook fails the check with its name"""
        try:
            page.wait_for_selector(selector, state=state, timeout=HOOK)
        except _timeout:
            self.fail("%s not found (%s within %d ms; page-interface-note.md section 3)" % (selector, state, HOOK))
        return page.locator(selector).first

    def replay_state(self, page):
        try:
            page.wait_for_function("() => window.graphReplayTest && typeof window.graphReplayTest.state === 'function'", timeout=HOOK)
        except _timeout:
            self.fail("window.graphReplayTest.state() not found (page-interface-note.md section 3)")
        return page.evaluate("() => window.graphReplayTest.state()")

    def choose(self, page, start, end):
        self.need(page, "[data-replay] select[data-replay-from]").select_option(str(start))
        self.need(page, "[data-replay] select[data-replay-to]").select_option(str(end))

    def press(self, page, selector, times=1):
        """a control of the replay part clicked `times` times; after each the page has reached the next step and settled"""
        for _ in range(times):
            before = self.replay_state(page).get("step")
            self.need(page, "[data-replay] " + selector, "visible").click()
            self.wait_step(page, before, selector)

    def wait_step(self, page, before, selector):
        modes = {"#replay-start": "playback", "#replay-compare": "comparison", "#replay-end": "playback"}
        if selector == "#replay-start":      # a Start after End finds the mode already playback: wait for its step 0 (REQ-GA-102)
            try:
                page.wait_for_function("() => { const s = window.graphReplayTest.state(); return s.mode === 'playback' && s.step === 0; }", timeout=STEP)
            except _timeout:
                self.fail("#replay-start did not lead to a playback at step 0 (at %r)" % (self.replay_state(page),))
        elif selector == "#replay-end":      # End goes to the last step and the playback stays (REQ-GA-102, D-848)
            try:
                page.wait_for_function("() => { const s = window.graphReplayTest.state(); return s.mode === 'playback' && s.step === s.steps.length && s.step > 0; }", timeout=STEP)
            except _timeout:
                self.fail("#replay-end did not reach the last step of a running playback (at %r)" % (self.replay_state(page),))
        elif selector in modes:
            try:
                page.wait_for_function("m => window.graphReplayTest.state().mode === m", arg=modes[selector], timeout=STEP)
            except _timeout:
                self.fail("%s did not lead to the mode %s (at %r)" % (selector, modes[selector], self.replay_state(page).get("mode")))
        if selector in ("#replay-forward", "#replay-back"):
            want = before + (1 if selector == "#replay-forward" else -1)
            try:
                page.wait_for_function("n => window.graphReplayTest.state().step === n", arg=want, timeout=STEP)
            except _timeout:
                self.fail("%s did not reach step %d (at %r)" % (selector, want, self.replay_state(page).get("step")))
        self.settled(page)

    def line(self, page):
        return self.need(page, "[data-replay] [data-replay-line]").inner_text()

    def token_colours(self, page):
        """every colour token of graph_app/tokens.css as the browser resolves it in the shown theme (TR-VIEW-013)"""
        with open(TOKENS, encoding="utf-8") as f:
            names = sorted(set(re.findall(r"(--[a-z][a-z0-9-]*)\s*:", f.read())))
        return set(page.evaluate("""names => names.map(n => { const p = document.createElement('div'); p.style.color = 'rgb(1, 2, 3)';
            p.style.setProperty('color', 'var(' + n + ')'); document.body.append(p); const c = getComputedStyle(p).color; p.remove(); return c; })
            .filter(c => c !== 'rgb(1, 2, 3)')""", names))

    def tab(self, page):
        """one Tab, with the page's end as headed Firefox has it (D-679, A-212), as EDIT's checks do"""
        page.evaluate("() => { window.__tabEvent = null; addEventListener('keydown', e => { window.__tabEvent = e; }, {capture: true, once: true}); }")
        before = page.evaluate_handle("() => document.activeElement")
        page.keyboard.press("Tab")
        if page.evaluate("""h => { const a = document.activeElement, e = window.__tabEvent;
                return a === h && a !== document.body && a !== document.documentElement && !!e && !e.defaultPrevented; }""", before):
            page.evaluate("() => { const b = document.body; b.tabIndex = -1; b.focus(); b.removeAttribute('tabindex'); }")

    def reach(self, page, selector, list_item=None, limit=150):
        """Tab (ArrowDown inside the list `list_item`) until the focused element matches `selector` (TR-VIEW-012)"""
        focused = lambda: page.evaluate("""() => { const a = document.activeElement; if (!a || a === document.body) return 'body';
            return a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') + [...a.attributes].filter(x => x.name.startsWith('data-')).map(x => '[' + x.name + '=' + x.value + ']').join(''); }""")
        matches = lambda s: page.evaluate("s => !!document.activeElement && document.activeElement.matches(s)", s)
        trail = [focused()]
        for _ in range(limit):
            if matches(selector):
                return
            in_list = list_item and matches(list_item)
            if in_list:
                page.keyboard.press("ArrowDown")
            else:
                self.tab(page)
            if in_list and focused() == trail[-1]:
                self.tab(page)
            trail.append(focused())
        self.fail("%s not reached by keyboard; focus went %s" % (selector, trail[-12:]))

    def choose_by_keys(self, page, value, limit=40):
        page.keyboard.press("Home")
        for _ in range(limit):
            if page.evaluate("() => document.activeElement.value") == value:
                return
            page.keyboard.press("ArrowDown")
        self.fail("option %r not reached in %s" % (value, page.evaluate("() => [...document.activeElement.options].map(o => o.value)")))

    def not_read(self, requests):
        """requests that are not a GET"""
        return [(m, u) for m, u in requests if m != "GET"]

    # ---- the checks

    @mark.req("REQ-GA-096")
    def test_TC_GA_079_the_record_stays_text_in_the_browser(self):
        """TC-GA-079: an entry whose reason and new value are `<img src=x onerror=alert(1)> "quoted" & more` shows that text as written in the list
        and in the playback line; the number of img, script and b elements does not change and no dialog opens.
        Example: [data-entry="5.1"] [data-reason] reads the hostile text exactly; the line of step 1 holds it (or its JSON form)."""
        # Given a version 5 of cp2.multi kept with one entry whose reason and new value are the hostile text; a listener for dialogs
        page = self.page()
        entry = {"op": "change_step", "target": "var.in", "before": {"type": "data", "value": "x"}, "after": {"type": "data", "value": HOSTILE}, "reason": HOSTILE}
        graph = replay_sequences.played(self.stored(page, "cp2.multi")["graph"], [entry])
        self.answer(page, "PUT", MULTI, {"graph": replay_sequences.body(graph), "expected_version": 4, "changes": [entry]})
        count = "() => document.querySelectorAll('img, script, b').length"
        self.open_history(page, 5)
        before = page.evaluate(count)
        # When the owner shows that version and plays its change
        entry = self.need(page, '[data-replay] [data-entry="5.1"]', "visible")
        listed = (entry.locator("[data-entry-text]").inner_text(), entry.locator("[data-reason]").inner_text())
        self.choose(page, 4, 5)
        self.press(page, "#replay-start")
        self.press(page, "#replay-forward")
        line = self.line(page)
        # Then the text appears exactly as written in the list and in the playback line
        self.assertEqual(listed[1], HOSTILE)
        self.assertIn(json.dumps(HOSTILE), listed[0])
        self.assertTrue(HOSTILE in line or json.dumps(HOSTILE) in line, line)
        # And no image, script or bold element appears and no dialog opens
        self.assertEqual(page.evaluate(count), before)
        self.assertEqual(self.dialogs, [])

    @mark.req("REQ-GA-116")
    def test_TC_GA_095_the_three_marks_have_their_own_colours(self):
        """TC-GA-095: comparing versions 3 and 6 of sequence D, the colours of the marks added, removed and changed differ from each other in light
        and in dark, and each is the value of one of that theme's colour tokens.
        Example: light: added = var(--ok), removed = var(--danger), changed = var(--warn) as the browser resolves them (any three distinct tokens)."""
        for scheme in ("light", "dark"):
            # Given Firefox in the colour scheme; sequence D kept on a throw-away store
            page = self.page(color_scheme=scheme)
            if scheme == "light":
                self.keep(page, "D")
            self.open_history(page, 6)
            # When versions 3 and 6 are compared and the colours of the three marks are read
            self.choose(page, 3, 6)
            self.press(page, "#replay-compare")
            colours = page.evaluate("() => window.graphReplayTest && window.graphReplayTest.markColours && window.graphReplayTest.markColours()")
            self.assertIsNotNone(colours, "window.graphReplayTest.markColours() not found (page-interface-note.md section 3)")
            # Then the three colours differ from each other and each is a token value of the theme
            self.assertEqual(sorted(colours), ["added", "changed", "removed"])
            self.assertEqual(len(set(colours.values())), 3, (scheme, colours))
            tokens = self.token_colours(page)
            for word, colour in colours.items():
                self.assertIn(colour, tokens, "%s: the colour of %s is no token value" % (scheme, word))

    @mark.req("REQ-GA-118", "REQ-GA-123")
    def test_TC_GA_097_list_and_controls_in_the_replay_part(self):
        """TC-GA-097: at 1280 x 800 with the history open, the list, Start, Back, Forward, End, Compare and the From and To choices lie inside
        [data-area=history-row] and are visible; exactly one visible [data-later=REPLAY], one line, no button, field or link inside it.
        Example: [data-area=history-row] [data-replay] #replay-start visible; [data-later=REPLAY] text one line, 0 controls."""
        # Given Firefox at 1280 x 800, cp2.multi with sequence A, the history open
        page = self.page()
        self.keep(page, "A")
        self.open_history(page, 5)
        # When the page is inspected
        # Then the list, the five controls and the two choices are inside the history row and visible
        for selector in ["[data-replay-list]", *CONTROLS, "select[data-replay-from]", "select[data-replay-to]"]:
            el = self.need(page, "[data-area=history-row] [data-replay] " + selector, "visible")
            self.assertTrue(el.is_visible(), selector)
        # And exactly one REPLAY line is visible, one line, with no control inside it
        later = page.locator("[data-later=REPLAY]")
        self.assertEqual(later.count(), 1)
        self.assertTrue(later.is_visible())
        self.assertEqual(len(later.inner_text().strip().splitlines()), 1)
        self.assertEqual(later.locator("button, input, select, textarea, a").count(), 0)

    @mark.req("REQ-GA-119")
    def test_TC_GA_098_the_current_step_highlighted_and_in_view(self):
        """TC-GA-098: in the span 4 to 7 of sequence B, after Forward twice exactly entry 2 of version 5 is highlighted and inside the list's visible
        box; after Back twice no entry is highlighted.
        Example: [data-entry="5.2"][aria-current=step] the only highlighted item, its box within [data-replay-list]'s box."""
        # Given Firefox at 1280 x 800; sequence B; From 4, To 7, started
        page = self.page()
        self.keep(page, "B")
        self.open_history(page, 7)
        self.choose(page, 4, 7)
        self.press(page, "#replay-start")
        # When the owner steps forward twice
        self.press(page, "#replay-forward", 2)
        # Then exactly entry 2 of version 5 is highlighted and visible in the list
        current = page.locator('[data-replay-list] [aria-current="step"]')
        self.assertEqual(current.count(), 1)
        self.assertEqual(current.get_attribute("data-entry"), "5.2")
        inside = page.evaluate("""() => { const e = document.querySelector('[data-replay-list] [aria-current="step"]').getBoundingClientRect();
            const l = document.querySelector('[data-replay-list]').getBoundingClientRect();
            return e.height > 0 && e.top >= l.top - 0.5 && e.bottom <= l.bottom + 0.5 && e.left >= l.left - 0.5 && e.right <= l.right + 0.5; }""")
        self.assertTrue(inside, "the current entry is outside the list's visible box")
        # When the owner steps back twice, Then no entry is highlighted
        self.press(page, "#replay-back", 2)
        self.assertEqual(page.locator('[data-replay-list] [aria-current="step"]').count(), 0)

    @mark.req("REQ-GA-121", "REQ-GA-122")
    def test_TC_GA_100_steps_keep_their_places_through_a_span(self):
        """TC-GA-100: playing 4 to 7 of sequence B to the end, every step of version 4 keeps one place (whole pixels) in every state; var.note, added
        at step 2, gets a place without moving another step, the same in two plays; with a saved arrangement the steps stand at the saved places.
        Example: var.in, step.write, var.out at P before Start and in all 7 states; var.note at Q in play one and in play two."""
        for arranged in (False, True):
            # Given sequence B kept on a throw-away store (the second time with the arrangement of TR-REPLAY-006 saved)
            if arranged:
                self.server = graph_view_server.start(ids=["cp2.multi"])
                self.addCleanup(self.server.stop)
            page = self.page()
            self.keep(page, "B")
            if arranged:
                self.answer(page, "PUT", MULTI + "/arrangement", {"positions": ARRANGED})
            self.open_history(page, 7)
            plays = []
            for _ in range(2):
                # When the owner plays 4 to 7 to the end (twice)
                self.choose(page, 4, 7)
                self.press(page, "#replay-start")
                places = [page.evaluate("() => window.graphViewTest.positions()")]
                for _ in range(6):
                    self.press(page, "#replay-forward")
                    places.append(page.evaluate("() => window.graphViewTest.positions()"))
                plays.append(places)      # the next Start begins a new playback; End is disabled at the last step (D-848)
            # Then every step of version 4 has one place in every state
            for step in ("var.in", "step.write", "var.out"):
                seen = {(p[step]["x"], p[step]["y"]) for play in plays for p in play if step in p}
                self.assertEqual(len(seen), 1, "%s moved: %s" % (step, seen))
                if arranged:
                    self.assertEqual(seen, {(ARRANGED[step]["x"], ARRANGED[step]["y"])}, step)
            # And var.note, added at step 2, has a place from then on, the same in both plays
            note = {(p["var.note"]["x"], p["var.note"]["y"]) for play in plays for p in play[2:]}
            self.assertEqual(len(note), 1, "var.note's place: %s" % note)
            self.assertNotIn("var.note", plays[0][1])

    @mark.req("REQ-GA-124")
    def test_TC_GA_101_playback_and_comparison_by_keyboard(self):
        """TC-GA-101: with key presses only the owner opens the history of cp2.multi (sequence A kept), chooses From 4 and To 5, starts, steps
        forward to the end and back once, presses End and compares; each step does what it does by mouse.
        Example: Enter on #replay-forward three times -> state().step 3; Back -> 2; End -> mode playback, step 3 of 3; Compare -> 3 [data-difference]."""
        # Given sequence A kept; the page, no mouse event sent from here on
        page = self.page()
        self.keep(page, "A")
        page.reload()
        page.wait_for_selector("[data-area=graph-list]")
        # When the owner opens cp2.multi and its history by keys
        self.reach(page, '[data-graph-id="cp2.multi"]', list_item="[data-graph-id]")
        page.keyboard.press("Enter")
        self.settled(page)
        self.reach(page, "#history-open")
        page.keyboard.press("Enter")
        # And chooses From 4 and To 5
        self.reach(page, "[data-replay] select[data-replay-from]")
        self.choose_by_keys(page, "4")
        self.reach(page, "[data-replay] select[data-replay-to]")
        self.choose_by_keys(page, "5")
        # And starts, steps forward to the end and back once
        self.reach(page, "#replay-start")
        page.keyboard.press("Enter")
        page.wait_for_function("() => window.graphReplayTest && window.graphReplayTest.state().mode === 'playback'", timeout=STEP)
        for n in (1, 2, 3):
            self.reach(page, "#replay-forward")
            page.keyboard.press("Enter")
            page.wait_for_function("n => window.graphReplayTest.state().step === n", arg=n, timeout=STEP)
        self.reach(page, "#replay-back")
        page.keyboard.press("Enter")
        page.wait_for_function("() => window.graphReplayTest.state().step === 2", timeout=STEP)
        # And presses End: the playback stays, at its last step (REQ-GA-102)
        self.reach(page, "#replay-end")
        page.keyboard.press("Enter")
        page.wait_for_function("() => { const s = window.graphReplayTest.state(); return s.mode === 'playback' && s.step === 3 && s.steps.length === 3; }", timeout=STEP)
        # And End is disabled at the last step
        self.assertTrue(self.need(page, "[data-replay] #replay-end").is_disabled(), "End offered at the last step")
        # And compares; End is disabled in the comparison
        self.reach(page, "#replay-compare")
        page.keyboard.press("Enter")
        # Then the comparison of 4 and 5 is shown, as by mouse: three differences
        page.wait_for_function("() => window.graphReplayTest.state().mode === 'comparison'", timeout=STEP)
        self.assertEqual(page.locator("[data-replay-list] [data-difference]").count(), 3)
        self.assertTrue(self.need(page, "[data-replay] #replay-end").is_disabled(), "End offered in a comparison")

    def ac1_walk(self, page):
        """AC-1 (TR-REPLAY-006): in EDIT's editor the owner changes var.in's value x -> y ("new input"), adds a data step ("a note step") and gives e1
        the role order ("order only"), then keeps; returns the new step's ID"""
        page.click('[data-graph-id="cp2.multi"]')
        self.settled(page)
        page.click("#settings-open")
        page.select_option("[data-setting=edges]", "straight")     # a straight e1, so a click at its middle selects it
        self.need(page, "#edit-start", "visible").click()
        self.need(page, "[data-area=side-panel]")
        page.wait_for_function("() => window.graphEditTest && window.graphEditTest.working() !== undefined", timeout=HOOK)
        entries = lambda: page.evaluate("() => window.graphEditTest.entries().length")      # noqa: E731
        page.locator('[data-step-id="var.in"]').click()
        field = self.need(page, '[data-area=side-panel] [data-form-field="value"]')
        field.fill('"y"')
        field.dispatch_event("change")
        page.wait_for_function("() => window.graphEditTest.entries().length === 1", timeout=STEP)
        known = {n["id"] for n in page.evaluate("() => window.graphEditTest.working()")["nodes"]}
        self.need(page, "select[data-add-type]").select_option("data")
        self.need(page, "#add-step").click()
        page.wait_for_function("() => window.graphEditTest.entries().length === 2", timeout=STEP)
        new = [n["id"] for n in page.evaluate("() => window.graphEditTest.working()")["nodes"] if n["id"] not in known][0]
        self.settled(page)
        a = page.evaluate("() => window.graphViewTest.domPosition('var.in')")
        b = page.evaluate("() => window.graphViewTest.domPosition('step.write')")
        page.mouse.click((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2)
        self.need(page, '[data-area=side-panel] [data-form-field="role"]', "visible").select_option("order")
        page.wait_for_function("() => window.graphEditTest.entries().length === 3", timeout=STEP)
        self.assertEqual(entries(), 3)
        for n, reason in ((1, "new input"), (2, "a note step"), (3, "order only")):
            box = self.need(page, '[data-area=side-panel] input[data-reason="%d"]' % n)
            box.fill(reason)
            box.dispatch_event("change")
        self.need(page, "#edit-keep").click()
        page.wait_for_selector("[data-area=side-panel]", state="detached", timeout=STEP)
        self.settled(page)
        return new

    @mark.req("REQ-GA-132", "REQ-GA-094")
    def test_TC_GA_109_ac1_three_changes_with_reasons_played_back(self):
        """TC-GA-109 (AC-1, HR-011): three changes with reasons kept in EDIT's editor are listed in order with the owner, the time, before, after and
        the reason; the playback 4 to 5 ends said identical, forward to the end and back.
        Example: 5.1 `changed step var.in: value: "x" → "y"` "new input"; 5.2 added step <new> "a note step"; 5.3 changed connection e1 ... order
        "order only"; head line anna, version 5's time, from version 4; end of 4 -> 5 "identical"."""
        # Given a throw-away store with cp2.multi at version 4; the owner logged in
        page = self.page()
        # When the owner makes the three changes with reasons in the editor and keeps, and opens the history
        new = self.ac1_walk(page)
        page.click("#history-open")
        # Then the three changes are listed in order with the owner, the time, before, after and the reason
        time = [v["time"] for v in self.call(page, "GET", MULTI + "/versions")[1] if v["version"] == 5][0]
        head = self.need(page, '[data-replay] [data-record-head="5"]', "visible").inner_text()
        for part in ("anna", time, "from version 4"):
            self.assertIn(part, head)
        texts = [(self.need(page, '[data-entry="5.%d"] [data-entry-text]' % n).inner_text(), self.need(page, '[data-entry="5.%d"] [data-reason]' % n).inner_text())
                 for n in (1, 2, 3)]
        self.assertEqual(texts[0], ('changed step var.in: value: "x" → "y"', "new input"))
        self.assertIn("added step %s" % new, texts[1][0])
        self.assertEqual(texts[1][1], "a note step")
        self.assertIn("changed connection e1", texts[2][0])
        self.assertIn("order", texts[2][0])
        self.assertEqual(texts[2][1], "order only")
        # When the owner plays 4 to 5 to the end and back
        self.choose(page, 4, 5)
        self.press(page, "#replay-start")
        self.press(page, "#replay-forward", 3)
        end = self.line(page)
        self.press(page, "#replay-back", 3)
        # Then the end of the playback is said identical to version 5
        self.assertRegex(end, r"\bversion 5\b")
        self.assertRegex(end, r"\bidentical\b")
        self.assertNotRegex(end, r"\bnot identical\b")
        self.assertTrue(self.need(page, "[data-replay] #replay-back").is_disabled())

    @mark.req("REQ-GA-133")
    def test_TC_GA_110_ac2_two_versions_compared(self):
        """TC-GA-110 (AC-2, HR-011): versions 3 and 6 of sequence D' differ by one added step, one removed connection and one changed field: three lines,
        each marked in the picture with its own word.
        Example: [data-difference] x3; marks {var.note: added, e2: removed, step.write: changed}."""
        # Given sequence D' kept on a throw-away store
        page = self.page()
        self.keep(page, "D'")
        self.open_history(page, 6)
        # When the owner compares versions 3 and 6
        self.choose(page, 3, 6)
        self.press(page, "#replay-compare")
        # Then the three differences are listed
        lines = page.locator("[data-replay-list] [data-difference]")
        self.assertEqual(lines.count(), 3)
        self.assertEqual(lines.nth(0).inner_text().splitlines()[0].strip(), "removed connection e2: step.write → var.out")
        # And each is marked in the picture with its own word
        marks = page.evaluate("() => window.graphReplayTest && window.graphReplayTest.marks && window.graphReplayTest.marks()")
        self.assertIsNotNone(marks, "window.graphReplayTest.marks() not found (page-interface-note.md section 3)")
        self.assertEqual(marks, {"var.note": "added", "e2": "removed", "step.write": "changed"})

    @mark.req("REQ-GA-134")
    def test_TC_GA_111_ac3_no_way_to_alter_or_delete_a_change(self):
        """TC-GA-111 (AC-3, HR-011): after the walk of TC-GA-109 the replay part holds no control but the seven named; on a highlighted entry Delete,
        Backspace, a double click and the context menu open no field; route 7 reads the same afterwards and the page sent only GET requests.
        Example: buttons = the five #replay-*, selects = From and To; input/textarea/[contenteditable] count unchanged; route 7 equal before and after."""
        # Given the store of TC-GA-109 after its walk; the record read through the backend before
        page = self.page()
        self.ac1_walk(page)
        page.click("#history-open")
        record = self.call(page, "GET", MULTI + "/changes")[1]
        start = len(self.requests)
        fields = "() => document.querySelectorAll('input, textarea, [contenteditable=\"\"], [contenteditable=true]').length"
        # When every control of the replay part is listed
        self.need(page, "[data-area=history-row] [data-replay]")
        controls = page.evaluate("""() => { const p = document.querySelector('[data-replay]');
            return { buttons: [...p.querySelectorAll('button')].map(b => '#' + b.id).sort(),
                     selects: [...p.querySelectorAll('select')].map(s => s.hasAttribute('data-replay-from') ? 'data-replay-from' : s.hasAttribute('data-replay-to') ? 'data-replay-to' : 'other').sort(),
                     other: p.querySelectorAll('input, textarea, a, [contenteditable]').length }; }""")
        before = page.evaluate(fields)
        # And on a highlighted change the owner presses Delete and Backspace, double-clicks and opens the context menu
        self.choose(page, 4, 5)
        self.press(page, "#replay-start")
        self.press(page, "#replay-forward")
        current = self.need(page, '[data-replay-list] [aria-current="step"]', "visible")
        current.click()
        page.keyboard.press("Delete")
        page.keyboard.press("Backspace")
        current.dblclick()
        current.click(button="right")
        page.keyboard.press("Escape")
        # Then no control other than the seven exists, and no field opens
        self.assertEqual(controls, {"buttons": CONTROLS, "selects": CHOICES, "other": 0})
        self.assertEqual(page.evaluate(fields), before)
        # And the record reads the same afterwards and only reads were sent
        self.assertEqual(self.call(page, "GET", MULTI + "/changes")[1], record)
        self.assertEqual(self.not_read(self.requests[start:]), [])


if __name__ == "__main__":
    unittest.main()
