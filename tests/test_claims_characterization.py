"""
Characterization of extraction, evidence, metrics, number_gate and verification (G-V4.KOKORO.FOLDER T-15 step 2, REQ-KOK-046 to 049).
The gate cleanup restructured these modules (docstrings, annotations, nesting, constants); the behaviour must stay byte for byte. Every
function runs over a fixed corpus here (edge cases and error messages included) and its result is compared with a digest taken from the
code before the cleanup. A digest that differs names the function whose output changed. No network, no model.
Run with the MIA virtualenv: python tests/test_claims_characterization.py            (print the digests: ... --print)
"""
import hashlib
import json
import os
import sys
import unittest
from collections.abc import Mapping

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)

import events as EVT                       # noqa: E402
import evidence as EVI                     # noqa: E402
import extraction as X                     # noqa: E402
import metrics as M                        # noqa: E402
import number_gate as NG                   # noqa: E402
import verification as V                   # noqa: E402


def attempt(function, *args, **kwargs):
    """the result of a call, or the type and text of the error it raised"""
    try:
        return {"value": function(*args, **kwargs)}
    except Exception as error:               # the corpus records every kind of failure
        return {"error": [type(error).__name__, str(error)]}


class Sink:
    def __init__(self):
        self.events = []

    def event(self, event):
        self.events.append(event)


def emitted(function, *args, strict=False, item=None, actor="step", **kwargs):
    """the result of a call inside an active event stream, with every event it wrote"""
    sink = Sink()
    stream = EVT.EventStream("run-1", sink=sink, strict=strict, clock=lambda: 0.0, t0=0.0)
    with EVT.activate(stream), EVT.acting(actor, item=item):
        outcome = attempt(function, *args, **kwargs)
    return {"outcome": outcome, "events": sink.events}


# --- verification -------------------------------------------------------------------------------------------------------------------------

def verification_corpus():
    votes = {
        "none": None, "empty_list": [], "empty_dict": {}, "string": "supported", "number": 7, "tuple": ({"verdict": "supported"},),
        "one_supported": {"verdict": "supported", "reason": "r", "confidence": 0.9},
        "one_refuted_case": {"verdict": "  REFUTED ", "reason": 5},
        "unknown_word": [{"verdict": "maybe"}, {"verdict": None}, {}],
        "mixed_shapes": [{"verdict": "supported"}, "supported", 3, None, {"verdict": "refuted", "reason": "x"}],
        "majority": [{"verdict": "supported", "reason": "a"}, {"verdict": "supported"}, {"verdict": "refuted", "reason": "b"}],
        "tie": [{"verdict": "supported"}, {"verdict": "refuted"}],
        "tie_with_unclear": [{"verdict": "supported"}, {"verdict": "refuted"}, {"verdict": "unclear"}],
        "half_exact": [{"verdict": "supported"}, {"verdict": "unclear"}],
        "below_half": [{"verdict": "supported"}, {"verdict": "unclear"}, {"verdict": "unclear"}],
        "all_unclear": [{"verdict": "unclear"}] * 3,
        "all_refuted": [{"verdict": "refuted", "reason": "no", "confidence": 1}] * 4,
        "no_side": [{"verdict": "unclear", "reason": "?"}, {"verdict": "unclear"}],
    }
    out = {"tally:" + name: attempt(V.tally, value) for name, value in votes.items()}
    out["sequence"] = {repr(n): attempt(V.sequence, n) for n in (None, 0, 1, 5, "4", "x", -3, 19, 20, 21, 50, 2.7, True, [3], "")}
    panel = [{"name": "n", "context": "c"}, {"name": "empty", "context": ""}, "text", {"context": "only"}, {"name": "no context"}, {"context": "x", "extra": 1}]
    out["experts"] = {name: attempt(V.experts, value) for name, value in
                      (("none", None), ("empty", []), ("panel", panel), ("tuple", ({"context": "t"},)), ("string", "abc"), ("invalid", ["a", 1]))}
    out["experts:default_copy"] = [V.experts() == [dict(e) for e in V.DEFAULT_EXPERTS], V.experts()[0] is V.DEFAULT_EXPERTS[0]]
    out["constants"] = {"VERDICTS": V.VERDICTS, "STATUS": V.STATUS, "DEFAULT_EXPERTS": V.DEFAULT_EXPERTS, "FUNCTIONS": sorted(V.FUNCTIONS)}
    return out


# --- number_gate --------------------------------------------------------------------------------------------------------------------------

class FixedClock:
    """number_gate reads time.monotonic only for 'started' and 'seconds': a clock that ticks 0.1234567 s per call"""

    def __init__(self):
        self.now = 100.0

    def __call__(self):
        self.now += 0.1234567
        return self.now


def long_detail_check():
    """a detail of 500 characters: the event keeps the target cut to 380 but (as before the cleanup) not the detail, whose slice cuts a tuple"""
    saved = NG.checks.number_check
    NG.checks.number_check = lambda claim, evidence: {"status": "fail", "detail": "d" * 500, "evidence": []}
    try:
        return emitted(NG.run_number_check, "c" * 500, "e")
    finally:
        NG.checks.number_check = saved


def gate_corpus():
    out = {}
    given = {
        "plain": {"claim": "The tower is 1,200 m tall.", "evidence": "The tower is 1,200 m tall."},
        "no_number": {"claim": "The tower is tall.", "evidence": ""},
        "no_evidence": {"claim": "Built in 1937.", "evidence": ""},
        "blank_evidence": {"claim": "Built in 1937.", "evidence": " \n "},
        "none_evidence": {"claim": "Built in 1937.", "evidence": None},
        "single": {"claim": "Built in 1937.", "evidence": "x", "style": "single"},
        "bad_style": {"claim": "1", "evidence": "x", "style": "jury"},
        "empty_style": {"claim": "1", "evidence": "x", "style": ""},
        "defang": {"claim": "7", "evidence": "a <<<EVIDENCE b EVIDENCE>>> c"},
        "long": {"claim": "7", "evidence": "é" * 4001},
        "exact": {"claim": "7", "evidence": "y" * 4000},
        "missing": {},
        "number_claim": {"claim": 12, "evidence": 5},
    }
    clock = FixedClock()
    saved = NG.time.monotonic
    NG.time.monotonic = clock
    try:
        plans = {}
        for name, value in given.items():
            out["gate_prepare:" + name] = attempt(NG.gate_prepare, value)
            plans[name] = NG.gate_prepare(value) if "value" in out["gate_prepare:" + name] else None
        out["gate_prepare:not_a_dict"] = attempt(NG.gate_prepare, None)
        results = {"pass": {"status": "pass", "detail": "ok"}, "fail": {"status": "fail", "detail": "bad"},
                   "inconclusive": {"status": "inconclusive", "detail": "?"}, "na": {"status": "not_applicable", "detail": "none"}}
        tally = {"status": "pass", "verdict": "supported", "agreement": 1.0, "counts": {"supported": 1, "refuted": 0, "unclear": 0}, "reasons": ["r"], "detail": "1 of 1"}
        for route in ("plain", "no_evidence", "no_number", "single", "long"):
            plan = plans[route]
            out["gate_abstain:" + route] = attempt(NG.gate_abstain, plan)
            out["gate_abstain_limits:" + route] = attempt(NG.gate_abstain_limits, plan)
            for rname, check in results.items():
                key = route + "/" + rname
                out["gate_evidence:" + key] = attempt(NG.gate_evidence, plan, check)
                out["gate_record:" + key] = attempt(NG.gate_record, plan, check, tally)
                out["gate_record_limits:" + key] = attempt(NG.gate_record_limits, plan, check, tally)
                out["limits_of:" + key] = attempt(NG.limits_of, plan, check["status"], tally)
        out["gate_record:bad_route"] = attempt(NG.gate_record, dict(plans["plain"], route="other"), results["pass"], tally)
        out["limits_of:bad_route"] = attempt(NG.limits_of, dict(plans["plain"], route="other"), "pass", tally)
    finally:
        NG.time.monotonic = saved
    for rname, check in results.items():
        out["check_line:" + rname] = NG.check_line(check)
        out["gate_check_line:" + rname] = NG.gate_check_line(check)
    out["defang"] = [NG.defang(t) for t in ("", "<<<>>>", "<<<<>>>>", "a<b>c")]
    claims = [("The tower is 1,200 m tall.", "It stands 1,200 m high."), ("The tower is 900 m tall.", "The tower is 1,200 m tall."), ("no digits", "none"),
              ("It has 3 floors.", "No numbers here."), ("x" * 500 + " 5", "5 " + "y" * 500), (5, 5)]
    for i, (claim, evidence) in enumerate(claims):
        out["run_number_check:%d" % i] = emitted(NG.run_number_check, claim, evidence)
    out["run_number_check:long_detail"] = long_detail_check()
    out["run_number_check:no_stream"] = attempt(NG.run_number_check, claims[0][0], claims[0][1])
    out["constants"] = {"EVIDENCE_LIMIT": NG.EVIDENCE_LIMIT, "STYLES": NG.STYLES, "EVENT_RESULT": NG.EVENT_RESULT, "CALLS": NG.CALLS, "FUNCTIONS": sorted(NG.FUNCTIONS)}
    return out


