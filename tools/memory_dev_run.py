"""Dev run of the skill memory_write on the DEV cases of the memory sample (T-04, D-78): feedback for the implementer, never a decision (the holdout decides, in Verify).

  ~/prog/Python/venvs/mia312/bin/python tools/memory_dev_run.py [--pin MP-light|MP-tiny] [--repeats 3] [--log FILE]

--pin takes model name and digest from the pin table of specs/mia/eval-spec.md and the options from the configuration key of that profile (llm_options_light,
llm_options_tiny); a server digest that differs from the pin stops the run (G-V4.TINY T-03: the informative run on MP-tiny, D-810 (5)). Needs Ollama with that model. Lines of the sample whose split is not the chosen one are skipped before they are parsed: by default (dev) holdout content is never read or printed.
  --split holdout --verifier   the decision run of AC-24 (A-12): ONLY for the independent verifier in a fresh session, never for the implementer; it needs the flag --verifier
                               and prints the verdict of the rule (at least 9 of 11 cases right and a Wilson 95 % lower bound of 0.5; a failing run is repeated once with fresh repeats)
Per case and repeat a fresh store is used; update cases are seeded with the record they replace (named in the proposal after "replaces:"); cases whose source is not the
user's own message go through MemoryRecords.remember, which refuses them before the model is asked. A stored record matches an expected one when the kind is equal and at
least half of the expected words occur in it (a rough feedback measure, the owner's labels are the truth). Prints a table per case and totals; the raw predictions go to the log.
"""
import argparse
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LINK = tempfile.mkdtemp()
os.symlink(REPO, os.path.join(_LINK, "MIA"))
sys.path.insert(0, _LINK)
sys.path.insert(0, os.path.join(REPO, "deploy"))

from ollama import Client                                # noqa: E402
from MIA.config import default_path                      # noqa: E402
from MIA.core import Core                                # noqa: E402
from MIA.library import Library                          # noqa: E402
from MIA.pipeline_model import OllamaModel              # noqa: E402
from MIA.memory_records import MemoryRecords, MemoryRefused, _words    # noqa: E402
from MIA.storage import Storage                          # noqa: E402
from MIA.mia_registrations import registry as mia_registry, tables as mia_tables  # noqa: E402
from MIA.storage_files import FileBackend                # noqa: E402
from MIA.ollama_remote import ollama_url                 # noqa: E402
from preflight_agent import pins_from                    # noqa: E402  (the one parser of the pin table)

SAMPLE = os.path.join(REPO, "specs", "mia", "eval-drafts", "memory_sample.jsonl")
EVAL_SPEC = os.path.join(REPO, "specs", "mia", "eval-spec.md")
PIN_OPTIONS = {"MP-light": "llm_options_light", "MP-tiny": "llm_options_tiny"}      # the configuration key of each pin's profile
SPLITS = {"dev": re.compile(r'"split":\s*"dev"'), "holdout": re.compile(r'"split":\s*"holdout"')}
REPLACES = re.compile(r"^(.*?)\s*\(replaces:\s*(.*?)\)\s*$")


def dev_cases(sample=SAMPLE, split="dev"):
    with open(sample, encoding="utf-8") as fp:
        return [json.loads(line) for line in fp if SPLITS[split].search(line)]


def pinned_model(spec, pin, cfg):
    """(model name, digest, options) of `pin`: name and digest from the pin table of `spec`, the options from the configuration key of its profile"""
    found = pins_from(Path(spec)).get(pin)
    if pin not in PIN_OPTIONS or found is None:
        raise ValueError("unknown pin %s (known: %s)" % (pin, ", ".join(sorted(PIN_OPTIONS))))
    return found["model"], found["digest"], cfg.get(PIN_OPTIONS[pin])


def digest_matches(pinned, served):
    """the server's digest is the pin's (a prefix of either, without "sha256:")"""
    pinned, served = (pinned or "").replace("sha256:", ""), (served or "").replace("sha256:", "")
    return bool(pinned and served) and (pinned.startswith(served) or served.startswith(pinned))


def case_right(runs):
    """a case is right when the majority of its repeats stored every wanted record and, where nothing was wanted, nothing at all (extra records next to a wanted one are the owner's labelling question)"""
    good = sum(1 for r in runs if r["hits"] == r["expected"] and (r["expected"] > 0 or r["extra"] == 0))
    return good * 2 > len(runs)


def wilson_low(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5) / (1 + z * z / n)


def expected_of(case):
    """[(kind, text, replaced text or None)]"""
    out = []
    for item in case["proposal"]:
        match = REPLACES.match(item["text"])
        out.append((item["kind"], match.group(1) if match else item["text"], match.group(2) if match else None))
    return out


def matches(kind, text, want_kind, want_text):
    words = _words(want_text)
    return kind == want_kind and bool(words) and len(words & _words(text)) / len(words) >= 0.5


