"""Known flaws in what MIA delivers (G-V4.DEPS, FR-142): asks the public OSV service about every delivered third-party part.

The parts are read from the lock, the image's pip in deploy/Containerfile and the two records of the vendored web libraries, with the
libraries built into them. Only name, version and ecosystem of each part are sent. It runs when a person runs it, never by itself:
    python tools/flaw_check.py [--json] [--root DIR] [--service URL]
Exit 1: a flaw was found; else 2: a part was not checked or a list cannot be read; else 0. Standard library only.
"""
import argparse
import dataclasses
import http.client
import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable

SERVICE = "https://api.osv.dev"
LOCK = "requirements.lock"
CONTAINERFILE = "deploy/Containerfile"
# MIA's own core, named by one commit of its repository (D-1037): in no advisory database; what it needs are lock entries of their own
CORE_PIN = re.compile(r"mia-kokoro @ https://github\.com/maldun/MIA-Kokoro/archive/[0-9a-f]{40}\.tar\.gz(\s|$)")
CHAT_RECORD = "templates/static/vendor/VENDOR.md"
GRAPH_RECORD = "graph_app/vendor/README.md"
TIMEOUT_S = 30
MAX_REPLY_BYTES = 10_000_000      # a reply of the service is some kilobytes; this stops an endless one
MAX_PAGES = 20
GIVE_UP_AFTER = 3                 # failures in a row: the service is down, and a time-out for every part would take half an hour
WORD = re.compile(r"[A-Za-z0-9._:+!-]{1,100}")      # ids and versions of the service go to the terminal
PRE_RELEASE = ("-", "a", "b", "rc", "dev", "alpha", "beta", "pre")
NEVER_CHECKED = (
    ("parts built into vis-network", "its record names none of them"),
    ("Godot engine in the character page", "comes with the character's web export; no list names it"),
    ("native libraries inside Python packages (such as OpenSSL, libpq, libldap, Kerberos, PCRE, libxml2, libxslt, espeak-ng, libsndfile, OpenBLAS)",
     "built into the packages' wheels; no list names their versions"),
    ("Python interpreter", "comes with the base image; this check does not cover it"),
    ("operating system packages of the images", "come with the base images; this check does not cover them"),
)


class ListError(Exception):
    """a list of delivered parts is missing or cannot be read; the message names the file"""


class ReplyError(ValueError):
    """the service answered in a shape that cannot be read"""


@dataclasses.dataclass
class Part:
    """one delivered part and what the check found out about it"""

    ecosystem: str
    name: str
    version: str
    status: str = "not_checked"      # clean | flawed | not_checked
    flaws: list = dataclasses.field(default_factory=list)
    reason: str = ""


def read(root: str, path: str) -> str:
    """the text of a list; ListError when it cannot be read"""
    try:
        with open(os.path.join(root, path), encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError) as err:
        raise ListError(f"{path} cannot be read: {err.__class__.__name__}") from err


def table_rows(text: str, first_column: str) -> list:
    """the rows of the Markdown tables whose first column is `first_column`, as dicts"""
    rows, header = [], None
    for line in text.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
        elif header[0] == first_column and set(cells[0]) - set("-: "):
            rows.append(dict(zip(header, cells)))
    return rows


def web_part(row: dict, path: str) -> Part:
    """the npm part of a record's row: the name up to a comma, the version up to a space"""
    name = row.get("Library", "").split(",")[0].strip().lower()
    version = (row.get("Version", "").split() or [""])[0]
    if not name or not WORD.fullmatch(version):
        raise ListError(f"{path}: a row without library or version: {name or row}")
    return Part("npm", name, version)


def locked(root: str) -> list:
    """the packages of the lock"""
    parts = []
    for line in read(root, LOCK).splitlines():
        if not line or line[0] in " \t#" or CORE_PIN.match(line):
            continue
        entry = re.match(r"([A-Za-z0-9._-]+)(?:\[[^\]]*\])?==([^\s;\\]+)", line)
        if not entry:
            raise ListError(f"{LOCK}: not an exact entry: {line[:60]}")
        parts.append(Part("PyPI", entry[1].lower(), entry[2]))
    if not parts:
        raise ListError(f"{LOCK} names no package")
    return parts


