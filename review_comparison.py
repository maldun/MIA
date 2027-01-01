"""Review comparison, part 1 (G-V4.CTXQUALITY S1, N-4.3): the frozen corpus and the gold findings.

A corpus holds copyrighted texts, so it is stored only below the state folder, never in the repository.
The gold review is left out of it: comparing a review with its own source would be circular (HR-008).
"""
import hashlib
import json
import math
import os
import random
import threading

try:
    import review_judges as rj
except ImportError:      # imported as part of the package
    from . import review_judges as rj

DEFAULT_STATE_ROOT = "~/.local/state/mia-live"
# MP-light (eval-spec.md): the model of every review run
MP_LIGHT = {"model": "gemma4:12b-it-qat", "digest": "sha256:38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3"}
ALPHA = 0.05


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
    """one finding per line; blank lines and lines starting with # (comments, question headings) are skipped; the owner writes the list, a model never does"""
    with open(path, encoding="utf-8") as fh:
        findings = [s for s in (line.strip() for line in fh) if s and not s.startswith("#")]
    if not findings:
        raise Refused("the gold findings list %s is empty" % path)
    return findings


def sign_test_p(with_only, without_only):
    """exact two-sided binomial p at 0.5 over the discordant findings"""
    n = with_only + without_only
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(with_only, without_only) + 1))
    return min(1.0, 2 * tail / 2 ** n)


def decide(with_only, without_only, pair_a, pair_b):
    """pair_a: verdict with the with output first; pair_b: verdict with the without output first"""
    p = sign_test_p(with_only, without_only)
    prefers_with = (pair_a == "first") + (pair_b == "second")
    prefers_without = (pair_a == "second") + (pair_b == "first")
    if with_only == without_only == 0:
        if prefers_with == 2 or prefers_without == 2:
            return {"outcome": "not decided", "p": p,
                    "reason": "no discordant coverage finding, but both pair verdicts prefer the %s output" % ("with" if prefers_with else "without")}
        return {"outcome": "no difference", "p": p, "reason": "no discordant finding and the pair verdicts do not agree on one output"}
    if p >= ALPHA:
        return {"outcome": "not decided", "p": p, "reason": "p = %.4f is not below %s (%d with only, %d without only)" % (p, ALPHA, with_only, without_only)}
    favoured, against = ("with", prefers_without) if with_only > without_only else ("without", prefers_with)
    if against:
        return {"outcome": "not decided", "p": p,
                "reason": "p = %.4f, but a pair verdict prefers the %s output" % (p, "without" if favoured == "with" else "with")}
    return {"outcome": "better" if favoured == "with" else "worse", "p": p, "reason": ""}


def _digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class Comparison:
    def __init__(self, name, questions, corpus, gold, graphs, review_run, server, with_graph="ctx.devops", seed=7):
        self.name, self.questions, self.corpus, self.gold = name, questions, corpus, gold
        self.graphs, self.review_run, self.server = graphs, review_run, server
        self.with_graph, self.seed = with_graph, seed
        self.stopped = False
        self.runs = []      # kept so that a failed or stopped job still has the finished runs

    def _refuse_gold(self):
        gold_doi, gold_sha = _doi(self.gold.get("doi")), self.gold.get("sha256")

        def is_gold(item):
            return bool(gold_doi and _doi(item.get("doi")) == gold_doi) or bool(gold_sha and item.get("sha256") == gold_sha)
        graph = self.graphs[self.with_graph]
        if any(is_gold(s) for s in graph.get("sources", [])):
            raise Refused("the gold review is a source of graph %s v%s" % (self.with_graph, graph["version"]))
        for work in self.corpus["works"]:
            if is_gold(work):
                raise Refused("the gold review is a work of the corpus: %s" % work["name"])

    def run(self, progress=None, should_stop=None):
        self._refuse_gold()
        self.stopped = False
        runs, total = [], 2 * len(self.questions)
        self.runs = runs
        for qid, text in self.questions.items():
            for condition, graph in (("with", self.with_graph), ("without", None)):
                if should_stop and should_stop():
                    self.stopped = True
                    return self._record(runs, {})
                result = self.review_run(text, graph, self.corpus)
                runs.append({"question": qid, "condition": condition, **result})
                if progress:
                    progress(len(runs), total)
        return self._record(runs, {qid: self._judge(qid, runs) for qid in self.questions})

    def _judge(self, qid, runs):
        by = {r["condition"]: r for r in runs if r["question"] == qid}
        for condition in ("with", "without"):
            if by[condition]["ended_by"] != "complete":
                return {"outcome": "not decided", "pairs": [], "coverage": {},
                        "reason": "review run ended at its budget: %s" % by[condition]["ended_by"]
                        if str(by[condition]["ended_by"]).startswith("budget") else
                        "%s review run did not complete: %s" % (condition, by[condition]["ended_by"])}
        out_with, out_without = by["with"]["output"], by["without"]["output"]
        coverage = {f: {"with": rj.coverage_verdict(self.server, f, out_with), "without": rj.coverage_verdict(self.server, f, out_without)}
                    for f in self.gold["findings"]}
        with_only = sum(c["with"]["verdict"] == "covered" and c["without"]["verdict"] != "covered" for c in coverage.values())
        without_only = sum(c["without"]["verdict"] == "covered" and c["with"]["verdict"] != "covered" for c in coverage.values())
        try:
            first = rj.pair_verdict(self.server, out_with, out_without)
            second = rj.pair_verdict(self.server, out_without, out_with)
        except ValueError as err:
            return {"outcome": "not decided", "pairs": [], "coverage": coverage, "reason": "invalid pair reply: %s" % err}
        decision = decide(with_only, without_only, first["verdict"], second["verdict"])
        return {"outcome": decision["outcome"], "reason": decision["reason"], "p": decision["p"], "with_only": with_only, "without_only": without_only,
                "pairs": [{"order": "with_first", **first}, {"order": "without_first", **second}], "coverage": coverage}

    def _record(self, runs, questions):
        versions = runs[0]["versions"] if runs else {}
        inputs = {"corpus_digest": self.corpus["digest"], "gold_digest": _digest("\n".join(self.gold["findings"])),
                  "graphs": {self.with_graph: self.graphs[self.with_graph]["version"]},
                  "pipeline": versions.get("pipeline", ""), "skills": versions.get("skills", {}),
                  "models": {"light": MP_LIGHT["digest"], "judge": rj.MP_JUDGE["digest"]},
                  "seeds": {"comparison": self.seed, "judge": rj.JUDGE_OPTIONS["seed"]}}
        return {"runs": runs, "questions": questions, "inputs": inputs}