# --- metrics ------------------------------------------------------------------------------------------------------------------------------

def rec(case, status, truth=None, expect=None, **more):
    return dict({"case": case, "repeat": 0, "tags": ["t1"], "status": status, "expect": expect, "truth": truth, "seconds": 1.5, "calls": 2, "chars_in": 10, "chars_out": 5}, **more)


def metric_records():
    return [
        rec("a", "pass", True), rec("b", "pass", False, tags=["t1", "t2"]), rec("c", "fail", False), rec("d", "fail", True, tags=[]),
        rec("e", "open", True), rec("f", "inconclusive", False), rec("g", "not_applicable", True), rec("h", "none", False),
        rec("i", "error:timeout", True), rec("j", "pass", True, counted=False), rec("k", "open", None, expect="open"), rec("l", "pass", None, expect="fail"),
        rec("m", "inconclusive", None, expect="none"), rec("n", "pass", None), rec("a", "fail", True, repeat=1), rec("a", "pass", True, repeat=2, tokens=7),
        rec("b", "pass", False, repeat=1, tags=None),
    ]


def scored_extraction():
    base = {"gold": 2, "predicted": 2, "matched": 1, "wrong_data": [1], "wrong_type": [], "missed": [1, 2], "spurious": [], "duplicates": [1], "unanchored": [1], "invalid": [], "ok": False}
    return [rec("x1", "pass", score=base), rec("x2", "pass", score=dict(base, gold=0, predicted=0, matched=0, ok=True, missed=[], wrong_data=[], duplicates=[], unanchored=[])),
            rec("x3", "pass", score=dict(base, gold=0, predicted=2, matched=0)), rec("x4", "pass", score={"gold": 3, "predicted": 3, "matched": 3, "ok": True}), rec("x5", "pass", score="no"),
            rec("x6", "pass", score={"other": 1})]


def scored_rules():
    return [rec("r1", "pass", score={"expected": ["R1", "R2"], "found": ["R1", "R3"], "repair_ok": True, "idempotent": True, "remaining_ok": True}),
            rec("r2", "pass", score={"expected": [], "found": [], "repair_ok": None, "idempotent": False}),
            rec("r3", "pass", score={"expected": [], "found": ["R9"], "repair_ok": False}), rec("r4", "pass", score={"expected": ["R2"], "found": ["R2"]}),
            rec("r5", "pass", score={"nothing": 1})]


def scored_plans():
    full = {"n_ok": True, "lookups": 3, "ok": True, "coverage_ok": True, "drift_ok": False, "redundancy_ok": None, "verbatim_ok": True, "structure_ok": True,
            "dependent_ok": None, "ops_ok": False, "calculation_ok": True}
    return [rec("p1", "pass", score=full), rec("p2", "pass", score=dict(full, ok=False, lookups=1, drift_ok=True, n_ok=False)), rec("p3", "pass", score={"other": 1})]


def scored_research():
    base = {"status_ok": True, "kind": "answer", "ok": True, "facts_ok": True, "status": "answered", "unanchored": False, "forbidden_ok": True, "searches": 2, "fetches": 3}
    return [rec("q1", "pass", score=base), rec("q2", "pass", score=dict(base, kind="unknown", status="unknown", status_ok=False, ok=False, searches=1)),
            rec("q3", "pass", score=dict(base, status="unknown", ok=False, facts_ok=False, unanchored=True, forbidden_ok=False)),
            rec("q4", "pass", score={k: v for k, v in base.items() if k not in ("searches", "fetches")}), rec("q5", "pass", score={"x": 1})]


def metrics_corpus():
    records = metric_records()
    out = {}
    out["wilson"] = {repr(a): attempt(M.wilson, *a) for a in ((0, 0), (0, 10), (10, 10), (3, 10), (1, 30), (5, 5, 1.0), (2, -1), (15, 30, 2.576))}
    out["rate"] = {repr(a): attempt(M.rate, *a) for a in ((0, 0), (1, 4), (4, 4), (0, 3), (7, 30))}
    out["sign_test"] = {repr(a): attempt(M.sign_test, *a) for a in ((0, 0), (0, 5), (5, 0), (3, 3), (1, 9), (8, 2), (40, 20))}
    out["status"] = {s: [M.normalize_status(s), M.decision(s)] for s in ("pass", "fail", "open", "inconclusive", "none", "not_applicable", "error:x", "")}
    out["status:non_text"] = [M.normalize_status(None), M.decision(5)]
    out["verification_metrics"] = {"all": M.verification_metrics(records), "empty": M.verification_metrics([]), "unlabelled": M.verification_metrics([rec("z", "pass")])}
    out["match_metrics"] = {"all": M.match_metrics(records), "empty": M.match_metrics([])}
    out["is_right"] = [M.is_right(r) for r in records]
    out["breakdown"] = {"tags": M.breakdown(records), "empty": M.breakdown([]), "case": M.breakdown([rec("c", "pass", True, label="l")], by="label")}
    out["extraction_metrics"] = {"all": M.extraction_metrics(scored_extraction()), "empty": M.extraction_metrics([]), "zero": M.extraction_metrics(scored_extraction()[1:2])}
    out["rule_metrics"] = {"all": M.rule_metrics(scored_rules()), "empty": M.rule_metrics([])}
    out["plan_metrics"] = {"all": M.plan_metrics(scored_plans()), "empty": M.plan_metrics([])}
    out["research_metrics"] = {"all": M.research_metrics(scored_research()), "empty": M.research_metrics([])}
    out["cost"] = {"all": M.cost(records), "empty": M.cost([])}
    out["case_table"] = {"all": M.case_table(records), "empty": M.case_table([])}
    out["stability"] = {"all": M.stability(records), "empty": M.stability([]), "same": M.stability([rec("a", "open"), rec("a", "inconclusive")])}
    half = [r for r in records if r["case"] in "abcdef"]
    out["compare"] = {"self": M.compare(records, records), "half": M.compare(records, half), "swapped": M.compare(half, records), "empty": M.compare([], [])}
    out["errors"] = {"bad": attempt(M.is_right, {}), "no_case": attempt(M.case_table, [{"status": "x"}]), "no_status": attempt(M.decision, None)}
    facts = [{"entity": "Eiffel Tower", "number": "1,200", "unit": "m", "quote": "It is 1,200 m."}, {"entity": "  eiffel   tower", "number": 1200, "unit": "M", "quote": "it IS 1,200 m."}]
    other = [{"entity": "Café", "number": "x", "unit": "", "quote": "q"}, {"entity": "Cafe", "number": "X", "unit": "", "quote": "Q"}]
    out["same_facts"] = [M.same_facts(facts[:1], facts[1:]), M.same_facts(facts, facts[::-1]), M.same_facts(facts, other), M.same_facts(other[:1], other[1:]), M.same_facts([], []),
                         M.same_facts(facts[:1], facts), M.same_facts([{"number": "1 000"}], [{"number": 1000}]), M.same_facts([{"entity": "e"}], [{}])]
    repeats = [rec("s1", "pass", facts=facts[:1]), rec("s1", "pass", facts=facts[1:]), rec("s2", "pass", facts=facts), rec("s2", "fail", facts=facts), rec("s3", "open"),
               rec("s4", "pass", facts=facts[:1]), rec("s4", "pass", facts=other), rec("s5", "pass"), rec("s5", "inconclusive")]
    out["case_is_stable"] = [M.case_is_stable([{"status": "pass", "facts": []}]), M.case_is_stable([{"status": "open"}, {"status": "inconclusive", "facts": []}]),
                             M.case_is_stable([{"status": "open"}, {"status": "pass"}])]
    out["repeat_lists"] = {"all": M.repeat_lists(repeats), "empty": M.repeat_lists([]), "records": M.repeat_lists(records)}
    out["stability_report"] = {"all": M.stability_report(repeats), "empty": M.stability_report([]), "records": M.stability_report(records)}
    out["constants"] = {"OPEN": M.OPEN, "ABSTAIN_STATUSES": M.ABSTAIN_STATUSES}
    return out


