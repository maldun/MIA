"""The recorded run the context graph tests replay: a neutral fixture that needs the core only (G-V4.KOKORO.FOLDER T-18, REQ-KOK-039), shared by test_context_graph.py,
test_context_characterization.py (the core's own tests, run without MIA's modules) and test_workflow_library.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import events as E                                       # noqa: E402

QUESTION = "Who dissected rectangles into squares with electrical networks, and when?"


class Sink:
    def __init__(self):
        self.events = []

    def event(self, event):
        self.events.append(event)


def recorded_run(extra=None):
    """a small run as the pipeline would log it: planning, a search, sources (two dropped), passages (one unanchored), claims, verdicts by a judge, a conflict, an open slot,
    a draft sentence, model calls, and the stop"""
    sink = Sink()
    stream = E.EventStream("r-test", sink=sink, clock=lambda: 0.0, t0=0.0)
    stream.record({"kind": "run_start", "node": None, "payload": {"question": QUESTION}})
    with E.activate(stream):
        start = stream.record({"kind": "start", "node": "plan"})["seq"]
        with E.acting("plan", parent=start):
            E.emit("plan_made", {"origin": "free", "plan": {}, "goals": {"1": "who", "2": "when"}, "subtasks": 2})
            E.emit("model_call", {"model": "m", "prompt_hash": "h:1", "response_hash": "h:2", "seconds": 1.5, "valid": True, "attempt": 0, "tokens_in": 100, "tokens_out": 20})
        start = stream.record({"kind": "start", "node": "search"})["seq"]
        with E.acting("search", parent=start):
            E.emit("query_issued", {"query": "electrical network squared square", "backend": "openalex", "subtask": 1})
            for ref, title in (("doi:10.1/tutte", "Squaring the Square"), ("doi:10.1/mse", "Mean Squared Error"), ("doi:10.1/late", "A recent survey")):
                E.emit("source_found", {"ref": ref, "title": title, "backend": "openalex", "source_class": "journal", "trust": 0.8, "query": "electrical network squared square"})
            E.emit("source_dropped", {"ref": "doi:10.1/mse", "stage": "screen", "reason": "off_topic"})
            E.emit("source_dropped", {"ref": "doi:10.1/late", "stage": "screen", "reason": "after_cutoff", "detail": "published 2011"})
            E.emit("page_fetched", {"ref": "doi:10.1/tutte", "hash": "h:page1", "bytes": 5000, "truncated": False, "status": 200})
        start = stream.record({"kind": "start", "node": "extract"})["seq"]
        with E.acting("extract", parent=start):
            E.emit("passage_extracted", {"id": "p1", "source": "doi:10.1/tutte", "quote": "a squared rectangle becomes an electrical network", "anchor_ok": True, "subtask": 1})
            E.emit("passage_extracted", {"id": "p2", "source": "doi:10.1/tutte", "quote": "invented quote", "anchor_ok": False, "subtask": 2})
            E.emit("claim_made", {"id": "c1", "text": "Brooks, Smith, Stone and Tutte used electrical networks.", "passages": ["p1"], "subtask": 1})
            E.emit("claim_made", {"id": "c2", "text": "It was 1940.", "passages": ["p2"], "subtask": 2})
            E.emit("claim_made", {"id": "c3", "text": "It was 1950.", "passages": ["p2"], "subtask": 2})
        start = stream.record({"kind": "start", "node": "verify"})["seq"]
        with E.acting("verify", parent=start, round=1):
            E.emit("claim_verified", {"claim": "c1", "verdict": "supported", "style": "single", "passage": "p1", "judge": {"actor": "verify", "model": "m"}, "confidence": 0.9})
            E.emit("claim_verified", {"claim": "c2", "verdict": "not_found", "style": "single", "judge": {"actor": "verify", "model": "m"}, "confidence": None})
            E.emit("conflict_found", {"claims": ["c2", "c3"], "rule": "same attribute, different value", "resolution": "both_shown"})
            E.emit("slot_opened", {"subtask": 2, "target": "a date from a dated source", "why": "no supported claim"})
            E.emit("model_call", {"model": "m", "prompt_hash": "h:3", "response_hash": "h:4", "seconds": 2.0, "valid": False, "attempt": 0})
        with E.acting("report"):
            E.emit("draft_sentence", {"text": "They used electrical networks.", "claims": ["c1"]})
            E.emit("budget_spent", {"name": "calls", "amount": 1, "used": 3, "limit": 150})
            E.emit("stop_decision", {"reason": "sufficient", "detail": "one sub-question open"})
        for item in extra or []:
            item(stream)
    stream.record({"kind": "run_end", "node": None, "payload": {"status": "done"}})
    return sink.events