def draw_sample(verdicts, seed, size=20):
    """The owner's sample: all verdicts if few, else coverage and pair in proportion (largest remainder, total exactly size)."""
    if len(verdicts) <= size:
        return {"seed": seed, "ids": [v["id"] for v in verdicts]}
    groups = {}
    for v in verdicts:
        groups.setdefault(v["kind"], []).append(v["id"])
    kinds = sorted(groups)
    shares = {k: size * len(groups[k]) / len(verdicts) for k in kinds}
    take = {k: int(shares[k]) for k in kinds}
    # hand the remaining places to the biggest fractions; ties go to the bigger group, then the name
    for k in sorted(kinds, key=lambda k: (shares[k] - take[k], len(groups[k]), k), reverse=True)[:size - sum(take.values())]:
        take[k] += 1
    rng = random.Random(seed)       # never the global state: the same seed must draw the same sample
    ids = []
    for k in kinds:
        ids += rng.sample(groups[k], take[k])
    return {"seed": seed, "ids": ids}


class Agreement:
    """The owner's ratings of the sample against the judge (REQ-CTQ-025 to 027)."""
    MAX_LENIENT = 2

    def __init__(self, rows):
        self.rows = {r["id"]: r for r in rows}
        self.owner = {}
        self.corrections = []

    def rate(self, id, owner, date):
        if id not in self.rows:
            raise KeyError(id)
        if id in self.owner and self.owner[id] != owner:
            self.corrections.append({"id": id, "old": self.owner[id], "new": owner, "date": date})
        self.owner[id] = owner

    def report(self):
        # Gap: pair rows are kept as opaque strings; how the owner rates a pair verdict is decided later.
        # A pair disagreement is therefore neither stricter nor lenient.
        stricter = lenient = 0
        disagreements = []
        for id, owner in self.owner.items():
            judge = self.rows[id]["judge"]
            if judge == owner:
                continue
            disagreements.append({"id": id, "judge": judge, "owner": owner})
            stricter += judge == "not covered" and owner == "covered"
            lenient += judge == "covered" and owner == "not covered"
        return {"stricter": stricter, "lenient": lenient, "disagreements": disagreements,
                "corrections": list(self.corrections), "trusted": lenient <= self.MAX_LENIENT}

    def shown(self, outcomes):
        if not self.owner:
            text = "waiting for the owner's sample"
        elif not self.report()["trusted"]:
            text = "judge not trusted"
        else:
            return dict(outcomes)
        return {q: text for q in outcomes}


def coverage_id(question, index, condition):
    return "%s|cov|%d|%s" % (question, index, condition)


def pair_id(question, order):
    return "%s|pair|%s" % (question, order)


def sample_rows(record):
    """every verdict of the record as a row of the owner's sample: {"id", "kind", "judge"}"""
    rows = []
    for qid, q in record.get("questions", {}).items():
        for index, cells in enumerate(q.get("coverage", {}).values()):
            rows += [{"id": coverage_id(qid, index, c), "kind": "coverage", "judge": cells[c]["verdict"]} for c in ("with", "without")]
        rows += [{"id": pair_id(qid, p["order"]), "kind": "pair", "judge": p["verdict"]} for p in q.get("pairs", [])]
    return rows


def agreement_for(record, sample, ratings):
    """Agreement over the sampled rows with the stored ratings [{"id", "owner", "date"}] applied in order"""
    wanted = set(sample["ids"])
    agreement = Agreement([r for r in sample_rows(record) if r["id"] in wanted])
    for r in ratings:
        agreement.rate(r["id"], r["owner"], r["date"])
    return agreement