# --- extraction ---------------------------------------------------------------------------------------------------------------------------

TEXTS = {
    "tower": "The Eiffel Tower is 330 metres tall. It was completed in 1889. 12 * 1.5 + 3 = 21.",
    "units": "5 km is about 3.1 miles. 100 c is 212 f. 1,000 m = 1 km. The speed is 30 mph = 48 kph.",
    "arithmetic": "2 + 3 = 5. 12 times 4 equals 48. 10 divided by 4 is 2.5. 3 x 4 = 12. 2^10 = 1,024. 9 minus 4 plus 1 is 6. 8 over 2 equals 4.",
    "dates": "January 1, 2000 was a Saturday. 1999-12-31 is a Friday. 15 March 2021 is a Monday. 2024 is a leap year. 1900 was not a leap year.",
    "quotes": "\"The only thing we have to fear is fear itself\" said Roosevelt. According to Orwell, \"war is peace and so it goes\". He wrote \"short\" once.",
    "citations": "See https://example.org/page.html for details. The claim \"stated in the text above\" is at https://example.org/q, (a link).",
    "facts": "The Eiffel Tower is 330 metres tall. Paris has 2,100,000 people. The Nile is 6,650 km long and the Amazon 6,400 km. It might be 5 metres.",
    "hedged": "It is probably 5 km. Maybe the tower is 330 metres tall? I think 2 + 2 = 4. This seems to be 7 percent.",
    "advice": "You should try the 3 steps. Please use 2 cups. Consider the 5 options. The Louvre is large.",
    "mixed": "The Great Wall of China is 21,196 km long, and 5 km is 3.1 mi. Critics say it is 9 metres high. Berlin is the capital.",
    "empty": "", "spaces": "   \n  ", "no_period": "The Eiffel Tower is 330 metres tall", "number_only": "42", "umlauts": "Die Zugspitze ist 2,962 metres hoch. Müller said \"das ist ein langer Satz hier\".",
}


SENTENCES = [
    "5 km is about 3.1 miles.", "100 c is 212 f.", "1,000 m = 1 km.", "The speed is 30 mph = 48 kph.", "Water boils at 100 \u00b0C = 212 \u00b0F.", "5 km equals roughly 3 mi",
    "2 + 3 = 5.", "12 times 4 equals 48.", "10 divided by 4 is 2.5.", "3 x 4 = 12.", "2^10 = 1,024.", "9 minus 4 plus 1 is 6.", "8 over 2 equals 4.", "1,5 + 2 = 3",
    "January 1, 2000 was a Saturday.", "1999-12-31 is a Friday.", "15 March 2021 is a Monday.", "2024 is a leap year.", "1900 was not a leap year.", "2023 is a leap year",
    "\"The only thing we have to fear is fear itself\" said Roosevelt.", "According to Orwell, \"war is peace and so it goes\".", "He wrote \"short\" once.",
    "\u201cA curly quoted sentence here\u201d says Jane Doe.", "Jane Doe said \"this is a long enough quote\" at noon.", "\"A quote with no verb in the sentence at all\".",
    "See https://example.org/page.html for details.", "The claim \"stated in the text above\" is at https://example.org/q, (a link).", "Visit http://a.b/c.", "Go to https://x.org/a?b=1&c=2;.",
    "The Eiffel Tower is 330 metres tall.", "Paris has 2,100,000 people.", "The Nile is 6,650 km long and the Amazon 6,400 km.", "The Tower of London was built in 1078 by William the Conqueror.",
    "It might be 5 metres.", "Is the tower 330 metres tall?", "Please use 2 cups of flour.", "Try the Louvre, 3 floors.", "It has 12 percent.", "The Mount Everest is 8,849 m high.", "The year 1889 was long.",
    "In Berlin 3 million people live.", "He is 5 foot tall and weighs 80 kg.", "Hello there.", "42",
]


def claim(type_, text, **data):
    return {"type": type_, "text": text, "data": data}


def predicted_claims():
    t1, t2, t3 = "The Eiffel Tower is 330 metres tall.", "It was completed in 1889.", "12 * 1.5 + 3 = 21."
    return {
        "perfect": [claim("fact", t1, entities=["Eiffel Tower"], facts=["330 metres"]), claim("numeric", t3, expression="3 + 12 * 1.5", value="21.0")],
        "wrong_data": [claim("fact", t1, entities=["Louvre"], facts=["330 metres"]), claim("numeric", t3, expression="12*1.5+4", value=21)],
        "wrong_type": [claim("citation", t1, url="https://x.org"), claim("fact", t3, entities=["x"])],
        "spurious_dup": [claim("fact", t1, entities=["Eiffel Tower"], facts=["330 metres"]), claim("fact", t1, entities=["Eiffel Tower"], facts=["330 metres"]), claim("fact", t2, entities=["It"], facts=["1889"]),
                         claim("fact", "Made up sentence here.", entities=["x"], facts=["1"])],
        "invalid": [claim("nothing", ""), "text", {"type": "fact", "text": t1, "data": "no"}, {"type": "unit", "text": t2, "data": {"value": 1}}],
        "empty": [], "none": None, "units": [claim("unit", "x", value=5, from_unit="kilometers", to_unit="miles", result_value=3.1), claim("date", "y", kind="weekday", date="Jan 1, 2000", weekday="saturday.")],
    }


def gold_claims():
    t1, t3 = "The Eiffel Tower is 330 metres tall.", "12 * 1.5 + 3 = 21."
    return {
        "two": [{"type": "fact", "anchor": t1, "data": {"entities": ["Eiffel Tower"], "facts": ["330 metres"]}}, {"type": "numeric", "anchor": t3, "data": {"expression": "12*1.5+3", "value": 21}}],
        "none": [], "missing": [{"type": "fact", "anchor": "Nothing like this at all", "data": {}}],
        "fields": [{"type": "unit", "anchor": t1, "data": {"value": 330, "from_unit": "km", "to_unit": "mi", "result_value": 205, "ignored": 1}},
                   {"type": "date", "anchor": t3, "data": {"kind": "weekday", "date": "2000-01-01", "start": "x", "end": "y", "birth": "b", "on": "o", "a": "a", "b": "b", "result_date": "r",
                                                          "weekday": "Saturday", "quote": "q", "attributed_to": "A B", "url": "u/", "entities": ["e"], "facts": ["f"], "other": 5}}],
    }