def image_pip(root: str) -> list:
    """the pip the release image installs"""
    found = re.search(r"\bpip==([\d.]+)", read(root, CONTAINERFILE))
    if not found:
        raise ListError(f"{CONTAINERFILE} names no pip==VERSION")
    return [Part("PyPI", "pip", found[1])]


def chat_vendored(root: str) -> list:
    """the web libraries of the chat page and what is built into them; every file has to say what it holds, `none` included"""
    text = read(root, CHAT_RECORD)
    libraries, built = table_rows(text, "Library"), table_rows(text, "File")
    if not libraries:
        raise ListError(f"{CHAT_RECORD} names no library")
    silent = {r.get("File here", "") for r in libraries} - {r["File"] for r in built}
    if silent:
        raise ListError(f"{CHAT_RECORD}: no row of built-in parts for {', '.join(sorted(silent))}")
    return [web_part(r, CHAT_RECORD) for r in libraries + [r for r in built if r.get("Library") != "none"]]


def graph_vendored(root: str) -> list:
    """the web library of the graph page"""
    rows = table_rows(read(root, GRAPH_RECORD), "File")
    if not rows:
        raise ListError(f"{GRAPH_RECORD} names no library")
    return [web_part(r, GRAPH_RECORD) for r in rows]


def delivered(root: str) -> list:
    """every delivered third-party part of the tree (REQ-DEPS-014)"""
    return locked(root) + image_pip(root) + chat_vendored(root) + graph_vendored(root)


