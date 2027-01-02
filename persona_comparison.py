"""Persona comparison (G-V4.CTXQUALITY, A-415): the same light model answers each case once with the whole persona sheet and once with the
entries of the graph lookup; two judges compare the answers (REQ-CTQ-060 to 065).

Only entries in the state "confirmed" reach a prompt (REQ-CTQ-060). A checkpoint after each answer run lets a stopped comparison continue
(REQ-CTQ-064); pauses keep the shared model server usable (REQ-CTQ-065)."""
import hashlib
import json
import os
import time

try:
    import persona_judges as pj
    import review_comparison as rc
except ImportError:      # imported as part of the package
    from . import persona_judges as pj
    from . import review_comparison as rc

LIGHT_OPTIONS = {"temperature": 0.7, "seed": 7}      # the same on both arms
ARMS = ("sheet", "graph")
CHECKPOINT = "checkpoint.json"


def load_cases(path, role="agent"):
    """cases of a JSON file; every case needs a split; the holdout is for the owner only (REQ-CTQ-061)"""
    with open(path, encoding="utf-8") as fh:
        cases = json.load(fh)
    for case in cases:
        if case.get("split") not in ("dev", "holdout"):
            raise rc.Refused("case %s has no split \"dev\" or \"holdout\"" % case.get("id"))
        if case["split"] == "holdout" and role != "owner":
            raise rc.Refused("case %s is a holdout case: only the owner runs it" % case["id"])
    return cases


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


class _Paced:
    """counts every server call and sleeps after it, so the judge modules stay ignorant of pauses"""

    def __init__(self, server, pause, long_pause, every, sleep):
        self.server, self.pause, self.long_pause, self.every, self.sleep = server, pause, long_pause, every, sleep
        self.count = 0

    def chat(self, model, digest, options, schema, prompt):
        reply = self.server.chat(model, digest, options, schema, prompt)
        self.count += 1
        seconds = self.long_pause if self.count % self.every == 0 else self.pause
        if seconds:
            self.sleep(seconds)
        return reply


def _majority(graph_preferred, sheet_preferred, graph_verdict, sheet_verdict):
    """one verdict in the words of the pair judge: graph_verdict if graph wins more cases, sheet_verdict if the sheet does, else tie"""
    if graph_preferred > sheet_preferred:
        return graph_verdict
    return sheet_verdict if sheet_preferred > graph_preferred else "tie"


class PersonaComparison:
    def __init__(self, server, cases, entries, voice_text, lookup, checkpoint_dir, pause=0, long_pause=0, every=20, sleep=time.sleep):
        self.cases, self.voice_text, self.lookup = cases, voice_text, lookup
        self.confirmed = [e for e in entries if e.get("state") == "confirmed"]
        self.checkpoint_dir = checkpoint_dir
        self.server = _Paced(server, pause, long_pause, every, sleep)

    def _digests(self):
        digests = {"voice": _digest(self.voice_text), "entries": _digest(self.confirmed),
                   "pin": _digest([rc.MP_LIGHT, LIGHT_OPTIONS])}
        digests.update({"case:%s" % c["id"]: _digest(c) for c in self.cases})
        return digests

    def _load(self, digests):
        path = os.path.join(self.checkpoint_dir, CHECKPOINT)
        if not os.path.exists(path):
            return {}
        with open(path, encoding="utf-8") as fh:
            saved = json.load(fh)
        changed = sorted(k for k in set(saved["digests"]) | set(digests) if saved["digests"].get(k) != digests.get(k))
        if changed:
            raise rc.Refused("the inputs changed since the checkpoint: %s" % ", ".join(changed))
        return saved["runs"]

    def _save(self, digests, runs):
        # temp file and replace: a stop in the middle of the write must never leave a broken checkpoint
        os.makedirs(self.checkpoint_dir, exist_ok=True)
        path = os.path.join(self.checkpoint_dir, CHECKPOINT)
        with open(path + ".tmp", "w", encoding="utf-8") as fh:
            json.dump({"digests": digests, "runs": runs}, fh, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(path + ".tmp", path)

    def _persona(self, arm, turns):
        entries = self.confirmed if arm == "sheet" else self.lookup(self.confirmed, turns)
        return self.voice_text + "\n" + "\n".join(e["text"] for e in entries if e.get("state") == "confirmed")

    def _answer(self, case, arm):
        answers = []
        for n, turn in enumerate(case["turns"]):
            history = "".join("User: %s\nAnswer: %s\n" % (t, a) for t, a in zip(case["turns"], answers))
            prompt = ("Persona:\n%s\n\nConversation so far:\n%sUser: %s\nAnswer as the persona, in character."
                      % (self._persona(arm, case["turns"][:n + 1]), history, turn))
            answers.append(self.server.chat(rc.MP_LIGHT["model"], rc.MP_LIGHT["digest"], dict(LIGHT_OPTIONS), None, prompt))
        return "\n".join(answers)

    def run(self, progress=None, should_stop=None):
        digests = self._digests()
        runs = self._load(digests)
        total = 2 * len(self.cases)
        for case in self.cases:
            for arm in ARMS:
                key = "%s|%s" % (case["id"], arm)
                if key in runs:
                    continue
                if should_stop and should_stop():
                    return {"outcome": "stopped", "done": len(runs)}
                runs[key] = self._answer(case, arm)
                self._save(digests, runs)
                if progress:
                    progress(len(runs), total)
        return self._judge(runs)

    def _judge(self, runs):
        by_id = {e["id"]: e for e in self.confirmed}
        rows, with_only, without_only = [], 0, 0
        graph_first = {"first": 0, "second": 0}       # graph first: "first" means the graph answer is preferred
        graph_second = {"first": 0, "second": 0}
        for case in self.cases:
            judged = [by_id[i] for i in case["expected"] + list(case.get("hidden", ())) if i in by_id]
            row = {"id": case["id"]}
            for arm in ARMS:
                verdicts = pj.shows_verdict(self.server, judged, runs["%s|%s" % (case["id"], arm)]) if judged else {}
                row[arm] = {"shown": [i for i in case["expected"] if verdicts.get(i, {}).get("shown")],
                            "leaked": [i for i in case.get("hidden", ()) if verdicts.get(i, {}).get("shown")]}
            sheet_answer, graph_answer = runs["%s|sheet" % case["id"]], runs["%s|graph" % case["id"]]
            row["pair_graph_first"] = pj.pair_verdict(self.server, graph_answer, sheet_answer)
            row["pair_graph_second"] = pj.pair_verdict(self.server, sheet_answer, graph_answer)
            rows.append(row)
            if row["pair_graph_first"] in graph_first:
                graph_first[row["pair_graph_first"]] += 1
            if row["pair_graph_second"] in graph_second:
                graph_second[row["pair_graph_second"]] += 1
            if not case["expected"]:
                continue        # nothing to count for this case
            counts = {arm: set(case["expected"]) <= set(row[arm]["shown"]) for arm in ARMS}
            with_only += counts["graph"] and not counts["sheet"]
            without_only += counts["sheet"] and not counts["graph"]
        pair_a = _majority(graph_first["first"], graph_first["second"], "first", "second")
        pair_b = _majority(graph_second["second"], graph_second["first"], "second", "first")
        result = rc.decide(with_only, without_only, pair_a, pair_b)
        result.update({"cases": rows, "record": {"model": rc.MP_LIGHT["model"], "digest": rc.MP_LIGHT["digest"], "options": dict(LIGHT_OPTIONS)}})
        return result
