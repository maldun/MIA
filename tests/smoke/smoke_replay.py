"""
Smoke check SMOKE-REPLAY-001 of G-V4.REPLAY (REQ-GA-104, measured, no bound; TR-REPLAY-012, D-712): how long showing and playing a record takes on
the target.

On the owner's host (Deploy), after the release is started, read only, on the live store:
  1. GET /api/v2/graphs and /versions as the owner: the graph with the most kept versions (two or more, else "cannot run");
  2. in headless Firefox, five times (the page loaded again each time): the graph opened, its history opened, its last version's record shown,
     then the whole span from its first version to its last started and played forward to the end; the time from the click on the graph to the
     last step is measured;
  3. the median and the spread (max - min) of the five times printed as one line for the deployment record. Nothing is judged.
Only GET requests are sent (TR-REPLAY-012, D-674): the check logs in nowhere; it uses the session the operator made by logging in through the
browser, given as the value of its `mia_session` cookie in MIA_SMOKE_OWNER_COOKIE, never printed. The browser aborts every other request.
It reads the hooks of specs/mia/goals/G-V4.REPLAY/page-interface-note.md (window.graphReplayTest.state(), the replay part's controls).
Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_replay.py [--url https://localhost] [--page /graph/] [--runs 5]
  (exit 0 = measured, 1 = red (a request other than GET, or the playback did not reach its end), 2 = cannot run)
"""
import argparse
import json
import os
import ssl
import statistics
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

RUNS = 5
STEP_MS = 30000


def local_host(url):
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
    with opener.open(urllib.request.Request(url, method="GET"), timeout=30) as answer:
        return json.loads(answer.read())


def longest_history(opener, url):
    """(graph ID, number of versions) of the graph with the most kept versions; ties by ID"""
    best = None
    for g in get(opener, url + "/api/v2/graphs"):
        n = len(get(opener, url + "/api/v2/graphs/%s/versions" % urllib.parse.quote(g["id"], safe="")))
        if best is None or n > best[1]:
            best = (g["id"], n)
    return best


def measure(url, page, cookie, graph_id, last, runs):
    """the seconds of each run, the requests other than GET, and a problem text or None"""
    from playwright.sync_api import sync_playwright
    sent, times = [], []
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        context = browser.new_context(ignore_https_errors=local_host(url), viewport={"width": 1280, "height": 800}, locale="en-US")
        context.add_cookies([{"name": "mia_session", "value": cookie, "url": url}])

        def only_get(route):
            """GET only (TR-REPLAY-012): any other request is aborted and recorded"""
            if route.request.method != "GET":
                sent.append("%s %s" % (route.request.method, route.request.url))
                return route.abort()
            return route.continue_()
        context.route("**/*", only_get)
        tab = context.new_page()
        tab.set_default_timeout(STEP_MS)
        for _ in range(runs):
            tab.goto(url + page)
            tab.wait_for_selector("[data-graph-id]")
            started = time.monotonic()
            tab.evaluate("id => [...document.querySelectorAll('[data-graph-id]')].find(e => e.dataset.graphId === id).click()", graph_id)
            tab.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true")
            tab.click("#history-open")
            tab.wait_for_selector('[data-replay] [data-record-head="%d"]' % last)
            tab.select_option("[data-replay] select[data-replay-from]", "1")
            tab.select_option("[data-replay] select[data-replay-to]", str(last))
            tab.click("[data-replay] #replay-start")
            tab.wait_for_function("() => window.graphReplayTest && window.graphReplayTest.state().mode === 'playback'")
            steps = tab.evaluate("() => window.graphReplayTest.state().steps.length")
            for n in range(1, steps + 1):
                tab.click("[data-replay] #replay-forward")
                tab.wait_for_function("n => window.graphReplayTest.state().step === n", arg=n)
            times.append(time.monotonic() - started)
        browser.close()
    return times, sent


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--url", default="https://localhost")
    parser.add_argument("--page", default="/graph/")
    parser.add_argument("--runs", type=int, default=RUNS)
    args = parser.parse_args()
    cookie = os.environ.get("MIA_SMOKE_OWNER_COOKIE")
    if not cookie:
        print("cannot run: no target configured (set MIA_SMOKE_OWNER_COOKIE to the owner's mia_session value)")
        return 2
    url = args.url.rstrip("/")
    try:
        best = longest_history(session(url, cookie), url)
    except Exception as err:
        print("cannot run: the backend at %s does not answer: %s" % (url, err))
        return 2
    if best is None or best[1] < 2:
        print("cannot run: the store has no graph of two or more versions")
        return 2
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("cannot run: Playwright for Python is not installed (requirements-browser.txt)")
        return 2
    graph_id, last = best
    try:
        times, sent = measure(url, args.page, cookie, graph_id, last, args.runs)
    except Exception as err:          # a hook missing or a step not reached: the page does not do what the check measures
        print("SMOKE-REPLAY-001 red: %s" % str(err).splitlines()[0])
        return 1
    print("SMOKE-REPLAY-001 graph %s, versions 1 to %d, %d runs: median %.2f s, spread %.2f s; requests other than GET %s"
          % (graph_id, last, len(times), statistics.median(times), max(times) - min(times), sent))
    return 1 if sent else 0


if __name__ == "__main__":
    sys.exit(main())