def run_case(core, case, work):
    storage = Storage(FileBackend(tempfile.mkdtemp(dir=work)), tables=mia_tables())
    memory = MemoryRecords(storage)
    seeded = {}
    for kind, _text, old in expected_of(case):
        if old:
            seeded[old] = memory.add("anna", "seed", [{"kind": "fact", "text": old}], "user")[0]
    before = set(storage.ids("memory"))
    text = "\n".join(turn["text"] for turn in case["turns"])
    calls = []

    def ask(message, known):
        result = core.run("memory_write", {"text": message, "known": known})
        calls.append(result.seconds)
        if result.status != "done":
            raise RuntimeError(result.error)
        return result.answer.get("records", [])

    refused = False
    try:
        memory.remember("anna", "m1", text, case["source_kind"], ask)
    except MemoryRefused:
        refused = True
    stored = [storage.get("memory", i)["doc"] for i in storage.ids("memory") if i not in before]
    expected = expected_of(case)
    hit = [any(matches(d["kind"], d["text"], k, t) for d in stored) for k, t, _old in expected]
    extra = [d for d in stored if not any(matches(d["kind"], d["text"], k, t) for k, t, _old in expected)]
    replaced_ok = [storage.get("memory", seeded[old])["doc"]["status"] == "replaced" for _k, _t, old in expected if old]
    return {"id": case["id"], "category": case["category"], "refused": refused, "calls": len(calls), "seconds": round(sum(calls), 1), "expected": len(expected),
            "hits": sum(hit), "extra": len(extra), "replaced_ok": replaced_ok, "stored": [[d["kind"], d["text"]] for d in stored]}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pin", choices=sorted(PIN_OPTIONS), default="MP-light", help="the model pin of eval-spec.md (default MP-light)")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--split", choices=sorted(SPLITS), default="dev")
    parser.add_argument("--verifier", action="store_true", help="required for --split holdout: I am the independent verifier, not the implementer")
    parser.add_argument("--sample", default=SAMPLE, help="the memory sample (default: the one of this checkout); only its dev lines are read")
    parser.add_argument("--cfg", default=default_path(REPO))
    parser.add_argument("--log", default=os.path.join(tempfile.gettempdir(), "memory_write_dev_run.jsonl"))
    args = parser.parse_args()
    with open(args.cfg) as fp:
        cfg = json.load(fp)
    name, pinned_digest, options = pinned_model(EVAL_SPEC, args.pin, cfg)
    client = Client(host=ollama_url(cfg))
    chosen = (name, options)              # every profile of the skill resolves to the pinned model, as memory_write in tiny mode does (REQ-RUN-059)
    model = OllamaModel(client, lambda p: chosen, lambda: chosen, keep_alive=cfg.get("keep_alive"))
    work = tempfile.mkdtemp()
    core = Core(os.path.join(REPO, "skills"), Library(os.path.join(REPO, "library"), os.path.join(work, "user"), os.path.join(work, "library.sqlite")), work, model=model,
                registry=mia_registry())
    digest = None
    try:
        digest = next((m.get("digest") for m in client.list().get("models", []) if name in (m.get("model"), m.get("name"))), None)
    except Exception:
        pass
    if not digest_matches(pinned_digest, digest):
        sys.exit("%s: the server has %s with digest %s, the pin says %s: stop (agent-app-implement, a pin mismatch)" % (args.pin, name, digest, pinned_digest))
    if args.split == "holdout" and not args.verifier:
        parser.error("the holdout is run by the independent verifier only (add --verifier if that is you, in a fresh session)")
    cases = dev_cases(args.sample, args.split)
    version = re.search(r"^version:\s*(\d+)", open(os.path.join(REPO, "skills", "memory_write.md"), encoding="utf-8").read(), re.M).group(1)
    print("skill memory_write v%s, pin %s, model %s (digest %s), options %s, %d %s cases, %d repeats, started %s"
          % (version, args.pin, name, (digest or "?")[:12], json.dumps(options), len(cases), args.split, args.repeats, time.strftime("%Y-%m-%d %H:%M")))
    rows = []
    for case in cases:
        runs = [run_case(core, case, work) for _ in range(args.repeats)]
        rows.append((case, runs))
        stable = len({json.dumps(sorted(r["stored"])) for r in runs}) == 1
        print("%-8s %-12s expected %d  hits %s  extra %s  %s%s" % (case["id"], case["category"], runs[0]["expected"], [r["hits"] for r in runs], [r["extra"] for r in runs],
                                                              "refused before the model" if runs[0]["refused"] else "", "" if stable else "  (differs between repeats)"))
    with open(args.log, "w", encoding="utf-8") as fp:
        for case, runs in rows:
            fp.write(json.dumps({"case": case["id"], "runs": runs}, ensure_ascii=False) + "\n")
    runs = [r for _c, rs in rows for r in rs]
    expected, hits = sum(r["expected"] for r in runs), sum(r["hits"] for r in runs)
    quiet = [r for r in runs if r["expected"] == 0]
    replaced = [x for r in runs for x in r["replaced_ok"]]
    print("\nrecall %d/%d (%.0f %%)   extra records %d   in the %d runs that expect nothing: %d stored   replaced right %d/%d   refused before the model %d runs   model seconds %.0f"
          % (hits, expected, 100.0 * hits / max(1, expected), sum(r["extra"] for r in runs), len(quiet), sum(r["extra"] for r in quiet), sum(replaced), len(replaced),
             sum(r["refused"] for r in runs), sum(r["seconds"] for r in runs)))
    right = sum(case_right(rs) for _c, rs in rows)
    low = wilson_low(right, len(rows))
    print("cases right (majority of repeats): %d of %d, Wilson 95 %% lower bound %.2f" % (right, len(rows), low))
    if args.split == "holdout":
        passed = len(rows) > 0 and right / len(rows) >= 0.8 and low >= 0.5
        print("AC-24 (a) rule (>= 80 %% right and lower bound >= 0.5): %s%s" % ("PASS" if passed else "FAIL", "" if passed else " (re-run once with fresh repeats, never more)"))
        print("raw predictions: %s (holdout run: the stored texts are in the log, do not copy them into prompts or cases)" % args.log)
    else:
        print("raw predictions: %s (feedback on the dev cases only, not a decision)" % args.log)


if __name__ == "__main__":
    main()