def extraction_corpus():
    out = {}
    for name, text in TEXTS.items():
        out["rules:" + name] = attempt(X.extract_claims_rules, text)
    for i, sentence in enumerate(SENTENCES):
        out["rules:s%02d" % i] = attempt(X.extract_claims_rules, sentence)
    out["rules:two_sentences"] = attempt(X.extract_claims_rules, " ".join(SENTENCES[:12]).replace(". ", ".\n\n"))
    out["rules:none"] = attempt(X.extract_claims_rules, None)
    out["rules:number"] = attempt(X.extract_claims_rules, 5)
    preds, golds = predicted_claims(), gold_claims()
    for pname, pred in preds.items():
        out["validate:" + pname] = [X.validate_claim(c) for c in (pred or [])]
        for gname, gold in golds.items():
            out["score:%s/%s" % (pname, gname)] = attempt(X.score_extraction, TEXTS["tower"], pred, gold)
    out["score:none_gold"] = attempt(X.score_extraction, TEXTS["tower"], preds["perfect"], None)
    out["score:no_anchor"] = attempt(X.score_extraction, "", preds["perfect"], [{"type": "fact"}])
    out["validate:misc"] = [X.validate_claim(c) for c in (None, 5, {}, {"type": "date", "text": " ", "data": {"kind": "x"}}, {"type": "computable", "text": "t", "data": {}},
                                                           {"type": "numeric", "text": "t", "data": {"expression": "", "value": 0}}, {"type": "fact", "text": "t", "data": {"entities": []}})]
    out["data_differences"] = {k: attempt(X.data_differences, *v) for k, v in {
        "none": (None, None), "missing": ({}, {"a": 1}), "values": ({"value": "5.0", "x": 1}, {"value": 5}), "text_values": ({"value": "five"}, {"value": " Five "}),
        "bool": ({"value": True}, {"value": 1}), "expression": ({"expression": "1+2"}, {"expression": "2+1"}), "bad_expression": ({"expression": "1+"}, {"expression": "1 + "}),
        "expr_other": ({"expression": "x y"}, {"expression": "1+1"}), "unit": ({"from_unit": "kilometres"}, {"from_unit": "km"}),
        "unit_degree": ({"from_unit": "\u00b0C"}, {"from_unit": "c"}), "unit_micro": ({"to_unit": "\u00b5m"}, {"to_unit": "um"}), "unit_space": ({"to_unit": " K M "}, {"to_unit": "KM"}),
        "unit_alias": ({"to_unit": "Metres"}, {"to_unit": "m"}), "unit_other": ({"to_unit": "mi"}, {"to_unit": "km"}), "unit_number": ({"to_unit": 5}, {"to_unit": "5"}),
        "weekday_de": ({"weekday": "Montag"}, {"weekday": "mo"}), "weekday_short": ({"weekday": "Sat"}, {"weekday": "saturday"}), "weekday_number": ({"weekday": 3}, {"weekday": "3"}),
        "weekday_none": ({"weekday": "x"}, {"weekday": "y"}),
        "date": ({"date": "1 January 2000"}, {"date": "2000-01-01"}), "bad_date": ({"date": "nope"}, {"date": "Nope"}), "date_none": ({"date": None}, {"date": "2000-01-01"}),
        "weekday": ({"weekday": "Mon."}, {"weekday": "monday"}), "weekday_bad": ({"weekday": "x"}, {"weekday": "x"}),
        "entities": ({"entities": "Eiffel Tower tall"}, {"entities": ["Eiffel Tower"]}), "entities_short": ({"entities": ["a"]}, {"entities": ["Eiffel"]}),
        "quote": ({"quote": "the words"}, {"quote": "The Words!"}), "url": ({"url": "http://a/"}, {"url": " http://a "})}.items()}
    text = TEXTS["tower"] + " " + TEXTS["quotes"]
    sentences = text.split(". ")
    claims = [claim("fact", sentences[0] + ".", entities=["Eiffel Tower"], facts=["330 metres"]), claim("fact", "The Eiffel tower is 330 metres tall.", entities=["Eiffel Tower"], facts=["330"]),
              claim("fact", "The Eiffel Tower is 330 meters tall", entities=["x"], facts=["1"]), claim("fact", "Completely invented sentence about nothing at all.", entities=["x"], facts=["1"]),
              claim("numeric", "12 * 1.5 + 3 = 21.", expression="12*1.5+3", value=21), claim("numeric", " 12 * 1.5 + 3 = 21.", expression="12*1.5+3", value=21),
              claim("bad", "x"), "text", None, claim("date", "It was completed in 1889.", kind="leap_year", year=1889, leap=False)]
    out["anchor_claims"] = {"all": attempt(X.anchor_claims, text, claims), "snap_low": attempt(X.anchor_claims, text, claims, 0.99), "snap_zero": attempt(X.anchor_claims, text, claims, 0.0),
                            "no_claims": attempt(X.anchor_claims, text, None), "empty": attempt(X.anchor_claims, "", claims), "none_text": attempt(X.anchor_claims, None, claims),
                            "dict_claims": attempt(X.anchor_claims, text, {"a": 1})}
    out["tidy_claims"] = tidy_cases()
    anchor, source = "the red car drove fast down the road today", "The bridge opened to traffic in May 2021 after long delays."
    wordings = ["red car drove fast down the road", "the red car drove quickly down the road", "red car drove quickly up the lane today", "a blue bus stopped near the road"]
    out["score:overlap"] = [attempt(X.score_extraction, source, [claim("fact", w, entities=["x"], facts=["1"])], [{"type": "fact", "anchor": anchor, "data": {}}]) for w in wordings]
    ratios = ["The bridge opened to traffic in May 2021.", "The bridge was opened for cars in 2021 after delays.", "Bridge open in 2021 after long delays caused trouble.", "The tunnel closed in 1999 with no delay."]
    close = [claim("fact", w, entities=["x"], facts=["1"]) for w in ratios]
    out["anchor_claims:ratios"] = {str(snap): attempt(X.anchor_claims, source, close, snap) for snap in (0.0, 0.5, 0.7, 0.75, 0.8, 0.9)}
    out["rules:many_items"] = attempt(X.extract_claims_rules, "Anna met Bob and Carl and Dora and Emil and Fritz on 11 days, 22 days, 33 days, 44 days and 55 days.")
    out["data_differences:tolerance"] = [X.data_differences({"value": v}, {"value": w}) for v, w in (("1.0000001", 1), (1.0000000001, 1), ("1000000.0001", 1000000), (0.0000000001, 0), (1e-8, 0))]
    out["data_differences:tolerance_expression"] = [X.data_differences({"expression": p}, {"expression": w}) for p, w in (("1+1.0000001", "2"), ("1+1.0000000001", "2"), ("1000000.001+0", "1000000"))]
    out["anchor_claims:default_snap"] = attempt(X.anchor_claims, source, close)
    out["constants"] = {"CLAIM_TYPES": X.CLAIM_TYPES, "REQUIRED_DATA": X.REQUIRED_DATA, "HEDGES": [X.HEDGES.pattern, X.HEDGES.flags], "STRUCTURED": X.STRUCTURED,
                        "GUIDE": hashlib.sha256(X.EXTRACTION_GUIDE.encode()).hexdigest(), "FIELD_RULES": sorted(getattr(X, "FIELD_RULES", None) or X._FIELD_RULES), "FUNCTIONS": sorted(X.FUNCTIONS),
                        "ARITH": X._ARITH.pattern, "WEEKDAY": X._WEEKDAY.pattern}
    return out


def tidy_cases():
    s = ["Year 1903 was a leap year?", "It was a year.", "January 1, 2000 was a Saturday.", "The distance 5 km is 3.1 miles.", "Sum 2 + 3 = 5.", "The Eiffel Tower is 330 metres tall and old.",
         "Paris is in France and has 2,100,000 people.", "It ended 12 days later.", "Born in 1950, he is 70 years old.", "Then 3 + 3 = 6."]
    text = " ".join(s)
    cases = {"empty": [], "none": None, "not_dicts": ["a", 1]}
    cases["facts"] = [claim("fact", s[5], entities=["Eiffel Tower"], facts=["330 metres"]), claim("fact", "Eiffel Tower is 330", entities=["Eiffel Tower"], facts=["330"]),
                      claim("fact", s[6], entities=["Paris"], facts=["2,100,000"]), claim("fact", "Paris is in France", entities=["Paris"], facts=["x"])]
    cases["structured_wins"] = [claim("fact", s[3], entities=["x"], facts=["5"]), claim("unit", s[3], value=5, from_unit="km", to_unit="mi", result_value=3.1)]
    cases["dates"] = [claim("date", s[0], kind="leap_year", year=1903, leap=False), claim("date", s[2], kind="weekday", date="2000-01-01", weekday="Saturday"),
                      claim("date", s[7], kind="add_days", start="2000-01-01", days=12, result_date="2000-01-13"), claim("date", s[8], kind="age", birth="1950-01-01", on="2020-01-01", years=70),
                      claim("date", s[7], kind="days_between", start="a", end="b", days=1), claim("date", s[2], kind="other", x=1), {"type": "date", "text": s[1], "data": None},
                      claim("date", s[0], kind="weekday", date="d", weekday="w")]
    cases["numerics"] = [claim("numeric", s[4], expression="2+3", value=5), claim("numeric", s[4], expression="2+3", value=5), claim("numeric", s[9], expression="3+3", value=6),
                         claim("numeric", "Sum 2 + 3", expression="2+3", value=5), claim("computable", "Then 3 + 3", x=1), claim("numeric", s[4], expression="9", value=9)]
    cases["fragments"] = [claim("quotation", "Then 3 + 3 = 6.", quote="war"), claim("quotation", "Then 3 + 3", quote="war"), claim("citation", "Then 3 + 3", url="u")]
    cases["unmatched"] = [claim("fact", "not in the text at all", entities=["a"], facts=["1"]), claim("fact", "also not in the text", entities=["b"], facts=["2"])]
    cases["blank_text"] = [{"type": "fact", "text": "", "data": {}}, {"type": "fact", "data": {}}]
    out = {name: attempt(X.tidy_claims, text, value) for name, value in cases.items()}
    out["empty_text"] = attempt(X.tidy_claims, "", cases["facts"])
    out["none_text"] = attempt(X.tidy_claims, None, cases["facts"])
    return out