def sender(service: str) -> Callable:
    """the function that asks the service about one query"""
    if not service.startswith(("https://", "http://")):
        raise ValueError(f"not a web address: {service}")

    def send(query: dict) -> object:
        request = urllib.request.Request(service.rstrip("/") + "/v1/query", json.dumps(query).encode(),
                                         {"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as reply:      # http or https only, checked above
            return json.loads(reply.read(MAX_REPLY_BYTES))

    return send


def word(value: object) -> str:
    """an id or a version of a reply"""
    if not isinstance(value, str) or not WORD.fullmatch(value):
        raise ReplyError("an id or version that cannot be read")
    return value


def records(part: Part, send: Callable) -> list:
    """every record the service holds about the part, over all pages"""
    query = {"package": {"name": part.name, "ecosystem": part.ecosystem}, "version": part.version}
    found, token = [], None
    for _ in range(MAX_PAGES):
        reply = send({**query, "page_token": token} if token else query)
        if not isinstance(reply, dict) or set(reply) - {"vulns", "next_page_token"} or not isinstance(reply.get("vulns", []), list):
            raise ReplyError("not the shape of a reply")
        found += reply.get("vulns", [])
        token = reply.get("next_page_token")
        if not token:
            return found
    raise ReplyError(f"more than {MAX_PAGES} pages")


def version_key(version: str) -> tuple:
    """orders versions: release numbers without trailing zeros, then pre-release < release < post-release"""
    numbers, rest = re.match(r"v?([\d.]*)(.*)", version).groups()
    release = [int(n) for n in numbers.split(".") if n]
    while release and not release[-1]:
        release.pop()
    rest = rest.lstrip(".")
    rank = 0 if not rest else -1 if rest.startswith(PRE_RELEASE) else 1
    return tuple(release), rank, rest


def same_name(one: str, other: str) -> bool:
    """package names compare without case and with -, _ and . alike (PEP 503)"""
    return re.sub(r"[-_.]+", "-", one).lower() == re.sub(r"[-_.]+", "-", other).lower()


def fix_of(record: dict, part: Part) -> str | None:
    """the lowest fixed version of the record above the part's version"""
    events = [event for affected in record.get("affected", [])
              if same_name(affected.get("package", {}).get("name", ""), part.name)
              for span in affected.get("ranges", []) if span.get("type") != "GIT"
              for event in span.get("events", [])]
    above = [word(e["fixed"]) for e in events if "fixed" in e]
    above = [v for v in above if version_key(v) > version_key(part.version)]
    return min(above, key=version_key) if above else None


def merged(found: list, part: Part) -> list:
    """one entry per flaw with all its ids: records that share an id or an alias are one flaw (REQ-DEPS-018)"""
    flaws: list = []
    for record in found:
        if record.get("withdrawn"):
            continue
        ids = {word(record.get("id"))} | {word(a) for a in record.get("aliases", [])}
        fixes = {fix_of(record, part)} - {None}
        for other in [f for f in flaws if f["ids"] & ids]:
            ids |= other["ids"]
            fixes |= other["fixes"]
            flaws.remove(other)
        flaws.append({"ids": ids, "fixes": fixes})
    return [{"ids": sorted(f["ids"]), "fixed": max(f["fixes"], key=version_key) if f["fixes"] else None} for f in flaws]


def check(parts: list, send: Callable) -> list:
    """sets status and flaws of every part; a part the service did not answer for stays not_checked (REQ-DEPS-019)"""
    failures = 0
    for part in parts:
        if failures >= GIVE_UP_AFTER:
            part.reason = f"not asked: the service failed {GIVE_UP_AFTER} times in a row"
            continue
        try:
            part.flaws = merged(records(part, send), part)
        except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError) as err:
            part.reason = f"no readable answer of the service ({err.__class__.__name__})"
            failures += 1
            continue
        part.status = "flawed" if part.flaws else "clean"
        failures = 0
    return parts


def report(parts: list) -> dict:
    """what --json prints"""
    unchecked = [{"name": f"{p.name} {p.version}", "reason": p.reason} for p in parts if p.status == "not_checked"]
    unchecked += [{"name": name, "reason": reason} for name, reason in NEVER_CHECKED]
    return {"parts": [{k: v for k, v in dataclasses.asdict(p).items() if k != "reason"} for p in parts], "not_checked": unchecked}


def text_report(parts: list) -> str:
    """the report for a person: the clean parts, what was not checked, then the flaws"""
    lines = [f"clean        {p.ecosystem} {p.name} {p.version}" for p in parts if p.status == "clean"]
    lines += [f"not checked  {e['name']}: {e['reason']}" for e in report(parts)["not_checked"]]
    for part in parts:
        for flaw in part.flaws:
            fixed = f"fixed in {flaw['fixed']}" if flaw["fixed"] else "no fixed version"
            lines.append(f"FLAW         {part.ecosystem} {part.name} {part.version}: {', '.join(flaw['ids'])}; {fixed}")
    count = {status: sum(p.status == status for p in parts) for status in ("flawed", "not_checked")}
    lines.append(f"{len(parts)} parts, {count['flawed']} with a flaw, {count['not_checked']} not checked")
    return "\n".join(lines)


def exit_status(parts: list) -> int:
    """REQ-DEPS-021"""
    statuses = {p.status for p in parts}
    return 1 if "flawed" in statuses else 2 if "not_checked" in statuses else 0


def main(argv: list | None = None) -> int:
    """reads the lists, asks the service, prints the report; returns the exit status"""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))), help="the tree whose parts are checked")
    parser.add_argument("--service", default=SERVICE, help="address of the OSV service")
    parser.add_argument("--json", action="store_true", help="one JSON object instead of the text report")
    args = parser.parse_args(argv)
    try:
        parts, send = delivered(args.root), sender(args.service)
    except (ListError, ValueError) as err:
        print(f"nothing checked: {err}", file=sys.stderr)
        return 2
    check(parts, send)
    print(json.dumps(report(parts)) if args.json else text_report(parts))
    return exit_status(parts)


if __name__ == "__main__":
    sys.exit(main())
