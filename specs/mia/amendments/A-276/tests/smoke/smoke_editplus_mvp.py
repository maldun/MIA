"""
Smoke check SMOKE-EDITPLUS-002 of G-V4.EDITPLUS (REQ-OPR-013; TR-EDITPLUS-009): the living MVP writes only its own data. Staged by amendment A-270.

On the owner's host, right after a refresh of the living MVP by deploy/deploy-current.sh (`mia-live`, D-750 to D-755):
  1. the checksum of the release's data folder (volume --source-volume, mounted read-only in a throw-away container of --image): sha256 of
     every file's path and sha256, sorted (deploy-current.sh computes none, see the A-270 note);
  2. GET /api/v2/store as the owner: `shown` is `live`;
  3. in headless Firefox as the owner: cp2.multi opened, Edit, var.in's value changed to "smoke-editplus" in the side panel, Keep; then
     "Save arrangement" (three requests, nothing else: the save of the kept version, the places saved right after the Keep, REQ-GA-143, and the
     button's save of the arrangement);
  4. the checksum again, and the number of cp2.multi's versions in the living MVP's volume (--live-volume, read-only).
Green when the store answer says live, the three writes answered, the release's checksum is unchanged and the living MVP's volume holds one more
version of cp2.multi. The owner's session is given as the value of its `mia_session` cookie in MIA_SMOKE_OWNER_COOKIE (never printed, no login,
D-674); without it the check cannot run. Protected: change only through a plan amendment. Run:
  python tests/smoke/smoke_editplus_mvp.py --image <MIA image> --live-volume <volume of mia-live> [--url https://localhost:8687]
         [--source-volume mia_mia-data] [--store-dir data/db]          (exit 0 = green, 1 = red, 2 = cannot run)
"""
import argparse
import json
import os
import ssl
import subprocess
import sys
import urllib.error
import urllib.request

CHECKSUM = ("cd /d && find . -type f -print0 | sort -z | xargs -0 -r sha256sum | sha256sum | cut -d' ' -f1")
VERSIONS = ("python -c \"import sys; from MIA.storage_files import FileBackend; "
            "print(len(FileBackend('/opt/mia/MIA/' + sys.argv[1]).versions('graphs', 'cp2.multi')))\" %s")


def podman(*args):
    return subprocess.run(["podman", *args], capture_output=True, text=True, timeout=300)


def in_volume(image, volume, mount, command):
    """the output of `command` in a throw-away container of `image` with `volume` mounted read-only at `mount`, no network"""
    done = podman("run", "--rm", "--pull=never", "--network", "none", "--user", "0", "-v", "%s:%s:ro" % (volume, mount), "--entrypoint", "sh",
                  image, "-c", command)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip()[:200])
    return done.stdout.strip()


def local_host(url):
    """whether the URL is the stack's own host, whose https front has a certificate of its own local CA (as smoke_edit.py and smoke_replay.py)"""
    return url.startswith("https://localhost") or url.startswith("https://127.0.0.1")


def store_answer(url, cookie):
    request = urllib.request.Request(url + "/api/v2/store", headers={"Cookie": "mia_session=" + cookie})
    try:
        with urllib.request.urlopen(request, timeout=30, context=ssl._create_unverified_context() if local_host(url) else None) as answer:
            return answer.status, json.loads(answer.read())
    except urllib.error.HTTPError as err:
        return err.code, None


