#!/usr/bin/env python3
"""
Build a context graph from files and folders through the build route of the web app (G-V4.BUILDER, REQ-CGB-039 to 043; IF-106, IF-107).

  python3 tools/build_context.py FILE_OR_FOLDER... --graph ID [--model light|full] [--url URL]

Login as the owner: MIA_USER and MIA_PASSWORD, else asked (user name, then password; the password is not shown on a terminal and read from
stdin when stdin is not one). The address is the web app's http port on this machine (MIA_PORT, 8585) unless --url is given.
Exit code 0: every file built; 1: a file was skipped, refused or failed; 2: the login failed (nothing posted). Standard library only.
"""
import argparse
import getpass
import http.cookiejar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

FORMATS = (".txt", ".md", ".pdf")
POLL_SECONDS = 1.0


def expand(paths):
    """(path, known format) for every file named, a folder giving all its files and those of its sub folders in name order (REQ-CGB-039)."""
    out = []
    for path in paths:
        if os.path.isdir(path):
            found = sorted(os.path.join(root, f) for root, _, files in os.walk(path) for f in files)
        else:
            found = [path]
        out += [(p, p.lower().endswith(FORMATS)) for p in found]
    return out


def format_result(name, result):
    """The lines printed for one finished build: the warning first, then the counts (REQ-CGB-041)."""
    lines = [name + ":"]
    if result["flag"]["found"]:
        lines.append("  WARNING instruction-like text:")
        lines += ["    " + p for p in result["flag"]["passages"]]
    reasons = {}
    for r in result["refused"]:
        reasons[r["reason"]] = reasons.get(r["reason"], 0) + 1
    why = " (%s)" % ", ".join("%s %d" % (k, reasons[k]) for k in sorted(reasons)) if reasons else ""
    limit = (result["limit"] or {}).get("which", "none")
    lines.append("  saved %d, refused %d%s, limit: %s" % (len(result["proposals"]), len(result["refused"]), why, limit))
    return lines


class Refused(Exception):
    """The server said no (a code of IF-106) or the run failed."""


class Session:
    def __init__(self, url):
        self.url = url.rstrip("/")
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(self, path, data=None, content_type=None):
        parts = urllib.parse.urlsplit(self.url)
        headers = {"Origin": "%s://%s" % (parts.scheme, parts.netloc)}      # the route refuses a write without an allowed Origin (403 bad_origin); the address is the web app's own
        if content_type:
            headers["Content-Type"] = content_type
        req = urllib.request.Request(self.url + path, data=data, headers=headers)
        try:
            with self.opener.open(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            try:
                code = json.load(e).get("error")
            except ValueError:
                code = None
            raise Refused(code or "http_%d" % e.code)
        except urllib.error.URLError as e:
            raise Refused("unreachable (%s)" % e.reason)

    def login(self, user, password):
        self.call("/api/login", json.dumps({"user": user, "password": password}).encode(), "application/json")

    def build(self, path, graph, model):
        """Post one file, wait for the run to end, return the IF-107 record (REQ-CGB-040)."""
        boundary = uuid.uuid4().hex
        with open(path, "rb") as f:
            content = f.read()
        fields = [("graph", None, graph.encode()), ("model", None, model.encode()), ("file", os.path.basename(path), content)]
        body = b""
        for name, filename, value in fields:
            disposition = 'form-data; name="%s"' % name + ('; filename="%s"' % filename if filename else "")
            body += ("--%s\r\nContent-Disposition: %s\r\n\r\n" % (boundary, disposition)).encode() + value + b"\r\n"
        body += ("--%s--\r\n" % boundary).encode()
        run = self.call("/api/builder/runs", body, "multipart/form-data; boundary=" + boundary)["run"]
        while True:
            state = self.call("/api/builder/runs/" + run)
            if state["state"] == "done":
                return state["result"]
            if state["state"] == "failed":
                raise Refused("failed")
            time.sleep(POLL_SECONDS)


def credentials():
    user, password = os.environ.get("MIA_USER"), os.environ.get("MIA_PASSWORD")
    if user and password:
        return user, password
    if sys.stdin.isatty():
        return user or input("User: "), password or getpass.getpass("Password: ")
    return user or sys.stdin.readline().strip(), password or sys.stdin.readline().strip()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build a context graph from files and folders.")
    ap.add_argument("paths", nargs="+", metavar="FILE_OR_FOLDER")
    ap.add_argument("--graph", required=True)
    ap.add_argument("--model", choices=("light", "full"), default="light")
    ap.add_argument("--url", default="http://127.0.0.1:%s" % os.environ.get("MIA_PORT", "8585"))
    args = ap.parse_args(argv)
    session = Session(args.url)
    user, password = credentials()
    try:
        session.login(user, password)
    except Refused as e:
        # the password is not part of the message: only the server's code
        print("login failed: %s" % e, file=sys.stderr)
        return 2
    code = 0
    for path, known in expand(args.paths):
        name = os.path.basename(path)
        if not known:
            print("%s: skipped (unknown format)" % name)
            code = 1
            continue
        try:
            print("\n".join(format_result(name, session.build(path, args.graph, args.model))))
        except Refused as e:
            print("%s: refused %s" % (name, e))
            code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())
