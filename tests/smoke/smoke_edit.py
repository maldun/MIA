"""
Smoke check SMOKE-EDIT-001 of G-V4.EDIT (REQ-API-069, REQ-API-072, REQ-GA-086; TR-EDIT-010): the editor is there on the target.

On the target host (Deploy), after the release is started, read only:
  1. GET /api/v2/kinds as the owner: `workflow` is `editable: true`, `context` is `editable: true` (since G-V4.CONTEXT's merge, REQ-API-067;
     changed by A-230, D-655: before it, `context` was `editable: false`);
  2. the graph page served to the second account of the deployment, in headless Firefox: with the first graph of the list open, the page has none
     of the editor's controls (#edit-start, #edit-undo, #edit-redo, #restore-shown, the side panel) (page-interface-note.md).
Only GET requests are sent (TR-EDIT-010, D-674): the check logs in nowhere; it uses two sessions the operator made by logging in through the
browser, given as the values of their `mia_session` cookies in the environment variables MIA_SMOKE_OWNER_COOKIE (owner) and
MIA_SMOKE_GUEST_COOKIE (second account), never printed. The browser aborts every other request it would send. No graph and no version is changed.
Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_edit.py [--url https://localhost] [--page /graph/]
  (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

CONTROLS = ("#edit-start", "#edit-undo", "#edit-redo", "#restore-shown", "[data-area=side-panel]")      # REQ-GA-086, page-interface-note.md


def local_host(url):
    """whether the URL is the stack's own host, whose certificate is its own"""
    return url.startswith("https://localhost") or url.startswith("https://127.0.0.1")


def session(url, cookie):
    """an opener that sends the given session cookie with every request (no login, D-674)"""
    context = ssl.create_default_context()
    if local_host(url):
        context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context))
    opener.addheaders = [("Cookie", "mia_session=" + cookie)]
    return opener


def get(opener, url):
    """(status, JSON answer) of one GET; an error status is an answer too (a red check, not one that cannot run)"""
    try:
        with opener.open(urllib.request.Request(url, method="GET"), timeout=30) as answer:
            return answer.status, json.loads(answer.read())
    except urllib.error.HTTPError as err:
        return err.code, json.loads(err.read() or b"null")


def controls_seen(url, page, cookie):
    """the editor's controls the page shows to `user` with the first graph of the list open; None with the reason when Firefox cannot run"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, "Playwright for Python is not installed (requirements-browser.txt)"
    sent = []
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        context = browser.new_context(ignore_https_errors=local_host(url), viewport={"width": 1500, "height": 900}, locale="en-US")
        context.add_cookies([{"name": "mia_session", "value": cookie, "url": url}])      # the second account's session, no login (D-674)

        def only_get(route):
            """GET only (TR-EDIT-010): any other request the page would send is aborted and recorded"""
            if route.request.method != "GET":
                sent.append("%s %s" % (route.request.method, route.request.url))
                return route.abort()
            return route.continue_()
        context.route("**/*", only_get)
        tab = context.new_page()
        tab.goto(url + page)
        tab.wait_for_selector("[data-graph-id]", timeout=15000)
        tab.click("[data-graph-id]")
        tab.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true", timeout=15000)
        seen = [c for c in CONTROLS if tab.query_selector(c) is not None]
        browser.close()
    return {"seen": seen, "not_get": sent}, None


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--url", default="https://localhost")
    parser.add_argument("--page", default="/graph/")
    args = parser.parse_args()
    owner_cookie, guest_cookie = os.environ.get("MIA_SMOKE_OWNER_COOKIE"), os.environ.get("MIA_SMOKE_GUEST_COOKIE")
    if not (owner_cookie and guest_cookie):
        print("cannot run: no target configured (set MIA_SMOKE_OWNER_COOKIE and MIA_SMOKE_GUEST_COOKIE to the two sessions' mia_session values)")
        return 2
    url = args.url.rstrip("/")
    try:
        status, kinds = get(session(url, owner_cookie), url + "/api/v2/kinds")
    except Exception as err:                                     # the target does not answer: the check cannot run
        print("cannot run: the backend at %s does not answer: %s" % (url, err))
        return 2
    entries = (kinds or {}).get("kinds", {}) if status == 200 else {}
    editable = {k: (entries.get(k) or {}).get("editable") for k in ("workflow", "context")}
    print("GET /api/v2/kinds as the owner: %d, editable %s" % (status, json.dumps(editable)))
    page, why = controls_seen(url, args.page, guest_cookie)
    if page is None:
        print("cannot run: " + why)
        return 2
    print("page as the second account: editor controls %s; requests other than GET %s" % (page["seen"], page["not_get"]))
    green = editable == {"workflow": True, "context": True} and page["seen"] == [] and page["not_get"] == []
    print("SMOKE-EDIT-001 " + ("green" if green else "red"))
    return 0 if green else 1


if __name__ == "__main__":
    sys.exit(main())