def two_writes(url, cookie):
    """Keep of one changed value of cp2.multi and one "Save arrangement" through the page; [(method, path, status)] of every write it sent"""
    from playwright.sync_api import sync_playwright
    writes = []
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        context = browser.new_context(ignore_https_errors=local_host(url), viewport={"width": 1500, "height": 900}, locale="en-US")
        context.add_cookies([{"name": "mia_session", "value": cookie, "url": url}])
        tab = context.new_page()
        tab.on("response", lambda r: writes.append((r.request.method, r.url.split(url, 1)[-1], r.status))
               if r.request.method != "GET" and not r.url.split("?")[0].endswith("/check") else None)
        tab.goto(url + "/graph/")
        tab.click('[data-graph-id="cp2.multi"]')
        tab.wait_for_function("() => window.graphViewTest && window.graphViewTest.settled === true", timeout=15000)
        tab.click("#edit-start")
        tab.click('[data-step-id="var.in"]')
        field = tab.locator('[data-form-field="value"]')
        field.fill('"smoke-editplus"')
        field.dispatch_event("change")
        tab.click("#edit-keep")
        tab.wait_for_selector("[data-area=side-panel]", state="detached", timeout=15000)
        tab.click("[data-area=actions-row] #arrangement-save")
        tab.wait_for_function("() => (document.querySelector('[data-status-band]') || {textContent: ''}).textContent.includes('Arrangement saved')",
                              timeout=15000)
        browser.close()
    return writes


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--url", default="https://localhost:8687", help="the https front of the living MVP: it serves the editor page at /graph/ and passes the API on")
    parser.add_argument("--image", required=True, help="a MIA image on this host (never pulled), used read-only for the checksum and the count")
    parser.add_argument("--live-volume", required=True, help="the data volume of the living MVP (its deployment record names it)")
    parser.add_argument("--source-volume", default="mia_mia-data", help="the release's data volume (D-754), mounted read-only")
    parser.add_argument("--store-dir", default="data/db", help="the store folder inside MIA's folder of the living MVP")
    args = parser.parse_args()
    cookie = os.environ.get("MIA_SMOKE_OWNER_COOKIE")
    if not cookie:
        print("cannot run: set MIA_SMOKE_OWNER_COOKIE to the owner's mia_session value of the living MVP (TR-EDITPLUS-009)")
        return 2
    url = args.url.rstrip("/")
    try:
        import playwright  # noqa: F401
    except ImportError:
        print("cannot run: Playwright for Python is not installed (requirements-browser.txt)")
        return 2
    try:
        before = in_volume(args.image, args.source_volume, "/d", CHECKSUM)
        versions_before = int(in_volume(args.image, args.live_volume, "/opt/mia/MIA/data", VERSIONS % args.store_dir))
        status, store = store_answer(url, cookie)
    except Exception as err:                     # podman, the image, a volume or the living MVP is missing: the check cannot run
        print("cannot run: %s" % err)
        return 2
    results = [("GET /api/v2/store answers shown live", status == 200 and (store or {}).get("shown") == "live")]
    try:
        writes = two_writes(url, cookie)
    except Exception as err:                     # a missing control is red, with its reason
        writes = []
        results.append(("the page made the two writes: %s: %s" % (type(err).__name__, str(err)[:160]), False))
    kinds = [(m, p.split("?")[0]) for m, p, s in writes if s == 200]
    results.append(("exactly the Keep, the places saved after it (REQ-GA-143) and the button's arrangement save were sent and answered",
                    kinds == [("PUT", "/api/v2/graphs/cp2.multi"), ("PUT", "/api/v2/graphs/cp2.multi/arrangement"),
                              ("PUT", "/api/v2/graphs/cp2.multi/arrangement")]))
    after = in_volume(args.image, args.source_volume, "/d", CHECKSUM)
    versions_after = int(in_volume(args.image, args.live_volume, "/opt/mia/MIA/data", VERSIONS % args.store_dir))
    results.append(("the release's data folder has the same checksum as before", before == after))
    results.append(("the living MVP's volume holds the new version of cp2.multi", versions_after == versions_before + 1))
    for name, ok in results:
        print("%s  %s" % ("PASS" if ok else "FAIL", name))
    green = all(ok for _, ok in results)
    print("SMOKE-EDITPLUS-002 " + ("green" if green else "red"))
    return 0 if green else 1


if __name__ == "__main__":
    sys.exit(main())
