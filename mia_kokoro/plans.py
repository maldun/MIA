# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Plans of research questions (ui/REQUIREMENTS_CORE.md 13b ST10 to ST13).

The two forms of a plan, the checks of a typed plan, and the scoring of a plan
against what a good plan for the question must have.

A free plan (research.decompose):
  {"subquestions": [{"id", "question", "query"}], "needs_calculation": bool,
   "single": bool}
A typed plan (ST10):
  {"steps": [{"id", "op", "attribute", "entity"} | {"id", "op", "args": [..]}],
   "answer": "#n"}
  ops: lookup (attribute of an entity or of the result #n of an earlier step) and,
  done by code, difference, compare, weekday, days_between, years_between, add_days

The gold of a case (what code can test about a plan):
  {"lookups": [min, max],          how many lookups a good plan has
   "cover": [[alternatives], ...], every group needs one of its alternatives
                                   somewhere in the plan (the words of the question
                                   that must not get lost)
   "must_not": [phrases],          none of them may be asked (a known drift: "the
                                   name of the Tarn Museum")
   "verbatim": true,               a single free lookup keeps the question's words
   "dependent": true,              a lookup needs the result of another (typed plans
                                   can say so)
   "ops": ["difference", ...]}     operations the answer needs (typed plans; for free
                                   plans only whether a calculation is needed is
                                   checked)
"""

import itertools
import re
from typing import Any

from .json_types import Json, is_dict, is_list
from .plans_constants import (
    CODE_OPS,
    DEFAULT_LOOKUPS,
    OPS,
    REDUNDANT_SHARE,
    STOP_WORDS,
)

__all__ = [
    "CODE_OPS",
    "OPS",
    "is_typed",
    "plan_items",
    "score_plan",
    "typed_problems",
]

# the checks of a score that decide "ok"
_CHECKS = (
    "n_ok",
    "coverage_ok",
    "drift_ok",
    "redundancy_ok",
    "verbatim_ok",
    "structure_ok",
    "dependent_ok",
    "ops_ok",
    "calculation_ok",
)


def _words(text: Any) -> set[str]:
    found = re.findall(r"[^\W_]+", str(text).casefold())
    return {w for w in found if w not in STOP_WORDS and len(w) > 1}


def _plain(text: Any) -> str:
    return " ".join(re.findall(r"[^\W_]+", str(text).casefold()))


def is_typed(plan: Any) -> bool:
    """True for a plan with a list of steps."""
    return is_dict(plan) and is_list(plan.get("steps"))


def _typed_item(step: Json) -> Json:
    op = step.get("op")
    if op == "lookup":
        entity = str(step.get("entity", ""))
        return {
            "id": step.get("id"),
            "kind": "lookup",
            "op": op,
            "text": f"{step.get('attribute', '')} of {entity}",
            "refs": [entity] if entity.startswith("#") else [],
        }
    given = step.get("args")
    args = [str(a) for a in given] if is_list(given) else []
    return {
        "id": step.get("id"),
        "kind": "op",
        "op": op,
        "text": f"{op} {' '.join(args)}",
        "refs": [a for a in args if a.startswith("#")],
    }


def _free_item(sub: Json) -> Json:
    return {
        "id": sub.get("id"),
        "kind": "lookup",
        "op": "lookup",
        "text": f"{sub.get('question', '')} {sub.get('query', '')}",
        "question": str(sub.get("question", "")),
        "refs": [],
    }


def plan_items(plan: Any) -> list[Json]:
    """The items of a free or a typed plan; [] for anything else.

    An item is {"id", "kind": lookup | op, "text", "refs": [#n], "op"}.
    """
    if is_typed(plan):
        return [_typed_item(step) for step in plan["steps"] if is_dict(step)]
    if is_dict(plan) and is_list(plan.get("subquestions")):
        return [_free_item(sub) for sub in plan["subquestions"] if is_dict(sub)]
    return []


def _step_refs(position: int, step: Json, problems: list[str]) -> list[Any]:
    """The references of a step with a known operation; adds what it lacks."""
    op = step["op"]
    if op == "lookup":
        for key in ("attribute", "entity"):
            if not str(step.get(key, "")).strip():
                problems.append(f"step {position}: a lookup needs an {key}")
        entity = step.get("entity", "")
        return [step["entity"]] if str(entity).startswith("#") else []
    args = step.get("args")
    if not is_list(args) or len(args) != OPS[op]:
        problems.append(f"step {position}: {op} needs {OPS[op]} arguments")
        return []
    return [str(a) for a in args if str(a).startswith("#")]


def _referred(ref: Any, seen: list[int]) -> bool:
    match = re.fullmatch(r"#(\d+)", ref)
    return bool(match) and int(match.group(1)) in seen


def _step_problems(
    position: int, step: Any, seen: list[int], problems: list[str]
) -> None:
    """Checks one step; a step with a known operation joins the seen ones."""
    if not is_dict(step):
        problems.append(f"step {position} is not an object")
        return
    if step.get("id") != position:
        problems.append(
            f"step {position} has id {step.get('id')!r} (ids must run 1, 2, 3 ...)"
        )
    op = step.get("op")
    if op not in OPS:
        problems.append(f"step {position}: unknown operation {op!r}")
        return
    for ref in _step_refs(position, step, problems):
        if not _referred(ref, seen):
            problems.append(
                f"step {position}: {ref!r} refers to a step that does not come before"
            )
    seen.append(position)


def _inputs(step: Json) -> Any:
    if step.get("op") == "lookup":
        return [step.get("entity")]
    return step.get("args") or []


def _reached(steps: list[Any], start: int) -> set[int]:
    """The steps the answer depends on: walk back from it."""
    reached: set[int] = set()
    todo = [start]
    while todo:
        n = todo.pop()
        if n in reached or not 1 <= n <= len(steps) or not is_dict(steps[n - 1]):
            continue
        reached.add(n)
        for ref in _inputs(steps[n - 1]):
            found = re.fullmatch(r"#(\d+)", str(ref))
            if found:
                todo.append(int(found.group(1)))
    return reached


def _answer_problems(answer: Any, steps: list[Any], seen: list[int]) -> list[str]:
    match = re.fullmatch(r"#(\d+)", str(answer))
    if not match or int(match.group(1)) not in seen:
        return ["the answer must be the result of a step (#n)"]
    # every step must lead to the answer
    reached = _reached(steps, int(match.group(1)))
    return [f"step {n} is not used by the answer" for n in seen if n not in reached]


def typed_problems(plan: Any) -> list[str]:
    """Problems of the structure of a typed plan (empty list = sound)."""
    if not is_typed(plan):
        return ["not a typed plan"]
    steps: list[Any] = plan["steps"]
    if not steps:
        return ["no steps"]
    problems: list[str] = []
    seen: list[int] = []
    for position, step in enumerate(steps, 1):
        _step_problems(position, step, seen, problems)
    return problems + _answer_problems(plan.get("answer"), steps, seen)


def _redundant(items: list[Json]) -> list[str] | None:
    lookups = [i for i in items if i["kind"] == "lookup"]
    for a, b in itertools.combinations(lookups, 2):
        wa, wb = _words(a["text"]), _words(b["text"])
        if wa and wb and len(wa & wb) / len(wa | wb) >= REDUNDANT_SHARE:
            return [a["text"], b["text"]]
    return None


def _text_score(items: list[Json], lookups: list[Json], gold: Json) -> Json:
    """What holds for every form of plan: number, words, drift, redundancy."""
    text = _plain(" ".join(i["text"] for i in items))
    low, high = gold.get("lookups", DEFAULT_LOOKUPS)
    missing = [
        group
        for group in gold.get("cover", [])
        if not any(_plain(alt) in text for alt in group)
    ]
    drift = [p for p in gold.get("must_not", []) if _plain(p) in text]
    duplicate = _redundant(items)
    return {
        "lookups": len(lookups),
        "n_ok": low <= len(lookups) <= high,
        "coverage_ok": not missing,
        "missing": missing,
        "drift_ok": not drift,
        "drift": drift,
        "redundancy_ok": duplicate is None,
        "duplicate": duplicate,
    }


def _typed_score(plan: Any, items: list[Json], lookups: list[Json], gold: Json) -> Json:
    problems = typed_problems(plan)
    wanted = set(gold.get("ops", []))
    done = {i["op"] for i in items if i["kind"] == "op"}
    return {
        "structure_ok": not problems,
        "problems": problems,
        "dependent_ok": (
            any(i["refs"] for i in lookups) if gold.get("dependent") else None
        ),
        "ops_ok": wanted <= done if wanted else None,
        "calculation_ok": None,
    }


def _free_score(plan: Json, gold: Json) -> Json:
    calculation = None
    if "ops" in gold:
        wanted = any(op in CODE_OPS for op in gold.get("ops", []))
        calculation = bool(plan.get("needs_calculation")) == wanted
    return {
        "structure_ok": None,
        "dependent_ok": None,
        "ops_ok": None,
        "calculation_ok": calculation,
    }


def score_plan(plan: Any, gold: Json, question: Any) -> Json:
    """The score of a plan against the gold of its case."""
    items = plan_items(plan)
    if not items:
        return {"ok": False, "shape": False}
    typed = is_typed(plan)
    lookups = [i for i in items if i["kind"] == "lookup"]
    score: Json = {"shape": True, "typed": typed}
    score.update(_text_score(items, lookups, gold))
    verbatim = None
    if gold.get("verbatim") and not typed and len(lookups) == 1:
        verbatim = _plain(items[0]["question"]) == _plain(question)
    score["verbatim_ok"] = verbatim
    if typed:
        score.update(_typed_score(plan, items, lookups, gold))
    else:
        score.update(_free_score(plan, gold))
    score["ok"] = all(score[k] is not False for k in _CHECKS)
    return score
