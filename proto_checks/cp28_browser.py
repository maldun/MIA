"""PROTOTYPE round 06 CP28/CP29 browser walk (not a protected test): the owner's path of AC-1 in the real page, headless Firefox (Playwright, D-430 (4)).
A throw-away store and account; the prototype backend on 127.0.0.1:8861. Screenshots go to the round's folder.
Run: <venv python> proto_checks/cp28_browser.py"""
import os, sys, tempfile, threading
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [REPO]
os.chdir(REPO)
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright, expect
import accounts, graph_context_proto as gc, graph_proto_app
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp26_check_fixtures import lookup, other

results = []
def check(name, ok, note=""):
    results.append((name, bool(ok), note)); print(("PASS " if ok else "FAIL ") + name + (" - " + note if note else ""))

PORT = 8861
SHOTS = os.path.join(REPO, "specs/mia/goals/G-V4/prototype/rounds/06")
tmp = tempfile.mkdtemp()
be = FileBackend(os.path.join(tmp, "s"))
model = gc.ContextGraphModel(Storage(be), author="cp28")
assert model.save_graph(lookup()).saved and model.save_graph(other()).saved
acc = Storage(FileBackend(os.path.join(tmp, "a")))
accounts.create(acc, "owner", "secret", "cp28")
server = make_server("127.0.0.1", PORT, graph_proto_app.create_app(be, acc, port=PORT), threaded=True)
threading.Thread(target=server.serve_forever, daemon=True).start()

def options(page, sel):
    return page.locator(sel + " option").all_inner_texts()

with sync_playwright() as p:
    browser = p.firefox.launch()
    page = browser.new_page(viewport={"width": 1400, "height": 900})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto("http://127.0.0.1:%d/" % PORT)
    page.fill("#user", "owner"); page.fill("#password", "secret"); page.press("#password", "Enter")
    page.locator("#list li", has_text="ctx.lookup").click()
    expect(page.locator("#edit-toggle")).to_be_visible()
    page.click("#edit-toggle")
    check("Edit opens for a context graph; the kinds of step are its categories", options(page, "#new-kind") == ["claim", "source", "topic"], str(options(page, "#new-kind")))
    check("the connection asks a relation and a source note", page.locator("#conn-role-label").inner_text() == "relation" and page.locator("#conn-text-wrap").is_visible())
    page.fill("#new-name", "c.salt"); page.select_option("#new-kind", "claim"); page.click("#add-step")
    expect(page.locator("#rules li")).to_have_count(2)
    rules = page.locator("#rules li").all_inner_texts()
    check("a new empty claim is named while editing: its fields and its source note", rules[0].startswith("category:") and rules[1].startswith("source_note:"), str(rules))
    check("Keep is disabled while a rule is broken", page.locator("#keep").is_disabled())
    page.locator("#steps li", has_text="c.salt").click()
    page.fill('#detail input[aria-label="the claim"]', "salt water boils above 100 C")
    page.fill('#detail input[aria-label="source note (where this comes from)"]', "owner, 2026-11-28")
    page.locator("#detail button", has_text="Apply to the working copy").click()
    expect(page.locator("#rules li")).to_have_count(0)
    check("after the form is filled every rule holds", "Every rule holds" in page.locator("#edit-note").inner_text(), page.locator("#edit-note").inner_text())
    page.select_option("#conn-from", "t.water"); page.select_option("#conn-to", "c.salt")
    check("no relation joins a topic to a claim: nothing offered, Add connection disabled", options(page, "#conn-role") == [] and page.locator("#add-conn").is_disabled())
    page.select_option("#conn-from", "c.salt"); page.select_option("#conn-to", "t.water")
    check("from a claim to a topic only 'about' is offered", options(page, "#conn-role") == ["about"], str(options(page, "#conn-role")))
    page.fill("#conn-text", "owner"); page.click("#add-conn")
    expect(page.locator("#edit-note")).to_contain_text("Every rule holds")
    page.screenshot(path=os.path.join(SHOTS, "cp28-editing.png"))
    page.click("#keep")
    expect(page.locator("#status")).to_contain_text("Kept as version 2")
    check("the change is kept as version 2", True, page.locator("#status").inner_text())
    kept = model.read_graph("ctx.lookup")
    check("version 2 holds the claim with its source note and the 'about' connection",
          any(n["id"] == "c.salt" and n["data"].get("source") for n in kept["nodes"]) and any(e["from"] == "c.salt" and e["data"].get("relation") == "about" for e in kept["edges"]))

    # CP29: the header editor and the copy of a category from another graph
    page.click("#edit-toggle")
    check("the header editor is offered for a context graph", page.locator("#edit-header").is_visible())
    page.click("#edit-header")
    page.select_option('#detail select[aria-label="copy from graph"]', "ctx.other")
    page.fill('#detail input[aria-label="categories to copy, separated by commas"]', "person")
    page.fill('#detail input[aria-label="relations to copy, separated by commas"]', "knows_about")
    page.locator("#detail button", has_text="Copy into the working copy").click()
    expect(page.locator("#new-kind option", has_text="person")).to_have_count(1)
    check("a copied category is offered as a kind of step at once", "person" in options(page, "#new-kind"), str(options(page, "#new-kind")))
    page.screenshot(path=os.path.join(SHOTS, "cp29-header.png"))
    page.click("#keep")
    expect(page.locator("#status")).to_contain_text("Kept as version 3")
    check("finding: a copy of categories alone is kept as a version with no recorded change", "0 recorded change" in page.locator("#status").inner_text(), page.locator("#status").inner_text())

    # restore version 1
    page.locator("#history li", has_text="version 1 ").click()
    expect(page.locator("#restore")).to_be_visible()
    page.click("#restore")
    expect(page.locator("#status")).to_contain_text("restored as version 4")
    check("version 1 is restored as version 4, with its categories", gc.extras(model.read_graph("ctx.lookup")) == gc.extras(lookup()), page.locator("#status").inner_text())
    check("no script error in the page", errors == [], str(errors))
    browser.close()
server.shutdown()

failed = [r for r in results if not r[1]]
print(f"\n{len(results)} checks, {len(failed)} failed")
sys.exit(1 if failed else 0)