def _line(text):
    return " ".join(str(text).split())


def render_report(record, agreement=None, sample=None, note=None):
    questions, inputs = record.get("questions", {}), record.get("inputs", {})
    rules = {q: v["outcome"] for q, v in questions.items()}
    shown = agreement.shown(rules) if agreement else {q: "waiting for the owner's sample" for q in rules}
    out = ["# Review comparison", ""]
    if note:
        out += [note, ""]
    out += ["## Outcomes", ""]
    if not questions:
        out += ["No question was judged (%d review runs finished)." % len(record.get("runs", [])), ""]
    for qid, q in questions.items():
        out += ["### %s" % qid, "", "- outcome shown: %s" % shown[qid], "- outcome by the rule: %s" % q["outcome"], "- reason: %s" % (_line(q.get("reason")) or "-")]
        out += ["- pair verdict (%s): %s: %s" % (p["order"], p["verdict"], _line(p["reason"])) for p in q.get("pairs", [])]
        for finding, cells in q.get("coverage", {}).items():
            out.append("- finding: %s" % _line(finding))
            out += ["  - %s: %s, quote: \"%s\"" % (c, cells[c]["verdict"], _line(cells[c].get("quote", ""))) for c in ("with", "without")]
        out.append("")
    out += ["## Inputs", ""]
    for key, value in inputs.items():
        out.append("- %s: %s" % (key, json.dumps(value, sort_keys=True, ensure_ascii=False)))
    out += ["", "## Owner's sample", ""]
    if sample:
        out += ["- seed: %s" % sample["seed"], "- ids: %s" % ", ".join(sample["ids"])]
    else:
        out.append("No sample drawn yet.")
    out += ["", "## Agreement", ""]
    if agreement and agreement.owner:
        rep = agreement.report()
        out += ["- rated: %d" % len(agreement.owner), "- judge stricter than the owner: %d" % rep["stricter"],
                "- judge more lenient than the owner: %d" % rep["lenient"], "- judge trusted: %s" % ("yes" if rep["trusted"] else "no")]
        out += ["- disagreement %s: judge %s, owner %s" % (d["id"], d["judge"], d["owner"]) for d in rep["disagreements"]]
        out += ["- correction %s: %s -> %s on %s" % (c["id"], c["old"], c["new"], c["date"]) for c in rep["corrections"]]
    else:
        out.append("waiting for the owner's sample")
    return "\n".join(out) + "\n"


def write_report(record, folder, name, agreement=None, sample=None, note=None, state_root=None):
    """write `<name>.json` and `<name>.md` below the state folder; returns the path of the .md (reports hold copyrighted quotes)"""
    root = os.path.expanduser(state_root or DEFAULT_STATE_ROOT)
    if not _inside(folder, root):
        raise Refused("a report is stored only below the state folder %s, not at %s" % (os.path.realpath(root), folder))
    folder = os.path.realpath(folder)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, name + ".json"), "w", encoding="utf-8") as fh:
        json.dump(record, fh, ensure_ascii=False, indent=1, sort_keys=True)
    path = os.path.join(folder, name + ".md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render_report(record, agreement, sample, note))
    return path


class Job:
    """a comparison in a daemon thread; `notify(kind, name, link)` is called once, whatever the ending"""

    def __init__(self, comparison, notify, progress, folder, state_root):
        self.comparison, self.notify, self.progress = comparison, notify, progress
        self.folder, self.state_root = folder, state_root
        self.state, self.record, self.error = "running", {"runs": [], "questions": {}, "inputs": {}}, ""
        self.report_link = "no report folder given" if folder is None else os.path.join(os.path.realpath(os.path.expanduser(folder)), comparison.name + ".md")
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._work, daemon=True)

    def stop(self):
        self._stop.set()

    def join(self, timeout=None):
        self._thread.join(timeout)

    def _work(self):
        final = "ended"
        try:
            self.record = self.comparison.run(progress=self.progress, should_stop=self._stop.is_set)
            if self.comparison.stopped:
                final = "stopped"
        except Exception as err:          # any ending must still notify the owner
            final, self.error = "failed", "%s: %s" % (type(err).__name__, err)
            try:
                self.record = self.comparison._record(self.comparison.runs, {})
            except Exception:
                self.record = {"runs": list(self.comparison.runs), "questions": {}, "inputs": {}}
        if self.folder is not None:
            try:
                note = "Ended as: %s." % final + (" Error: %s" % self.error if self.error else "")
                self.report_link = write_report(self.record, self.folder, self.comparison.name, note=note, state_root=self.state_root)
            except Exception as err:
                self.error = (self.error + "; " if self.error else "") + "report not written: %s" % err
        self.state = final
        self.notify(final, self.comparison.name, self.report_link)


def start_job(comparison, notify, progress=None, folder=None, state_root=None):
    job = Job(comparison, notify, progress, folder, state_root)
    job._thread.start()
    return job
