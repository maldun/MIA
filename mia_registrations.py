"""
MIA's registrations with the core (G-V4.KOKORO prototype, finding 6): the functions of her speech rules, her review steps and her
paper reader for the library nodes, and the two evaluation targets that score
what only MIA has, text_rules (behaviour.py) and digest (persona and the skill digest). The core imports none of these modules; MIA's wiring hands the Registry of registry() to
the Core and the Harness (web_app.py, tools/eval.py), as any agent hands its own. The two targets are the bodies they had in Harness, with `h` for the harness.
"""
import json
import os

try:
    from . import behaviour, common_operations, digest_score, paper_reader, persona, record_tables, review_steps_core, skill_digest
    from .storage import TableSet
except ImportError:  # used as plain script / in tests
    import behaviour
    import common_operations
    import digest_score
    import paper_reader
    import persona
    import record_tables
    import review_steps_core
    import skill_digest
    from storage import TableSet

# MIA's shipped library nodes (rule.speech.*, code.apply_rules) call her function through the toolbox's process-wide table `ops.call`; the entries are seeded
# without a registry in hand, and the protected tests/acceptance/test_skill_binding.py builds `Toolbox(library, is_owner, events)` with no functions of an agent and runs them,
# so her function must be in that table when her module is loaded (T-06 checked: a Toolbox cannot be handed her functions without an edit of that test). Not a registration with
# a Core: a Core hears only the Registry it is handed. It goes with a protected change that gives that test's Toolbox `mia_agent.functions()`.
common_operations.FUNCTIONS.update(behaviour.FUNCTIONS)


# MIA's chat function: web_app.py (and the replay of a converted chat run) binds the real one per run; this placeholder makes the name known to the shipped node
# code.converse and fails with a clear text where nobody bound it. It is in FUNCTIONS like behaviour's, but not in the registry the Core is built with, so the
# runner's check of a chat skill without the app's binding keeps refusing as it did (TC-KOK-011 reference of the cut).
converse = common_operations.app_built("converse")
common_operations.FUNCTIONS["converse"] = converse


def tables():
    """MIA's tables as the TableSet list she hands to every Storage that touches them (the layer has no default, D-973)"""
    return [record_tables.table_set(TableSet)]


def text_rules(h, case, variant, suite):
    """the behaviour rules (behaviour.py) on a text: which rules fire, what the repair makes of it, what remains, and that repairing twice changes nothing more"""
    text, gold, rules = case["input"]["text"], case["gold"], variant.get("rules")
    found = behaviour.check_text(text, rules)
    repaired = behaviour.repair_text(text, rules)
    score = {"expected": sorted(gold["rules"]), "found": found["rules"], "remaining": repaired["remaining"], "repaired": repaired["text"],
             "idempotent": behaviour.repair_text(repaired["text"], rules)["text"] == repaired["text"],
             "remaining_ok": sorted(repaired["remaining"]) == sorted(gold.get("remaining", [])),
             "repair_ok": (repaired["text"] == gold["repaired"]) if "repaired" in gold else None,
             "matches_ok": (sorted(v["match"] for v in found["violations"]) == sorted(gold["matches"])) if "matches" in gold else None}
    score["ok"] = bool(score["found"] == score["expected"] and score["remaining_ok"] and score["idempotent"] and score["repair_ok"] is not False and score["matches_ok"] is not False)
    return ("pass" if score["ok"] else "fail"), {"score": score}


def digest(h, case, variant, suite):
    """the production SkillDigestStep (never a copy of its prompt) on the pin, scored by digest_score.py with the labels of the owner (G-V3.CHAT T-04, note eval-target-note.md);
    every call carries the model of the pin, the options of the step with the seed, temperature and context length of the pin (REQ-EVL-012, 013) and no tool (REQ-CHA-048)"""
    try:      # harness is imported here, not at the top: it is the module that asks for these targets
        from .harness import SuiteError, read_reference
    except ImportError:
        from harness import SuiteError, read_reference
    model, pin = h.core.runner.model, h.pin or {}
    fixed = {k: pin[k] for k in ("seed", "temperature", "num_ctx") if k in pin}            # the pin wins over the options of the step; num_ctx whichever model is current

    def call(messages, options=None):
        args = {"model": pin["name"], "options": {**(options or {}), **fixed}} if pin else {}
        reply = model.chat(messages, **args)
        return reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
    text = suite.target.get("persona")
    if text is None:
        text = persona.read_persona(suite.target["persona_file"]) if suite.target.get("persona_file") else ""
    data = dict(case["input"])
    if data.get("result_ref"):                                           # REQ-EVL-014, 015: read and checked before the first model call
        data["result"] = read_reference(data["result_ref"], case["id"], os.path.dirname(os.path.abspath(__file__)))
    step = skill_digest.SkillDigestStep(call, persona=text, with_options=True)
    asks = {"summary": lambda: step.summary(data["result"]), "failed": lambda: step.failure(data["reason"]), "stopped": lambda: step.stopped(data["reason"])}
    if data.get("kind") not in asks:
        raise SuiteError("%s: the case %s has the kind '%s' (summary, failed or stopped)" % (suite.name, case["id"], data.get("kind")))
    try:
        output = asks[data["kind"]]()
    except Exception as exc:                                             # a model that raises is a case that failed to answer, not a harness error
        return "error:no_output", {"error": "%s: %s" % (type(exc).__name__, exc)}
    if not isinstance(output, str) or not output.strip():
        return "error:no_output", {"output": output}
    score = digest_score.score_digest(dict(case, input=data), output, _labels(suite))
    return score["status"], {"output": output, "score": score}


def _labels(suite):
    """the labels of the owner for this suite (eval/labels/<suite>.jsonl next to eval/suites, or the path of the target); none is no label, the harness never writes them"""
    path = suite.target.get("labels") or (os.path.join(suite.path, os.pardir, os.pardir, "labels", suite.name + ".jsonl") if suite.path else None)
    if not path or not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as fp:
        return [json.loads(line) for line in fp if line.strip()]


def parts(parts_class):
    """MIA's AgentParts: `parts_class` is agent_registry.AgentParts (handed in, so that this module is the only one that knows both sides)"""
    return parts_class("mia", functions={**behaviour.FUNCTIONS, **review_steps_core.FUNCTIONS, **paper_reader.FUNCTIONS},
                       targets=lambda h: {"text_rules": lambda *a: text_rules(h, *a), "digest": lambda *a: digest(h, *a)})


def registry():
    """the Registry of MIA's parts, for the Core and the Harness of her process (the core has no default agent)"""
    try:
        from .agent_registry import AgentParts, Registry
    except ImportError:
        from agent_registry import AgentParts, Registry
    return Registry([parts(AgentParts)])
