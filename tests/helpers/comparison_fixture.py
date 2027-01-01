"""Shared fixture of the acceptance tests of the review comparison (G-V4.CTXQUALITY S1, N-4.3): TR-CTQ-001 (fake model server), TR-CTQ-002
(fictional corpus, scripted review run), TR-CTQ-003 (temporary state folder). Protected like the tests.

FakeServer: `server.chat(model, digest, options, schema, prompt) -> str` (a JSON text valid for the schema); every call is kept in `server.calls`
as a dict with these five keys and the running number. `answer(call) -> dict` scripts the reply; for a judge call the default says "not covered" /
"tie"; for a review call (model "gemma4:12b-it-qat") it returns {}."""
import hashlib
import json
import os
import tempfile

LIGHT = {"model": "gemma4:12b-it-qat", "digest": "sha256:38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3"}
JUDGE = {"model": "gpt-oss:20b", "digest": "sha256:f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe"}

GOLD_DOI = "10.0000/ctq.gold"
GOLD_BYTES = b"%PDF fictional gold review"
GOLD_SHA = hashlib.sha256(GOLD_BYTES).hexdigest()
FINDINGS = ["deployment frequency rises with trunk-based development", "change failure rate falls with automated testing",
            "lead time falls with small batch sizes"]
QUESTIONS = {"Q1": "What practices raise deployment frequency?", "Q2": "What lowers the change failure rate?"}


def works(with_gold=False, gold_without_doi=False):
    """W1 to W5 (fictional texts, DOIs 10.0000/ctq.1 to .5) and, if asked, the gold review G as found by a search"""
    found = [{"name": "w%d.pdf" % i, "doi": "10.0000/ctq.%d" % i, "bytes": ("%%PDF fictional work %d" % i).encode(),
              "text": "Fictional work %d about trunk-based development and testing." % i} for i in range(1, 6)]
    if with_gold:
        found.append({"name": "gold.pdf", "doi": None if gold_without_doi else GOLD_DOI, "bytes": GOLD_BYTES, "text": "The gold review text."})
    return found


GOLD = {"doi": GOLD_DOI, "sha256": GOLD_SHA, "findings": FINDINGS}


def graphs(gold_in_devops=False):
    """the fake store: `ctx.devops` v1 (two confirmed items), `ctx.algebra` v1 (one), `ctx.review` v1; a build record names its sources"""
    source = {"name": "gold.pdf", "doi": GOLD_DOI, "sha256": GOLD_SHA}
    other = {"name": "paper.pdf", "doi": "10.0000/ctq.p", "sha256": "0" * 64}
    return {"ctx.devops": {"version": 1, "items": 2, "sources": [other] + ([source] if gold_in_devops else [])},
            "ctx.algebra": {"version": 1, "items": 1, "sources": [other]},
            "ctx.review": {"version": 1, "items": 0, "sources": [other]}}


class FakeServer:
    def __init__(self, answer=None):
        self.calls, self._answer = [], answer

    def chat(self, model, digest, options, schema, prompt):
        call = {"n": len(self.calls), "model": model, "digest": digest, "options": dict(options or {}), "schema": schema, "prompt": prompt}
        self.calls.append(call)
        reply = self._answer(call) if self._answer else None
        if reply is None:
            reply = {"verdict": "tie", "reason": "no scripted answer"} if "pair" in str(schema.get("title", "")).lower() else \
                {"verdict": "not covered"}
        return json.dumps(reply)

    def models(self):
        return [c["model"] for c in self.calls]


def scripted_review(server, outputs=None, ended=None, calls=None, graph_items=None):
    """a scripted ReviewRun (TR-CTQ-002): review_run(question, graph, corpus) -> {"output", "events", "ended_by", "versions"}; it calls the server
    once with MP-light so the order of calls can be seen; `outputs` maps (question, graph or None) to text; `ended` maps the same key to an end"""
    outputs, ended = outputs or {}, ended or {}

    def review_run(question, graph, corpus):
        key = (question, graph)
        if calls is not None:
            calls.append(key)
        server.chat(LIGHT["model"], LIGHT["digest"], {"temperature": 0}, {"title": "review"}, "review %s %s" % key)
        items = 0 if graph is None else (graph_items or {"ctx.devops": 2}).get(graph, 0)
        return {"output": outputs.get(key, "Review of %s with %s." % key), "ended_by": ended.get(key, "complete"),
                "events": [{"step": "read_context", "items": items, "tokens": 10 * items}],
                "versions": {"pipeline": "review.chain@1", "skills": {"review_summary": 2}, "model": LIGHT["digest"]}}
    return review_run


class Temp:
    """TR-CTQ-003: one temporary folder per test that stands for the state folder"""
    def __enter__(self):
        self.dir = tempfile.mkdtemp(prefix="ctq-state-")
        return self.dir

    def __exit__(self, *exc):
        import shutil
        shutil.rmtree(self.dir, ignore_errors=True)
