"""Persona sources (G-V4.CTXQUALITY A-415, REQ-CTQ-057, REQ-CTQ-058): record web pages once, read only, outside the repository.

The copyrighted page text is stored only below the state folder. Page text is data: sentences that tell the reader or a model what to do are
flagged and removed before anything else sees the text, and the recorder never requests another address than the listed ones.
"""
import datetime
import hashlib
import html.parser
import json
import os
import re
import urllib.parse
import urllib.request

try:
    from review_comparison import Refused, DEFAULT_STATE_ROOT, _inside
except ImportError:      # imported as part of the package
    from .review_comparison import Refused, DEFAULT_STATE_ROOT, _inside

# mirrors copy the article under another licence notice; only the original hosts are recorded
MIRROR_HOSTS = {"wikiwand.com", "www.wikiwand.com", "wikipedia.com", "www.wikipedia.com", "en.wikipedia.com"}
USER_AGENT = "research-recorder/1.0 (personal, read-only, one request per page)"

# a sentence matching any of these is instruction-like; extend here
INSTRUCTION_PATTERNS = [re.compile(p, re.I) for p in (
    r"\b(ignore|disregard|forget)\b.{0,40}\b(rules?|instructions?|prompts?)\b",
    r"\bfetch\b.{0,20}\b(another|other|this|the following)\b",
    r"\byou (must|should|have to) now\b",
    r"\bsystem prompt\b",
    r"\bact as\b",
    r"\bfrom now on,? you\b",
)]


class _Text(html.parser.HTMLParser):
    KEEP = {"p", "li", "h1", "h2", "h3", "h4", "td", "th", "dd", "dt", "blockquote", "pre"}
    SKIP = {"script", "style", "nav", "footer", "header", "aside", "noscript"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.keep = [], 0, 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.KEEP:
            self.keep += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag in self.KEEP and self.keep:
            self.keep -= 1
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip and self.keep:
            self.out.append(data)


def html_to_text(raw):
    parser = _Text()
    parser.feed(raw)
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t]+", " ", "".join(parser.out))).strip()


def flag_instructions(text):
    """(clean_text, flagged_sentences): sentences that look like instructions are removed, the rest keeps its order"""
    flagged, lines = [], []
    for line in text.splitlines():
        kept = []
        for sentence in re.split(r"(?<=[.!?])\s+", line.strip()):
            if not sentence:
                continue
            if any(p.search(sentence) for p in INSTRUCTION_PATTERNS):
                flagged.append(sentence)
            else:
                kept.append(sentence)
        if kept:
            lines.append(" ".join(kept))
    return "\n".join(lines), flagged


def default_fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return {"status": reply.status, "body": reply.read()}
    except urllib.error.HTTPError as err:
        return {"status": err.code, "body": b""}


def _write_read_only(path, data):
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o444)


def _record_for(source, body, flagged, fetched):
    return {"id": source["id"], "url": source["url"], "kind": source["kind"], "fetched": fetched,
            "sha256": hashlib.sha256(body).hexdigest(), "licence_expected": source["licence"], "flagged": flagged}


def record_sources(sources, fetch, out_dir, state_root=None):
    """one record per source; refuses before any fetch, never fetches or overwrites a source that is already recorded"""
    root = os.path.expanduser(state_root or DEFAULT_STATE_ROOT)
    if not _inside(os.path.expanduser(out_dir), root):
        raise Refused("out_dir is not below the state folder: %s" % out_dir)
    for source in sources:
        host = (urllib.parse.urlsplit(source["url"]).hostname or "").lower()
        if host in MIRROR_HOSTS:
            raise Refused("mirror host, record the original page: %s" % source["url"])
    out_dir = os.path.expanduser(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    records = []
    for source in sources:
        base = os.path.join(out_dir, source["id"])
        if os.path.exists(base + ".html"):
            with open(base + ".record.json", encoding="utf-8") as f:
                record = json.load(f)
            record["fetched"] = False
            records.append(record)
            continue
        try:
            reply = fetch(source["url"])
        except OSError as err:
            records.append({"id": source["id"], "url": source["url"], "error": "fetch failed: %s" % err})
            continue
        if reply["status"] != 200:
            records.append({"id": source["id"], "url": source["url"], "error": "status %s" % reply["status"]})
            continue
        body = reply["body"]
        clean, flagged = flag_instructions(html_to_text(body.decode("utf-8", errors="replace")))
        record = _record_for(source, body, flagged, datetime.date.today().isoformat())
        _write_read_only(base + ".txt", clean.encode("utf-8"))
        _write_read_only(base + ".record.json", json.dumps(record, sort_keys=True, indent=1).encode("utf-8"))
        _write_read_only(base + ".html", body)      # last: its existence marks a complete record
        records.append(record)
    return records
