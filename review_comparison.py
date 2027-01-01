"""Review comparison, part 1 (G-V4.CTXQUALITY S1, N-4.3): the frozen corpus and the gold findings.

A corpus holds copyrighted texts, so it is stored only below the state folder, never in the repository.
The gold review is left out of it: comparing a review with its own source would be circular (HR-008).
"""
import hashlib
import json
import os

DEFAULT_STATE_ROOT = "~/.local/state/mia-live"


class Refused(ValueError):
    """every refusal; the reason is in the text"""


def _inside(path, root):
    # realpath first: `..` and symlinks must not lead out of the state folder
    path, root = os.path.realpath(path), os.path.realpath(root)
    return path != root and os.path.commonpath([path, root]) == root


def _doi(value):
    return (value or "").strip().lower() or None


def record_corpus(search, gold, dest, state_root=None):
    """run `search()` once, store the works without the gold review at `dest`; returns {"path", "digest", "left_out"}"""
    root = os.path.expanduser(state_root or DEFAULT_STATE_ROOT)
    if not _inside(dest, root):
        raise Refused("a corpus is stored only below the state folder %s, not at %s" % (os.path.realpath(root), dest))
    gold_doi = _doi(gold.get("doi"))
    works, left_out = [], []
    for found in search():
        sha = hashlib.sha256(found["bytes"]).hexdigest()
        if (gold_doi and _doi(found.get("doi")) == gold_doi) or sha == gold.get("sha256"):
            left_out.append({"name": found["name"], "doi": found.get("doi")})
            continue
        works.append({"name": found["name"], "doi": found.get("doi"), "sha256": sha, "text": found["text"]})
    data = json.dumps({"works": works}, ensure_ascii=False, indent=1, sort_keys=True).encode("utf-8")
    path = os.path.realpath(dest)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    return {"path": path, "digest": hashlib.sha256(data).hexdigest(), "left_out": left_out}


def load_corpus(path):
    with open(path, "rb") as fh:
        data = fh.read()
    return {"digest": hashlib.sha256(data).hexdigest(), "works": json.loads(data.decode("utf-8"))["works"]}


def read_gold(path):
    """one finding per non-empty line; the owner writes the list, a model never does"""
    with open(path, encoding="utf-8") as fh:
        findings = [line.strip() for line in fh if line.strip()]
    if not findings:
        raise Refused("the gold findings list %s is empty" % path)
    return findings