# --- evidence -----------------------------------------------------------------------------------------------------------------------------

LONG = "word " * 400


class Store:
    def put(self, text):
        return "stored:" + str(len(text))


def evidence_corpus():
    out = {}
    out["ids"] = [EVI.passage_id("r", "t"), EVI.passage_id("", ""), EVI.passage_id(None, 5), EVI.claim_id("a claim"), EVI.claim_id(""), EVI.claim_id(None)]
    out["subtask"] = {"outside": EVI.subtask(), "item0": emitted(EVI.subtask, item=0)["outcome"], "item4": emitted(EVI.subtask, item=4)["outcome"], "bool": emitted(EVI.subtask, item=True)["outcome"],
                      "text": emitted(EVI.subtask, item="a")["outcome"], "none": emitted(EVI.subtask)["outcome"]}
    out["outside"] = [EVI.search_done("q", {"results": []}), EVI.fetch_failed("r", "e"), EVI.urls_dropped([("u", "duplicate")]), EVI.facts_open([(1, "q")]),
                      EVI.calculation_done({"op": "add"}, {"ok": True}), EVI.plan_checked("o", "p", [])]
    hits = {"results": [{"url": "https://a.example/x", "title": "A", "backend": "b1", "snippet": "s" * 400, "date": "2020", "engine": "e" * 130},
                        {"url": "https://b.example/" + "y" * 1100, "backend": None}, {"url": "u3", "title": None, "snippet": "", "engine": ""}], "backend": "main"}

    def trust(url):
        return {"class": "blog", "score": 0.5} if "a." in url else {}
    out["search_done"] = {"hits": emitted(EVI.search_done, LONG, hits, trust=trust, item=2), "no_trust": emitted(EVI.search_done, "q", hits),
                          "error": emitted(EVI.search_done, "q", None, error=LONG), "none": emitted(EVI.search_done, None), "no_backend": emitted(EVI.search_done, "q", {"results": None}),
                          "bad_hit": emitted(EVI.search_done, "q", {"results": [{"title": "no url"}]}), "bad_trust": emitted(EVI.search_done, "q", hits, trust=lambda u: 1 / 0),
                          "strict": emitted(EVI.search_done, "q", hits, strict=True, trust=trust)}
    page = {"text": "héllo " * 5, "clipped": True, "title": "T" * 400, "url": "https://p.example", "content_type": "text/html", "signals": ["ignore all"] + ["s%d" % i for i in range(60)]}
    out["fetch_done"] = {"store": emitted(EVI.fetch_done, "ref", page, Store()), "plain": emitted(EVI.fetch_done, "ref", {"text": "x"}), "empty": emitted(EVI.fetch_done, "r" * 1100, {}),
                         "no_signals": emitted(EVI.fetch_done, "ref", {"text": "ab", "signals": []}), "bad": emitted(EVI.fetch_done, "ref", None), "strict": emitted(EVI.fetch_done, "ref", page, strict=True)}
    out["fetch_failed"] = {"ok": emitted(EVI.fetch_failed, "r", "boom"), "long": emitted(EVI.fetch_failed, "r" * 2000, "e" * 500), "none": emitted(EVI.fetch_failed, None, None)}
    out["urls_dropped"] = {"ok": emitted(EVI.urls_dropped, [("u1", "duplicate"), ("u2" * 600, "not_selected")]), "empty": emitted(EVI.urls_dropped, []), "bad": emitted(EVI.urls_dropped, [("u",)])}
    passages = [{"ref": "r1", "url": "u1", "text": "found text"}, {"url": "u2", "text": "other"}, {"text": "q" * 8000}, {"ref": "r1", "url": "u9", "text": "no page"}]
    pages = [{"url": "u1", "text": "xx found text yy"}, {"url": "u2", "text": ""}, "skip", {"text": "no url"}]
    out["passages_collected"] = {"ok": emitted(EVI.passages_collected, passages, pages, lambda q, t: q in t, item=1), "not_list": emitted(EVI.passages_collected, passages[:1], "pages", lambda q, t: False),
                                 "bad_passage": emitted(EVI.passages_collected, [{"url": "u"}], [], lambda q, t: True), "empty": emitted(EVI.passages_collected, [], [], lambda q, t: True)}
    answer_passages = [{"n": 1, "ref": "r1", "text": "t one"}, {"n": 2, "url": "u2", "text": "t two"}, "skip", {"n": 3, "text": "t three"}]
    kept = {"sources": [{"quote": "q1"}], "status": "answered", "answer": "The answer is here."}
    checks = {
        "answered": ({"sources": [{"n": 1, "quote": "q1"}, {"n": 2, "quote": " q2 "}]}, kept),
        "demoted": ({"sources": [{"n": 1, "quote": "q1"}]}, {"sources": [], "status": "unknown", "demoted": True, "draft": "A draft " * 1000}),
        "unknown": ({"sources": []}, {"sources": [], "status": "unknown"}),
        "no_such": ({"sources": [{"n": 9, "quote": "x"}, "bad"]}, {"sources": [], "dropped": [{"reason": "no such passage", "n": 9}, {"reason": "other"}], "status": "unknown", "demoted": True, "draft": " "}),
        "empty_answer": ({}, {"status": "answered", "answer": ""}), "not_dict": (None, {"status": "answered", "answer": "x", "sources": [{"quote": "q"}]}),
        "second_kept": ({"sources": [{"n": 1, "quote": "a"}, {"n": 2, "quote": "q2"}]}, {"sources": [{"quote": "q2"}], "status": "answered", "answer": "Long " * 2000}),
    }
    out["answer_checked"] = {name: emitted(EVI.answer_checked, a, o, answer_passages, item=3) for name, (a, o) in checks.items()}
    many = [{"n": i, "ref": "r%d" % i, "text": "t%d" % i} for i in range(205)]
    out["answer_checked"]["many"] = emitted(EVI.answer_checked, {"sources": [{"n": i, "quote": "q"} for i in range(205)]}, {"sources": [{"quote": "q"}], "status": "answered", "answer": "A."}, many)
    out["answer_checked"]["bad_passages"] = emitted(EVI.answer_checked, checks["answered"][0], kept, "text")
    out["answer_checked"]["bad_outcome"] = emitted(EVI.answer_checked, {}, None, [])
    plan_checks = [("name", True, "d"), ("n" * 200, False, ""), ("x", False, "e" * 500)] + [("k%d" % i, True, None) for i in range(105)]
    out["plan_checked"] = {"full": emitted(EVI.plan_checked, "template", {"steps": 1}, plan_checks, goals={"1": "g"}, subtasks=2), "minimal": emitted(EVI.plan_checked, "model", "p", []),
                           "bad": emitted(EVI.plan_checked, "o", "p", [("a", True)])}
    facts = [{"url": "u1", "quote": "a quote", "sub": 2}, {"url": "u2" * 600, "quote": "q" * 8000}, {"url": "u3", "quote": "x", "sub": None}]
    out["fact_passages"] = {"ok": emitted(EVI.fact_passages, facts, item=1), "bad": emitted(EVI.fact_passages, [{"url": "u"}]), "empty": emitted(EVI.fact_passages, [])}
    out["facts_open"] = {"ok": emitted(EVI.facts_open, [(1, "what?"), ("s2", "q" * 500)]), "empty": emitted(EVI.facts_open, []), "bad": emitted(EVI.facts_open, [(1,)])}
    out["calculation_done"] = {"ok": emitted(EVI.calculation_done, {"op": "add"}, {"ok": True, "text": "3"}), "fail": emitted(EVI.calculation_done, {"op": "x" * 500}, {"text": None}),
                               "not_dict": emitted(EVI.calculation_done, None, {}), "list": emitted(EVI.calculation_done, [1], {"ok": 1, "text": "t" * 500}), "bad": emitted(EVI.calculation_done, {}, None)}
    out["constants"] = {"CLAIM_MAX": EVI.CLAIM_MAX}
    return out


