"""The equivalence of G-V4.BUILDER on the real pinned models (A-295, protected after the plan gate): TC-CGB-024 (REQ-CGB-028, REQ-CGB-029),
stage 4, the suite EV-builder_equiv (78 cases). Runs only when asked: MIA_BUILDER_EQUIV=1 (it uses the shared Ollama server for about
1.5 hours; tell the running sessions first, CLAUDE.md). MIA_BUILDER_EQUIV_SELECT narrows the cases by tags, e.g. "req:REQ-CGB-029" or a case id.

Conditions (TR-BUILDER-004): the owner's host, Ollama at OLLAMA_HOST (default http://127.0.0.1:11434) holding MP-light and MP-full at the
digests of eval-spec.md, num_ctx 8192, temperature 0, thinking off; the oracle is spike C at 3bebc69f (tests/helpers/builder_oracle).
- REQ-CGB-029 cases: the oracle on the real model reproduces the accepted proposals of the marked run named in the case.
- REQ-CGB-028 cases: the builder's checked list (context_builder.checked on the real model) equals the oracle's, accepted and refused.
Every case is logged to eval/runs/builder_equiv__<UTC time>.jsonl with the pins, digests and commit. A case that differs is re-run once in a
fresh process (MIA_BUILDER_EQUIV_SELECT=<its id>); only a difference that stays counts (TR-BUILDER-004).
Run with: MIA_BUILDER_EQUIV=1 /home/maldun/prog/Python/venvs/mia312/bin/python tests/acceptance/test_builder_equivalence.py"""
import datetime
import json
import os
import subprocess
import unittest

from builder_common import REPO, builder
from markers import mark
import builder_fixtures as fx

PINS = {"MP-light": ("gemma4:12b-it-qat", "38044be4f923e5a55264ed7df4eaac2676651a905f735197c504045140c02bd3"),
        "MP-full": ("gemma4:26b", "001e5dafc3c77684c2307ebc6ab8e336e10c9b18eca52acf547d72fc83c3ca8c")}
SUITE = os.path.join(REPO, "eval", "suites", "builder_equiv", "cases.jsonl")
HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")


class OllamaChat:
    """the real model behind the IF-103 interface the builder uses: chat(messages, schema, model, options) -> {"message": the parsed reply}"""

    def __init__(self, client):
        self.client = client

    def chat(self, messages, schema=None, model="MP-light", options=None):
        options = dict(options or {})
        think = options.pop("think", False)
        reply = self.client.chat(model=PINS[model][0], messages=messages, format=schema, stream=False, options=options, think=think)
        return {"message": json.loads(reply["message"]["content"])}


def cases():
    wanted = [w for w in os.environ.get("MIA_BUILDER_EQUIV_SELECT", "").split(",") if w]
    every = [json.loads(line) for line in open(SUITE, encoding="utf-8")]
    return [c for c in every if all(w == c["id"] or w in c["tags"] for w in wanted)]


@unittest.skipUnless(os.environ.get("MIA_BUILDER_EQUIV") == "1", "stage 4: set MIA_BUILDER_EQUIV=1 on the owner's host (real models, about 1.5 h)")
class Equivalence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import ollama
        cls.client = ollama.Client(host=HOST)
        held = {m["model"]: m["digest"] for m in cls.client.list()["models"]}
        cls.digests = {pin: held.get(name) for pin, (name, _) in PINS.items()}
        cls.commit = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        cls.log = os.path.join(REPO, "eval", "runs", "builder_equiv__%s.jsonl" % stamp)
        cls.o1, cls.odf, _ = fx.oracle()

    def write(self, row):
        with open(self.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(row, commit=self.commit, digests=self.digests, host=HOST)) + "\n")

    def oracle_build(self, text, kind, pin):
        self.o1.MODEL = PINS[pin][0]                       # option_df reads option1.MODEL as well
        return (self.o1 if kind == "items" else self.odf).build(text)

    @mark.req("REQ-CGB-028", "REQ-CGB-029")
    def test_the_builder_gives_option_1s_proposals_on_the_pinned_models(self):
        """TC-CGB-024: every selected case of EV-builder_equiv is equal; the pins are held at the digests of eval-spec.md.
        Example: Citation.txt, items, MP-light: context_builder.checked(...)["items"] equals option1.build(...) in accepted and refused."""
        # Given the pinned models at their digests and the selected cases
        for pin, (name, digest) in PINS.items():
            self.assertEqual(self.digests[pin], digest, "%s (%s) is not held at the pinned digest" % (pin, name))
        docs = fx.sample_documents()
        differing = []
        for case in cases():
            inp = case["input"]
            text = docs[inp["document"]]
            with self.subTest(case=case["id"]):
                # When the oracle (and, for REQ-CGB-028, the builder) run on the real model, warm (A-298: the first request after a model load
                # gives other wording, D-884; a case may follow a case of the other pin, which reloads the model)
                builder().warm_up(OllamaChat(self.client), inp["pin"])
                want = self.oracle_build(text, inp["kind"], inp["pin"])
                if "req:REQ-CGB-029" in case["tags"]:
                    marked = json.load(open(os.path.join(fx.ORACLE_DIR, inp["marked_run"]), encoding="utf-8"))
                    equal = want["accepted"] == marked["accepted"]
                else:
                    got = builder().checked(text, OllamaChat(self.client), model=inp["pin"])["items" if inp["kind"] == "items" else "definitions"]
                    equal = got["accepted"] == want["accepted"] and [r["item"] for r in got["refused"]] == [r["item"] for r in want["refused"]]
                self.write({"case": case["id"], "equal": equal, "pin": inp["pin"], "kind": inp["kind"], "accepted": len(want["accepted"])})
                # Then the two lists are equal
                if not equal:
                    differing.append(case["id"])
                self.assertTrue(equal, "%s differs; re-run it once in a fresh process (MIA_BUILDER_EQUIV_SELECT=%s)" % (case["id"], case["id"]))


if __name__ == "__main__":
    unittest.main()
