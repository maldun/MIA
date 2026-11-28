"""PROTOTYPE round 05 CP24 browser walk (not a protected test, D-609): the editor in VIEW's frame, once in layout A and once in layout B, headless
Firefox (Playwright, D-430 (4)). In each layout: open a context graph, Edit, add a claim, fill it, connect it, keep; open a workflow graph and
enter edit mode; restore version 1. Screenshots in light and dark go to round 05's folder.
A throw-away store and account; the prototype backend on 127.0.0.1:8862.
Run: <venv python> proto_checks/cp24_browser.py"""
import os, sys, tempfile, threading
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright, expect
import accounts, graph_context_proto as gc, graph_proto_app
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp2_check import populate
from proto_checks.cp26_check_fixtures import lookup, other

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

PORT = 8862
SHOTS = os.path.join(REPO, "specs/mia/goals/G-V4/prototype/rounds/05")
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s"))
populate(be)
model = gc.ContextGraphModel(Storage(be), author="cp24")
assert model.save_graph(lookup()).saved and model.save_graph(other()).saved
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp24")
server = make_server("127.0.0.1", PORT, graph_proto_app.create_app(be, acc, port=PORT), threaded=True)
threading.Thread(target=server.serve_forever, daemon=True).start()
WORKFLOW = next(i for i in sorted(be.ids("graphs")) if model.tables.get("graphs", i)["doc"]["data"]["kind"] == "workflow")

AREA = {"A": {"add-step": "actions-row", "add-conn": "actions-row", "keep": "actions-row", "discard": "actions-row", "undo": "actions-row",
              "save-arr": "actions-row", "rules": "left-column", "detail": "left-column", "session-changes": "left-column"},
        "B": {"add-step": "edit-panel", "add-conn": "edit-panel", "keep": "edit-panel", "discard": "edit-panel", "undo": "actions-row",
              "save-arr": "actions-row", "rules": "edit-panel", "detail": "edit-panel", "session-changes": "edit-panel"}}

def walk(page, layout, theme):
    page.evaluate("t => localStorage.setItem('mia.theme', t)", theme)
    page.goto("http://127.0.0.1:%d/edit/?layout=%s" % (PORT, layout))
    page.locator('li[data-graph-id="ctx.lookup"]').click()
    expect(page.locator("#edit-toggle")).to_be_enabled()
    page.click("#edit-toggle")
    places = {i: page.evaluate("id => document.getElementById(id)?.closest('[data-area]')?.dataset.area", i) for i in AREA[layout]}
    check(f"{layout}: every editing control sits in its area", places == AREA[layout], str({k: v for k, v in places.items() if v != AREA[layout][k]}))
    if layout == "B":
        box = page.locator('[data-area="edit-panel"]').bounding_box(); pic = page.locator('[data-area="picture"]').bounding_box()
        check("B: the side panel is right of the picture", box and pic and box["x"] >= pic["x"] + pic["width"] - 1, f"{box} {pic}")
    page.fill("#new-name", "c.salt" + layout); page.select_option("#new-kind", "claim"); page.click("#add-step")
    expect(page.locator("#rules li")).to_have_count(2)
    check(f"{layout}: the new empty claim is named while editing and Keep is disabled", page.locator("#keep").is_disabled())
    page.locator('#detail input[aria-label="the claim"]').fill("salt water boils above 100 C")
    page.locator('#detail input[aria-label="source note (where this comes from)"]').fill("owner, 2026-11-28")
    page.locator("#detail button", has_text="Apply to the working copy").click()
    expect(page.locator("#rules li")).to_have_count(0)
    page.select_option("#conn-from", "c.salt" + layout); page.select_option("#conn-to", "t.water")
    check(f"{layout}: from a claim to a topic only 'about' is offered", page.locator("#conn-role option").all_inner_texts() == ["about"])
    page.fill("#conn-text", "owner"); page.click("#add-conn")
    expect(page.locator("#edit-note")).to_contain_text("Every rule holds")
    page.screenshot(path=os.path.join(SHOTS, f"cp24-{layout}-{theme}-context.png"))
    page.click("#keep")
    expect(page.locator('[data-area="status-bar"]')).to_contain_text("Kept as version")
    check(f"{layout}: the change is kept as a new version", True, page.locator('[data-area="status-bar"]').inner_text())
    check(f"{layout}: after keeping the editing controls are gone", page.locator("#keep").is_hidden() and page.locator("#edit-toggle").is_visible())
    page.locator(f'li[data-graph-id="{WORKFLOW}"]').click()
    expect(page.locator("#edit-toggle")).to_be_enabled()
    page.click("#edit-toggle")
    check(f"{layout}: a workflow graph opens in edit mode with its own kinds of step", page.locator("#new-kind option").all_inner_texts()[:1] == ["data step"] and page.locator("#edit-header").is_hidden())
    page.locator("#step-list li, [data-step-id]").first.click()
    check(f"{layout}: a click on a step opens its form", page.locator("#detail h3").first.inner_text().startswith("Edit step:"))
    page.screenshot(path=os.path.join(SHOTS, f"cp24-{layout}-{theme}-workflow.png"))
    page.click("#discard")
    page.locator('li[data-graph-id="ctx.lookup"]').click()
    page.click("#history-open")
    page.locator('li[data-version="1"]').click()
    expect(page.locator("#restore")).to_be_visible()
    page.click("#restore")
    expect(page.locator('[data-area="status-bar"]')).to_contain_text("restored as version")
    check(f"{layout}: version 1 is restored as a new version", True, page.locator('[data-area="status-bar"]').inner_text())

with sync_playwright() as p:
    browser = p.firefox.launch()
    page = browser.new_page(viewport={"width": 1500, "height": 950})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:%d/" % PORT)
    page.fill("#user", "owner"); page.fill("#password", "secret"); page.press("#password", "Enter")
    page.wait_for_selector("#list li")
    walk(page, "A", "light")
    walk(page, "B", "dark")
    # the switch: layout A to B while editing keeps the working copy
    page.goto("http://127.0.0.1:%d/edit/?layout=A" % PORT)
    page.locator('li[data-graph-id="ctx.other"]').click()
    page.click("#edit-toggle")
    page.fill("#new-name", "p.bob"); page.select_option("#new-kind", "person"); page.click("#add-step")
    page.select_option("#layout-switch", "B")
    check("the switch moves the controls to B and keeps the working copy", page.evaluate("mia.editor.draft().nodes.length") == 3
          and page.evaluate("document.getElementById('detail').closest('[data-area]').dataset.area") == "edit-panel" and "layout=B" in page.url, page.url)
    page.screenshot(path=os.path.join(SHOTS, "cp24-B-light-switched.png"))
    check("no script error in the page", errors == [], str(errors))
    browser.close()
server.shutdown()

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