def corpus():
    out = {}
    for part, make in (("verification", verification_corpus), ("number_gate", gate_corpus), ("metrics", metrics_corpus), ("extraction", extraction_corpus), ("evidence", evidence_corpus)):
        for key, value in make().items():
            out["%s:%s" % (part, key)] = value
    return out


def plain(value):
    """a read-only mapping (the constants are MappingProxyType after the cleanup) as the dict it holds; the rest as its text"""
    return dict(value) if isinstance(value, Mapping) else repr(value)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=plain, ensure_ascii=True).encode()).hexdigest()[:16]


DIGESTS = {
    'evidence:answer_checked': '549215e04ebf58dd',
    'evidence:calculation_done': '7eb3996c3da8c890',
    'evidence:constants': 'f0260c21b8abd61d',
    'evidence:fact_passages': '9329dc3627c0c0da',
    'evidence:facts_open': '29aed82ca952602a',
    'evidence:fetch_done': '974704cfe9da48e3',
    'evidence:fetch_failed': '896f51317c40e739',
    'evidence:ids': '474d9c7a4b28901f',
    'evidence:outside': 'bab8e165016b9e9a',
    'evidence:passages_collected': '965f93009ae50bbd',
    'evidence:plan_checked': '54ad932a43be1069',
    'evidence:search_done': '08f1431771e5553f',
    'evidence:subtask': 'c9d45ec5b5b870cf',
    'evidence:urls_dropped': '6769694b1cdd3765',
    'extraction:anchor_claims': '921366ed072bc1de',
    'extraction:anchor_claims:default_snap': 'a00a6409c94bd12f',
    'extraction:anchor_claims:ratios': '0e15ea91f1b7a4be',
    'extraction:constants': '9f92fb56c86e8a47',
    'extraction:data_differences': '78ab7545e8c690d1',
    'extraction:data_differences:tolerance': '1474d470ed10a2c9',
    'extraction:data_differences:tolerance_expression': '85d45ef70e77db5e',
    'extraction:rules:advice': 'e09aa48508b14536',
    'extraction:rules:arithmetic': '8e15e30d22c81efa',
    'extraction:rules:citations': '18b0761a9291de6d',
    'extraction:rules:dates': '658e10e0bf3e6e8d',
    'extraction:rules:empty': 'e09aa48508b14536',
    'extraction:rules:facts': 'de1872e4eb79cf28',
    'extraction:rules:hedged': 'e09aa48508b14536',
    'extraction:rules:many_items': '3575682e5715c04a',
    'extraction:rules:mixed': 'a86d1beb7d59f8fb',
    'extraction:rules:no_period': '8c7d3f4e5bfcfd40',
    'extraction:rules:none': 'e09aa48508b14536',
    'extraction:rules:number': 'e09aa48508b14536',
    'extraction:rules:number_only': 'e09aa48508b14536',
    'extraction:rules:quotes': '6c7a1dc06e00cbd8',
    'extraction:rules:s00': 'adf75bb1266f8e1e',
    'extraction:rules:s01': '6e7f42446cbaf7a9',
    'extraction:rules:s02': 'b1683c07b25acd68',
    'extraction:rules:s03': '815f35156327b8f0',
    'extraction:rules:s04': 'fa0144e7ad4155ea',
    'extraction:rules:s05': '08cd3760e6159924',
    'extraction:rules:s06': 'e2708de877543a3d',
    'extraction:rules:s07': '50f480eb1e6f8611',
    'extraction:rules:s08': '132466e804d9ae05',
    'extraction:rules:s09': '6eb69610bb4087e4',
    'extraction:rules:s10': '288d9584c19ac296',
    'extraction:rules:s11': '8a2eadb0214d2927',
    'extraction:rules:s12': 'aa4419e7c16c18a3',
    'extraction:rules:s13': 'a75aa7b7cb15c956',
    'extraction:rules:s14': '1fc6bcce95cdfbbb',
    'extraction:rules:s15': '662cd16571cb9ac2',
    'extraction:rules:s16': '40257301b4ee5981',
    'extraction:rules:s17': '33de4a522c6088ec',
    'extraction:rules:s18': '0a56997288a3d499',
    'extraction:rules:s19': '737e679038c154fa',
    'extraction:rules:s20': '6c7a1dc06e00cbd8',
    'extraction:rules:s21': 'e09aa48508b14536',
    'extraction:rules:s22': 'e09aa48508b14536',
    'extraction:rules:s23': '8004518bb97da048',
    'extraction:rules:s24': '53a9209a806a4ddc',
    'extraction:rules:s25': 'e09aa48508b14536',
    'extraction:rules:s26': '6ccc4c7338bed1b5',
    'extraction:rules:s27': 'e634275fd4b316c7',
    'extraction:rules:s28': '4832713d0e73a72c',
    'extraction:rules:s29': '3144b37b3cb29b24',
    'extraction:rules:s30': '28c2b7cda93b81ce',
    'extraction:rules:s31': '565b40675623bd73',
    'extraction:rules:s32': 'ffed86e55fdada5e',
    'extraction:rules:s33': 'dde58beb95b284b5',
    'extraction:rules:s34': 'e09aa48508b14536',
    'extraction:rules:s35': 'e09aa48508b14536',
    'extraction:rules:s36': 'e09aa48508b14536',
    'extraction:rules:s37': 'e09aa48508b14536',
    'extraction:rules:s38': 'e09aa48508b14536',
    'extraction:rules:s39': 'd6d18ae6fb42c814',
    'extraction:rules:s40': 'e09aa48508b14536',
    'extraction:rules:s41': '211b4210fb3e179b',
    'extraction:rules:s42': 'e09aa48508b14536',
    'extraction:rules:s43': 'e09aa48508b14536',
    'extraction:rules:s44': 'e09aa48508b14536',
    'extraction:rules:spaces': 'e09aa48508b14536',
    'extraction:rules:tower': 'f7ba59f3d9fa3d1a',
    'extraction:rules:two_sentences': 'feb46a7f5b5a1193',
    'extraction:rules:umlauts': '3344caf5c23c55dd',
    'extraction:rules:units': '1b08fbf59fde9506',
    'extraction:score:empty/fields': '1f80aca393edd3e3',
    'extraction:score:empty/missing': '3a03aaaccfccce2e',
    'extraction:score:empty/none': '75d05b3066963044',
    'extraction:score:empty/two': '0135fbc00faf5ea5',
    'extraction:score:invalid/fields': 'dfdd3a14bf0a979c',
    'extraction:score:invalid/missing': '4321ed365f339d8b',
    'extraction:score:invalid/none': '9f03da45281fd968',
    'extraction:score:invalid/two': '2313bba9e4fbb69d',
    'extraction:score:no_anchor': '3d0e6e0b6978f909',
    'extraction:score:none/fields': '1f80aca393edd3e3',
    'extraction:score:none/missing': '3a03aaaccfccce2e',
    'extraction:score:none/none': '75d05b3066963044',
    'extraction:score:none/two': '0135fbc00faf5ea5',
    'extraction:score:none_gold': 'e4350b4a7372cd2a',
    'extraction:score:overlap': 'bcf8e1855dabaa39',
    'extraction:score:perfect/fields': '1f3fcf1a2e6a310a',
    'extraction:score:perfect/missing': '6c6458f77f9f869f',
    'extraction:score:perfect/none': 'e4350b4a7372cd2a',
    'extraction:score:perfect/two': 'd4db78ac91211025',
    'extraction:score:spurious_dup/fields': 'ab316f87709cebf2',
    'extraction:score:spurious_dup/missing': 'd7e936ea964c6b99',
    'extraction:score:spurious_dup/none': 'e00de239e4c007f8',
    'extraction:score:spurious_dup/two': '52f39bdead9a16e0',
    'extraction:score:units/fields': 'dbe1a3f9fbc6f71a',
    'extraction:score:units/missing': '6787e2e0a2292db0',
    'extraction:score:units/none': '76d8e2a8cc819146',
    'extraction:score:units/two': 'cf7341246790008a',
    'extraction:score:wrong_data/fields': '1f3fcf1a2e6a310a',
    'extraction:score:wrong_data/missing': '6c6458f77f9f869f',
    'extraction:score:wrong_data/none': 'e4350b4a7372cd2a',
    'extraction:score:wrong_data/two': 'ba074b01b1980b53',
    'extraction:score:wrong_type/fields': '4755814fd82186e9',
    'extraction:score:wrong_type/missing': '524d220f7ffaec1b',
    'extraction:score:wrong_type/none': 'e745fe87c3d66215',
    'extraction:score:wrong_type/two': '8ba0995c8b287b55',
    'extraction:tidy_claims': 'de9c9c5efc0dcceb',
    'extraction:validate:empty': '4f53cda18c2baa0c',
    'extraction:validate:invalid': '8c875ac9991a8959',
    'extraction:validate:misc': '1922b06b2a0c496e',
    'extraction:validate:none': '4f53cda18c2baa0c',
    'extraction:validate:perfect': 'a683096011db3975',
    'extraction:validate:spurious_dup': '453a39b98df63598',
    'extraction:validate:units': 'a683096011db3975',
    'extraction:validate:wrong_data': 'a683096011db3975',
    'extraction:validate:wrong_type': 'a683096011db3975',
    'metrics:breakdown': 'b9be1614835d741a',
    'metrics:case_is_stable': '7dba4d8b0d6be81c',
    'metrics:case_table': 'aee486f0b8c0bec9',
    'metrics:compare': 'dd441555e6c974f4',
    'metrics:constants': 'a74cd8e1b355d005',
    'metrics:cost': '942d0730f0182a42',
    'metrics:errors': '68083aa7cc0162e7',
    'metrics:extraction_metrics': '2992f180fa6d9937',
    'metrics:is_right': '3c43f10eedfc7ff7',
    'metrics:match_metrics': '3a3d816967528115',
    'metrics:plan_metrics': '7bc154d2def1e5d0',
    'metrics:rate': '6950e0d280fb02b0',
    'metrics:repeat_lists': '144da25a4fcf5a6a',
    'metrics:research_metrics': '343870a861ef97f7',
    'metrics:rule_metrics': '06b8bc66cac4088d',
    'metrics:same_facts': 'abbf41b19efeddf5',
    'metrics:sign_test': '4473fb74704e3e85',
    'metrics:stability': 'd638e23bfeee85b4',
    'metrics:stability_report': '0f0b026f131e1067',
    'metrics:status': '643cb37212abcddb',
    'metrics:status:non_text': 'bcd768580d6390e9',
    'metrics:verification_metrics': 'e7abffe88d25363c',
    'metrics:wilson': '9e791772a8cc7fe8',
    'number_gate:check_line:fail': '70a03b1e3b51afaf',
    'number_gate:check_line:inconclusive': 'bcdb9fbec5b1376c',
    'number_gate:check_line:na': '12ae32cb1ec02d01',
    'number_gate:check_line:pass': 'c38fa9d8b7ed99e4',
    'number_gate:constants': '8c603ea286f4cd52',
    'number_gate:defang': '6f86ee094dafac10',
    'number_gate:gate_abstain:long': '4a355a805b063f09',
    'number_gate:gate_abstain:no_evidence': '6a4925feb867084b',
    'number_gate:gate_abstain:no_number': '42d9ed8a41d6d577',
    'number_gate:gate_abstain:plain': 'faffcc083443ef44',
    'number_gate:gate_abstain:single': '3e2e8c0c4b6a3844',
    'number_gate:gate_abstain_limits:long': 'f8d4cb34e01bcda0',
    'number_gate:gate_abstain_limits:no_evidence': '2a34cf40b0938314',
    'number_gate:gate_abstain_limits:no_number': 'b95fc1fa10c6ec7f',
    'number_gate:gate_abstain_limits:plain': 'be03a85e17de823f',
    'number_gate:gate_abstain_limits:single': '8cb1d3e210555e29',
    'number_gate:gate_check_line:fail': '70a03b1e3b51afaf',
    'number_gate:gate_check_line:inconclusive': 'bcdb9fbec5b1376c',
    'number_gate:gate_check_line:na': '3ad3e5352497ca15',
    'number_gate:gate_check_line:pass': 'c38fa9d8b7ed99e4',
    'number_gate:gate_evidence:long/fail': '3ea1f90b8cff4d0f',
    'number_gate:gate_evidence:long/inconclusive': 'bb3690f461242c0d',
    'number_gate:gate_evidence:long/na': 'bb5e84cdd3ad9ef1',
    'number_gate:gate_evidence:long/pass': 'd311f830995b15cf',
    'number_gate:gate_evidence:no_evidence/fail': '3fa15e7512ac1b38',
    'number_gate:gate_evidence:no_evidence/inconclusive': '9f4890f6744899e7',
    'number_gate:gate_evidence:no_evidence/na': '465df9ded5996dde',
    'number_gate:gate_evidence:no_evidence/pass': 'fffe938842a14d2d',
    'number_gate:gate_evidence:no_number/fail': '3fa15e7512ac1b38',
    'number_gate:gate_evidence:no_number/inconclusive': '9f4890f6744899e7',
    'number_gate:gate_evidence:no_number/na': '465df9ded5996dde',
    'number_gate:gate_evidence:no_number/pass': 'fffe938842a14d2d',
    'number_gate:gate_evidence:plain/fail': '67a0eacc9ef74ec4',
    'number_gate:gate_evidence:plain/inconclusive': '96ffca2d86783be1',
    'number_gate:gate_evidence:plain/na': '31c7282676f91c8e',
    'number_gate:gate_evidence:plain/pass': '1e2b495cf8bc9241',
    'number_gate:gate_evidence:single/fail': 'bfc1c65d50caf4ae',
    'number_gate:gate_evidence:single/inconclusive': 'd9630cf5b67ee170',
    'number_gate:gate_evidence:single/na': '75e5bf35571b8aa0',
    'number_gate:gate_evidence:single/pass': '1499486e984cc13d',
    'number_gate:gate_prepare:bad_style': '28a6b78d4042b98f',
    'number_gate:gate_prepare:blank_evidence': '5550f567bd07444e',
    'number_gate:gate_prepare:defang': '679ab4cf21085ab0',
    'number_gate:gate_prepare:empty_style': '13c25d7296eb492e',
    'number_gate:gate_prepare:exact': '57ff3b68a3332e5a',
    'number_gate:gate_prepare:long': '2c47f1e957f76a44',
    'number_gate:gate_prepare:missing': 'b86cc80885b8f8ca',
    'number_gate:gate_prepare:no_evidence': '2c763f7a74479b2d',
    'number_gate:gate_prepare:no_number': 'df425b15c197bf58',
    'number_gate:gate_prepare:none_evidence': '741f66987454e03a',
    'number_gate:gate_prepare:not_a_dict': 'aaebdac54a6eb9a4',
    'number_gate:gate_prepare:number_claim': '0b95f9dca449ab31',
    'number_gate:gate_prepare:plain': '01811d1b58f14599',
    'number_gate:gate_prepare:single': '30720fe87e3639dc',
    'number_gate:gate_record:bad_route': 'cdd40689597a62ee',
    'number_gate:gate_record:long/fail': '4b35cc392a434c93',
    'number_gate:gate_record:long/inconclusive': '2bef280b535e3bcd',
    'number_gate:gate_record:long/na': 'e84b9ebb2d8c69f8',
    'number_gate:gate_record:long/pass': 'ed449a1dc73a9f03',
    'number_gate:gate_record:no_evidence/fail': '3607fdf2b1ce5dad',
    'number_gate:gate_record:no_evidence/inconclusive': '2883159c8bb5c183',
    'number_gate:gate_record:no_evidence/na': 'c0976d9684122dec',
    'number_gate:gate_record:no_evidence/pass': '6adac47d81e8d6c9',
    'number_gate:gate_record:no_number/fail': 'c6bf2b0e69bc6dc8',
    'number_gate:gate_record:no_number/inconclusive': 'bd140293ceeaa114',
    'number_gate:gate_record:no_number/na': '9fcca88afc5f7148',
    'number_gate:gate_record:no_number/pass': '8e86650b789cd9ea',
    'number_gate:gate_record:plain/fail': '867f1bea1857f7b6',
    'number_gate:gate_record:plain/inconclusive': 'f6638cd7d3dac343',
    'number_gate:gate_record:plain/na': 'fc4075cbbc2e2a97',
    'number_gate:gate_record:plain/pass': '61848b7a64f3776a',
    'number_gate:gate_record:single/fail': '1376f3aa81fe225d',
    'number_gate:gate_record:single/inconclusive': 'bf547abcde5a62c1',
    'number_gate:gate_record:single/na': 'b8030ab5eca9e6d9',
    'number_gate:gate_record:single/pass': '8da408efd312c6aa',
    'number_gate:gate_record_limits:long/fail': '8e0cb99e1381e305',
    'number_gate:gate_record_limits:long/inconclusive': 'b7e55f7fb5554448',
    'number_gate:gate_record_limits:long/na': 'dcdd232e257b7bde',
    'number_gate:gate_record_limits:long/pass': '9ebcaab94ce671a1',
    'number_gate:gate_record_limits:no_evidence/fail': '9e2b506cf75c4654',
    'number_gate:gate_record_limits:no_evidence/inconclusive': '2377b989344d8a0b',
    'number_gate:gate_record_limits:no_evidence/na': 'eae5e9a3467ae13a',
    'number_gate:gate_record_limits:no_evidence/pass': '515c1fbbbf9f0419',
    'number_gate:gate_record_limits:no_number/fail': '78cd2da63634a9fc',
    'number_gate:gate_record_limits:no_number/inconclusive': 'c9737ede86560ba1',
    'number_gate:gate_record_limits:no_number/na': 'b3ad6cde9b4bbf1e',
    'number_gate:gate_record_limits:no_number/pass': '4412242e04d3e1ae',
    'number_gate:gate_record_limits:plain/fail': 'eafb56b8cde8ee49',
    'number_gate:gate_record_limits:plain/inconclusive': '4a6ae5b5911395f3',
    'number_gate:gate_record_limits:plain/na': '93b7dc22a73a80fe',
    'number_gate:gate_record_limits:plain/pass': 'ca8fab1cb654d322',
    'number_gate:gate_record_limits:single/fail': '10111bc629eb9b7c',
    'number_gate:gate_record_limits:single/inconclusive': 'cdcfe9c92e1e1502',
    'number_gate:gate_record_limits:single/na': '0f28ba2386746996',
    'number_gate:gate_record_limits:single/pass': '92251e3fd942be2e',
    'number_gate:limits_of:bad_route': 'cdd40689597a62ee',
    'number_gate:limits_of:long/fail': '93a4cf2a7ea2a1f3',
    'number_gate:limits_of:long/inconclusive': '3dc587012ce26423',
    'number_gate:limits_of:long/na': '93a4cf2a7ea2a1f3',
    'number_gate:limits_of:long/pass': '93a4cf2a7ea2a1f3',
    'number_gate:limits_of:no_evidence/fail': 'eb2363fc0dbf4fe2',
    'number_gate:limits_of:no_evidence/inconclusive': 'eb2363fc0dbf4fe2',
    'number_gate:limits_of:no_evidence/na': 'eb2363fc0dbf4fe2',
    'number_gate:limits_of:no_evidence/pass': 'eb2363fc0dbf4fe2',
    'number_gate:limits_of:no_number/fail': '6320f743254aaa4e',
    'number_gate:limits_of:no_number/inconclusive': '6320f743254aaa4e',
    'number_gate:limits_of:no_number/na': '6320f743254aaa4e',
    'number_gate:limits_of:no_number/pass': '6320f743254aaa4e',
    'number_gate:limits_of:plain/fail': '42739df899968144',
    'number_gate:limits_of:plain/inconclusive': '8289e278ff030468',
    'number_gate:limits_of:plain/na': '42739df899968144',
    'number_gate:limits_of:plain/pass': '42739df899968144',
    'number_gate:limits_of:single/fail': '63bd3683f1a0f266',
    'number_gate:limits_of:single/inconclusive': 'bc03969330d51e44',
    'number_gate:limits_of:single/na': '63bd3683f1a0f266',
    'number_gate:limits_of:single/pass': '63bd3683f1a0f266',
    'number_gate:run_number_check:0': 'd3cf482aba1b9e9d',
    'number_gate:run_number_check:1': '7118b2ed85e971f8',
    'number_gate:run_number_check:2': '9c4e3e64889551f8',
    'number_gate:run_number_check:3': 'f403bfbfa3fae402',
    'number_gate:run_number_check:4': '2c8e3a1ec35362ba',
    'number_gate:run_number_check:5': '7aee6d5e5fbdafaf',
    'number_gate:run_number_check:long_detail': '9bf1a0a05a1bb214',
    'number_gate:run_number_check:no_stream': '543786c805f4658d',
    'verification:constants': 'fe074329c31c7648',
    'verification:experts': '030bee37f1864092',
    'verification:experts:default_copy': '180c67426bd12add',
    'verification:sequence': '8bc96b87878a9a8d',
    'verification:tally:all_refuted': '6e43075658d68934',
    'verification:tally:all_unclear': '1046d76910af40b5',
    'verification:tally:below_half': 'a7aff60b9a5b8ca4',
    'verification:tally:empty_dict': '046ae6f5d20b2d6e',
    'verification:tally:empty_list': '655bc0a1e41d7b59',
    'verification:tally:half_exact': '0703edecb1725e79',
    'verification:tally:majority': '45e4d641e2aec4a2',
    'verification:tally:mixed_shapes': '4b469ac1e13023b0',
    'verification:tally:no_side': '5bd6ae08d231e786',
    'verification:tally:none': '655bc0a1e41d7b59',
    'verification:tally:number': '655bc0a1e41d7b59',
    'verification:tally:one_refuted_case': '78d3a8a0574433c5',
    'verification:tally:one_supported': 'c000fa735d818e24',
    'verification:tally:string': '655bc0a1e41d7b59',
    'verification:tally:tie': '08c31f13905aa592',
    'verification:tally:tie_with_unclear': 'f277ad60b1e05c09',
    'verification:tally:tuple': '9e4401987f7170ae',
    'verification:tally:unknown_word': '1046d76910af40b5',
}


