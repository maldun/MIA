# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The evaluation harness (ui/REQUIREMENTS_CORE.md 9, EL2 to EL5).

It runs a *suite* of cases against a target (the hard checks, a pipeline of the
library), records what happened and how much it cost, and reports the numbers of
metrics.py. A change to a prompt, a pipeline, a check or a model is judged by running
the same suite before and after and comparing, not by a feeling.

  eval/suites/<name>/suite.json    {"name", "description",
                                    "target": {"kind": "checks" | "pipeline", ...}}
  eval/suites/<name>/cases.jsonl   one case per line: {"id", "tags": [...],
                                    "claim" | "input": ..., "truth": true | false,
                                    "expect": "pass" | "fail" | "open" | ...,
                                    "note": "why"}

`truth` says whether the claim is actually correct (the verifier metrics: false passes,
coverage ...), `expect` the exact behaviour a regression wants (a near match must stay
`open`). A *variant* is what changes between runs: the skill, a pinned pipeline version,
the model; its name is part of the saved file. Runs are saved as JSON lines in
`data/eval/`.

The parts: harness_suite.py (suites and cases), harness_web.py (the recorded web),
harness_records.py (saved runs, judges), harness_report.py (reports).
"""

import copy
import json
import os
import time
from collections.abc import Callable
from typing import Any

from . import (
    checks,
    converted_run,
    eval_platform,
    extraction,
    metrics,
    plans,
    research_score,
    web_tools,
)
from .harness_constants import (
    CASE_KEYS,
    EXPECTATIONS,
    FILLER,
    INPUT_KEY,
    JUDGE_KAPPA_MIN,
    MAX_OUTPUT_CHARS,
    MODEL_PROFILES,
    PERCENT,
    PIN_KEYS,
    RUN_SIGNATURE,
    SEARXNG_FIXTURE_URL,
    SECONDS_DIGITS,
    STATUSES,
    WORST_CASES,
)
from .harness_records import (
    Run,
    judge_counts,
    latest_run,
    load_calibrations,
    load_run,
    mark_judge_verdicts,
    require_same_cases,
)
from .harness_report import (
    extractor_lines,
    format_compare,
    match_lines,
    planner_lines,
    report_text,
    research_lines,
    share,
    verifier_lines,
)
from .harness_suite import (
    InputReferenceError,
    Suite,
    SuiteError,
    case_input,
    read_reference,
    read_suite,
    sample_cases,
    suite_sha1,
)
from .harness_web import (
    FixtureResponse,
    FixtureWebSession,
    fixture_checks,
    fixture_tools,
)
from .json_types import Json, is_dict, is_list

__all__ = [
    "CASE_KEYS",
    "EXPECTATIONS",
    "FILLER",
    "INPUT_KEY",
    "JUDGE_KAPPA_MIN",
    "MAX_OUTPUT_CHARS",
    "SEARXNG_FIXTURE_URL",
    "STATUSES",
    "CountingModel",
    "FixtureResponse",
    "FixtureWebSession",
    "Harness",
    "InputReferenceError",
    "Run",
    "Suite",
    "SuiteError",
    "case_input",
    "checks",
    "converted_run",
    "eval_platform",
    "extraction",
    "fixture_checks",
    "fixture_tools",
    "format_compare",
    "format_report",
    "judge_counts",
    "latest_run",
    "list_suites",
    "load_calibrations",
    "load_run",
    "load_suite",
    "mark_judge_verdicts",
    "metrics",
    "plans",
    "read_reference",
    "require_same_cases",
    "research_score",
    "sample_cases",
    "suite_sha1",
    "web_tools",
]

# a target: (case, variant, suite) -> (status, output)
Target = Callable[[Json, Json, Suite], tuple[Any, Any]]


# --- what the kinds of suite ask of a case ----------------------------------------


def _text_rules_problem(label: str, case: Json) -> str | None:
    gold: Any = case.get("gold")
    if is_dict(gold) and is_list(gold.get("rules")):
        return None
    return (
        f"{label}: a text_rules case needs 'gold' with a list 'rules' (maybe empty) "
        "and optionally 'repaired', 'remaining', 'matches'"
    )


def _is_gold_claim(claim: Any) -> bool:
    return is_dict(claim) and bool(claim.get("type")) and bool(claim.get("anchor"))


def _extraction_problem(label: str, case: Json) -> str | None:
    gold: Any = case.get("gold")
    if not is_list(gold) or not all(_is_gold_claim(g) for g in gold):
        return (
            f"{label}: an extraction case needs 'gold', a list (maybe empty) of "
            "claims with 'type' and 'anchor'"
        )
    given: Any = case.get("input")
    if is_dict(given) and any(g["anchor"] not in given.get("text", "") for g in gold):
        return f"{label}: every gold anchor must be a verbatim part of the input text"
    return None


_GOLD_CHECKS = {"text_rules": _text_rules_problem, "extraction": _extraction_problem}


def load_suite(folder: str) -> Suite:
    """A suite from its folder.

    Raises:
        SuiteError: with every problem found.
    """
    return read_suite(folder, _GOLD_CHECKS)


def list_suites(root: str, holdout: bool = False) -> list[Suite | SuiteError]:
    """The suites of a folder, a broken one as its SuiteError.

    The folders *.holdout stay unread unless holdout=True (REQ-EVL-002, D-166: Verify
    only).
    """
    suites: list[Suite | SuiteError] = []
    if not os.path.isdir(root):
        return suites
    for name in sorted(os.listdir(root)):
        if not holdout and name.endswith(".holdout"):
            continue
        if os.path.isfile(os.path.join(root, name, "suite.json")):
            try:
                suites.append(load_suite(os.path.join(root, name)))
            except SuiteError as exc:
                suites.append(exc)
    return suites


# --- the report -------------------------------------------------------------------


def _rule_percent(rate: Json) -> str:
    return "n/a" if rate["rate"] is None else f"{PERCENT * rate['rate']:.0f}%"


def _rule_row(name: str, row: Json) -> str:
    return (
        f"   {name!s:<28} {int(row['tp']):5d} {int(row['fp']):5d} "
        f"{int(row['fn']):5d}   {_rule_percent(row['precision'])} / "
        f"{_rule_percent(row['recall'])}"
    )


def _rule_lines(records: list[Json], worst: int) -> list[str]:
    """The numbers of a suite of behaviour rules."""
    rm = metrics.rule_metrics(records)
    if not rm["texts"]:
        return []
    lines = [
        "",
        f"as behaviour rules, on {int(rm['texts'])} texts:",
        f"   {'rule':<28} {'right':>5} {'false':>5} {'missed':>5}   precision / recall",
    ]
    lines += [_rule_row(name, row) for name, row in rm["rules"].items()]
    return [
        *lines,
        "   clean texts left alone      "
        + share(rm["clean_ok"])
        + "   <- a false alarm otherwise",
        "   repairs as expected         " + share(rm["repair_ok"]),
        "   what cannot be repaired     " + share(rm["remaining_ok"]),
        "   repair is idempotent        " + share(rm["idempotent"]),
    ]


_SECTIONS = (
    match_lines,
    verifier_lines,
    extractor_lines,
    _rule_lines,
    planner_lines,
    research_lines,
)


def format_report(run: Run, worst: int = WORST_CASES) -> str:
    """The report of a run as text; `worst` wrong cases are listed per part."""
    return report_text(run, worst, _SECTIONS)


# --- the models of a run ----------------------------------------------------------


def _chars(message: Json) -> int:
    return len(str(message.get("content", "")))


class CountingModel:
    """Wraps the model of a Core and counts calls and characters.

    About 4 characters make a token; the harness reads the counts per case.
    """

    def __init__(self, model: Any) -> None:
        """Start the counts of the wrapped model at zero."""
        self.model = model
        self.calls, self.chars_in, self.chars_out = 0, 0, 0

    def chat(self, messages: list[Json], **kwargs: Any) -> Any:
        """The reply of the wrapped model, counted."""
        reply = self.model.chat(messages, **kwargs)
        self.calls += 1
        self.chars_in += sum(_chars(m) for m in messages)
        self.chars_out += len(str(reply))
        return reply

    def snapshot(self) -> tuple[int, int, int]:
        """(calls, characters sent, characters received) so far."""
        return self.calls, self.chars_in, self.chars_out


class _PinnedChat:
    """The model of a run on the converted path.

    The pin decides the model, its seed and temperature reach every call
    (REQ-EVAL-003), the profile of the skill is not used, the same call the old runner
    makes with `_pinned`.
    """

    def __init__(self, model: Any, pin: Json) -> None:
        self.model, self.pin = model, pin

    def chat(
        self,
        messages: Any,
        schema: Any = None,
        model: Any = None,
        profile: Any = None,
        options: Json | None = None,
        **more: Any,
    ) -> Any:
        options = dict(
            options or {}, seed=self.pin["seed"], temperature=self.pin["temperature"]
        )
        return self.model.chat(
            messages,
            schema=schema,
            model=self.pin["name"],
            profile=None,
            options=options,
            **more,
        )


# --- the run ----------------------------------------------------------------------


def _apply_variant(skill: Json, variant: Json) -> None:
    """The variant's pipeline and model instead of the skill file's."""
    if variant.get("pipeline"):
        skill["pipeline"] = variant["pipeline"]
    model: Any = variant.get("model")
    if model:
        key = "profile" if model in MODEL_PROFILES else "name"
        skill["model"] = {key: model}


def _apply_budget(skill: Json, variant: Json) -> None:
    if variant.get("budget"):
        skill["budget"] = dict(skill["budget"], **variant["budget"])


def _no_answer(result: Any, error: Any) -> tuple[str, Json] | None:
    """The outcome of a run that gave no table as its answer, else None."""
    if result.status == "done" and is_dict(result.answer):
        return None
    why = result.status if result.status != "done" else "no_answer"
    return "error:" + why, {"error": error, "answer": result.answer}


def _verdict(score: Json) -> str:
    return "pass" if score["ok"] else "fail"


def _record(case: Json, repeat: int, status: Any) -> Json:
    return {
        "case": case["id"],
        "repeat": repeat,
        "tags": case.get("tags", []),
        "status": status,
        "expect": case.get("expect"),
        "truth": case.get("truth"),
    }


def _clip(value: Any, limit: int = MAX_OUTPUT_CHARS) -> Any:
    text = json.dumps(value, ensure_ascii=False, default=str)
    return value if len(text) <= limit else text[:limit] + "...[clipped]"


def _add_output(record: Json, output: Any) -> None:
    """The score and the cost an output brings, into its record."""
    if not is_dict(output):
        return
    if is_dict(output.get("score")):
        record["score"] = output["score"]
    cost: Any = output.get("cost")
    if is_dict(cost):  # a run through IF-105 brings its own cost (REQ-EVL-001)
        record.update(
            calls=cost.get("calls", 0),
            tokens=cost.get("tokens", 0),
            seconds=cost.get("seconds", record["seconds"]),
        )


def _check_references(cases: list[Json], root: str | None) -> None:
    """Every input reference is checked before the first model call (REQ-EVL-015)."""
    for case in cases:
        given: Any = case.get("input")
        if is_dict(given) and given.get("result_ref"):
            read_reference(given["result_ref"], case["id"], root)


def _check_model_choice(suite: Suite, variant: Json, pin: Json | None) -> None:
    if pin and variant.get("model"):
        raise SuiteError(
            f"{suite.name}: --model {variant['model']} together with --pin: the pin "
            "decides the model of a run (D-166); drop --model"
        )
    if suite.target["kind"] == "workflow" and not pin:
        raise SuiteError(
            f"{suite.name}: a workflow suite needs a pin (model, seed, temperature)"
        )


class Harness:
    """Runs suites against the targets of a Core, a platform and the agents."""

    def __init__(
        self,
        core: Any = None,
        clock: Callable[[], float] = time.time,
        targets: dict[str, Any] | None = None,
        platform: Any = None,
        registry: Any = None,
    ) -> None:
        """Collect the targets and count the calls of the Core's model.

        Args:
            core: a Core (for the targets 'checks' and 'pipeline').
            clock: the time of a run and its cases.
            targets: more kinds, {kind: function(case, variant, context) ->
                (status, output)}, for tests and new tasks.
            platform: a provider of IF-105 (for the target 'workflow').
            registry: the agent_registry.Registry whose targets join (default: the
                Core's).
        """
        self.core, self._clock = core, clock
        # the folder of relative input references: the Core's (None = working folder)
        self.root: str | None = getattr(core, "root", None)
        self.pin: Json | None = None
        self.targets: dict[str, Any] = {
            "checks": self._checks,
            "pipeline": self._pipeline,
            "extraction": self._extraction,
            "research": self._research,
            "plan": self._plan,
        }
        if platform is not None:
            self.targets["workflow"] = eval_platform.WorkflowTarget(
                platform, lambda: self.pin
            )
        registry = registry or getattr(core, "registry", None)
        if registry is not None:
            # the kinds an agent registered through IF-407
            self.targets.update(registry.targets(self))
        self.targets.update(targets or {})
        # {judge id: calibration record}, see load_calibrations
        self.calibrations: Json = {}
        self.counter: CountingModel | None = None
        self._fixture_runners: dict[str, Any] = {}
        self._fixtures: dict[str, Json] = {}
        if core is not None and getattr(core.runner, "model", None) is not None:
            self.counter = CountingModel(core.runner.model)
            core.runner.model = self.counter

    # -- the targets --
    def _checks(self, case: Json, variant: Json, suite: Suite) -> tuple[Any, Any]:
        runner: Any = self.core.checks
        if suite.target.get("fixtures"):  # recorded web: deterministic and offline
            runner = self._fixture_runner(suite)
        include_web = bool(suite.target.get("include_web"))
        outcome = runner.run(case["claim"], include_web=include_web)
        return outcome["status"], outcome

    def _fixture_runner(self, suite: Suite) -> Any:
        runner = self._fixture_runners.get(suite.name)
        if runner is None:
            path = os.path.join(suite.path, suite.target["fixtures"])
            with open(path, encoding="utf-8") as fp:
                runner = fixture_checks(self.core, json.load(fp))[0]
            self._fixture_runners[suite.name] = runner
        return runner

    def _skill(self, variant: Json, suite: Suite) -> Json:
        """A copy of the skill of the variant or the suite.

        Raises:
            SuiteError: there is no such skill.
        """
        name = variant.get("skill") or suite.target["skill"]
        skill: Any = copy.deepcopy(self.core.skills.get(name))
        if skill is None:
            raise SuiteError(f"there is no skill '{name}'")
        return skill

    def _pipeline(self, case: Json, variant: Json, suite: Suite) -> tuple[Any, Any]:
        skill = self._skill(variant, suite)
        _apply_variant(skill, variant)
        _apply_budget(skill, variant)
        result = self._run_skill(skill, case["input"], suite, variant)
        return self._status_of(result, suite)

    def _run_skill(
        self,
        skill: Json,
        inputs: Any,
        suite: Suite,
        variant: Json,
        tools: Json | None = None,
    ) -> Any:
        """One run of the skill on the old runner, or on the graph path.

        The graph path is taken with variant["converted"] (G-V2.CONVERT, REQ-WFM-112,
        114): the same skill and inputs, the pin decides the model.
        """
        extra: Json = {"tools": tools} if tools else {}
        if variant.get("converted"):
            return self._run_converted(skill, inputs, extra)
        return self.core.runner.run(
            self._pinned(skill),
            self.core.graph(skill)[0],
            inputs,
            task="eval:" + suite.name,
            started_by="command",
            **extra,
        )

    def _run_converted(self, skill: Json, inputs: Any, extra: Json) -> Any:
        pin: Any = self.pin
        return converted_run.run_converted(
            skill["name"],
            inputs,
            model=_PinnedChat(self.core.runner.model, pin),
            skills_dir=self.core.skills.folder,
            library_dir=self.core.library.shipped_dir,
            sandbox=self.core.sandbox,
            broker_factory=self.core.runner.broker_factory,
            trusted_code=self.core.trusted_code,
            functions=self.core.own_functions(),
            **extra,
        )

    def _pinned(self, skill: Json) -> Json:
        """The skill with the model of the pin and its seed and temperature.

        So they reach every model call (REQ-EVAL-003); the pin decides the model, not
        the skill file's profile (D-166: the header names what ran).
        """
        if self.pin:
            model: Json = skill.get("model") or {}
            options = dict(
                model.get("options") or {},
                seed=self.pin["seed"],
                temperature=self.pin["temperature"],
            )
            skill["model"] = {"name": self.pin["name"], "options": options}
        return skill

    def _status_of(self, result: Any, suite: Suite) -> tuple[Any, Json]:
        answer: Any = result.answer
        field: str = suite.target.get("status_field", "status")
        if result.status == "done" and is_dict(answer) and field in answer:
            return answer[field], {"answer": answer, "events": len(result.events)}
        why = result.status if result.status != "done" else "no_" + field
        return "error:" + why, {"answer": answer, "error": result.error}

    def _plan(self, case: Json, variant: Json, suite: Suite) -> tuple[str, Json]:
        """A pipeline whose answer is a plan, scored against the gold of the case.

        The plan is free sub-questions or a typed plan (plans.py); the gold says what
        a good plan has.
        """
        skill = self._skill(variant, suite)
        _apply_variant(skill, variant)
        result = self._run_skill(skill, case["input"], suite, variant)
        missing = _no_answer(result, result.error)
        if missing:
            return missing
        question = case["input"]["question"]
        score = plans.score_plan(result.answer, case["gold"], question)
        return _verdict(score), {"plan": result.answer, "score": score}

    def _web_fixtures(self, suite: Suite) -> Json:
        fixtures = self._fixtures.get(suite.name)
        if fixtures is None:
            path = os.path.join(suite.path, suite.target["fixtures"])
            with open(path, encoding="utf-8") as fp:
                fixtures = self._fixtures[suite.name] = json.load(fp)
        return fixtures

    def _research(self, case: Json, variant: Json, suite: Suite) -> tuple[str, Json]:
        """A research pipeline over the recorded web of the suite.

        web.json is searched by keywords; the answer {answer, status, sources} is
        scored against the gold of the case (research_score.py).
        """
        skill = self._skill(variant, suite)
        _apply_variant(skill, variant)
        _apply_budget(skill, variant)
        fixtures = self._web_fixtures(suite)
        tools, session = fixture_tools(fixtures)
        result = self._run_skill(skill, case["input"], suite, variant, tools=tools)
        missing = _no_answer(result, result.error)
        if missing:
            return missing
        score = research_score.score_research(result.answer, case["gold"], fixtures)
        score["searches"] = sum(1 for c in session.calls if "?q=" in c)
        score["fetches"] = sum(1 for c in session.calls if "?q=" not in c)
        return _verdict(score), {"answer": result.answer, "score": score}

    def _extraction(self, case: Json, variant: Json, suite: Suite) -> tuple[str, Json]:
        """A pipeline whose answer is {"claims": [...]}, scored against gold claims."""
        skill = self._skill(variant, suite)
        _apply_variant(skill, variant)
        result = self._run_skill(skill, case["input"], suite, variant)
        missing = _no_answer(result, getattr(result, "error", None))
        if missing:
            return missing
        claims: Any = result.answer.get("claims")
        if not is_list(claims):
            return "error:no_claims", {"answer": result.answer}
        text = case["input"]["text"]
        score = extraction.score_extraction(text, claims, case["gold"])
        return _verdict(score), {"claims": claims, "score": score}

    # -- a run --
    def run(self, *args: Any, **kwargs: Any) -> Run:
        """Run the selected cases of a suite against its target.

        Args:
            args: the suite, then optionally variant, repeats, tags, only, limit,
                progress (a function (done, total, record)), pin and
                include_retired (RUN_SIGNATURE). pin: {"id", "name", "digest",
                "seed", "temperature"} of the model setting (eval-spec.md, Model
                pins); seed and temperature go to every model call (REQ-EVAL-003) and
                the whole pin into the header (REQ-EVAL-001). Retired cases are
                skipped unless include_retired (REQ-EVAL-002).
            kwargs: the same by name.

        Raises:
            SuiteError: no such target, or a model choice the pin does not allow.
            InputReferenceError: an input reference does not match its file.
        """
        bound = RUN_SIGNATURE.bind(self, *args, **kwargs)
        bound.apply_defaults()
        given = bound.arguments
        suite: Suite = given["suite"]
        asked: Json = given["variant"] or {}
        variant: Json = dict({"name": "default"}, **asked)
        repeats: int = given["repeats"]
        cases = suite.select(
            given["tags"], given["only"], given["limit"], given["include_retired"]
        )
        target: Target | None = self.targets.get(suite.target["kind"])
        if target is None:
            kind = suite.target["kind"]
            raise SuiteError(f"the harness has no target of kind '{kind}'")
        pin: Json | None = given["pin"]
        self.pin = pin
        _check_references(cases, self.root)
        header = self._header(suite, variant, repeats, len(cases), pin)
        planned = [(repeat, case) for repeat in range(repeats) for case in cases]
        records = self._run_cases(target, suite, variant, planned, given["progress"])
        header["finished"] = self._clock()
        mark_judge_verdicts(records, self.calibrations)
        return Run(header, records)

    def _header(
        self,
        suite: Suite,
        variant: Json,
        repeats: int,
        cases: int,
        pin: Json | None,
    ) -> Json:
        header: Json = {
            "suite": suite.name,
            "variant": variant,
            "repeats": repeats,
            "cases": cases,
            "started": self._clock(),
            "target": suite.target,
        }
        if pin:
            header["pin"] = {
                key: pin.get(key) for key in PIN_KEYS if key != "num_ctx" or key in pin
            }
        header["suite_sha1"] = suite_sha1(suite.path)
        # REQ-EVL-004: the version of the benchmark is the content of the suite
        header["benchmark_version"] = header["suite_sha1"]
        _check_model_choice(suite, variant, pin)
        header.update(self._versions(suite, variant))
        return header

    def _run_cases(
        self,
        target: Target,
        suite: Suite,
        variant: Json,
        planned: list[tuple[int, Json]],
        progress: Callable[[int, int, Json], object] | None,
    ) -> list[Json]:
        records: list[Json] = []
        for repeat, case in planned:
            record = self._run_case(target, suite, case, variant, repeat)
            records.append(record)
            if progress:
                progress(len(records), len(planned), record)
        return records

    def _versions(self, suite: Suite, variant: Json) -> Json:
        """What ran (REQ-EVL-004).

        A workflow suite names the workflow and its version; a suite of a skill
        (pipeline, research, plan, extraction) the skill, its version and the pipeline
        (the variant's or the skill file's); a code target (checks, text rules) has no
        pipeline, and the command line adds the commit of the code to every header.
        """
        if suite.target["kind"] == "workflow":
            return {
                "workflow": suite.target["workflow"],
                "workflow_version": suite.target["version"],
            }
        name: Any = variant.get("skill") or suite.target.get("skill")
        skill: Any = (
            self.core.skills.get(name) if name and self.core is not None else None
        )
        if skill is None:
            return {"pipeline": None}
        return {
            "skill": name,
            "skill_version": skill["version"],
            "pipeline": variant.get("pipeline") or skill.get("pipeline"),
        }

    def _counts(self) -> tuple[int, int, int]:
        return self.counter.snapshot() if self.counter else (0, 0, 0)

    def _run_case(
        self,
        target: Target,
        suite: Suite,
        case: Json,
        variant: Json,
        repeat: int,
    ) -> Json:
        before = self._counts()
        started = self._clock()
        error: str | None = None
        output: Any = None
        try:
            status, output = target(case, variant, suite)
        except InputReferenceError:
            raise
        # a case that breaks the target is a result, not the end of the run
        except Exception as exc:
            status = f"error:{type(exc).__name__}"
            error = f"{type(exc).__name__}: {exc}"
        after = self._counts()
        record = _record(case, repeat, status)
        record.update(
            seconds=round(self._clock() - started, SECONDS_DIGITS),
            calls=after[0] - before[0],
            chars_in=after[1] - before[1],
            chars_out=after[2] - before[2],
            output=_clip(output),
        )
        if error:
            record["error"] = error
        _add_output(record, output)
        return record


# the parameters of `run` as they were written out, for help() and inspect
vars(Harness.run)["__signature__"] = RUN_SIGNATURE