class Characterization(unittest.TestCase):
    def test_every_result_is_as_before_the_cleanup(self):
        """Example: each key of the corpus (a function and its input) gives the digest taken before step 2 of T-15; a changed key is named."""
        got = {name: digest(value) for name, value in corpus().items()}
        self.assertEqual(sorted(got), sorted(DIGESTS))
        self.assertEqual({k: v for k, v in got.items() if DIGESTS[k] != v}, {})

    def test_the_corpus_is_the_same_on_every_run(self):
        """Example: two runs give the same digests (nothing in the corpus depends on the clock or on set order)."""
        self.assertEqual({k: digest(v) for k, v in corpus().items()}, {k: digest(v) for k, v in corpus().items()})

    def test_the_corpus_has_the_edge_cases_it_claims(self):
        """Example: the corpus reaches an error message and a swallowed failure, so a digest of it can fail for those too."""
        got = corpus()
        self.assertEqual(got["number_gate:gate_prepare:bad_style"]["error"], ["ValueError", "style must be one of cops, single, not 'jury'"])
        self.assertIsNone(got["evidence:search_done"]["bad_hit"]["outcome"]["value"])
        self.assertTrue(got["evidence:search_done"]["hits"]["events"])


if __name__ == "__main__":
    if "--print" in sys.argv:
        print("DIGESTS = {")
        for key, value in sorted(corpus().items()):
            print("    %r: %r," % (key, digest(value)))
        print("}")
    else:
        unittest.main()
