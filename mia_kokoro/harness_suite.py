# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The suites of the harness: the files of a suite, its cases and their checks."""

import hashlib
import json
import os
import random
from collections.abc import Callable, Mapping
from typing import Any

from . import metrics
from .harness_constants import CASE_KEYS, EXPECTATIONS, INPUT_KEY
from .json_types import Json, is_dict, is_list

# what a kind of target asks of its cases: (label, case) -> the problem or None
GoldChecks = Mapping[str, Callable[[str, Json], str | None]]


class SuiteError(Exception):
    """A suite, a saved run or an option that does not allow the run."""


class InputReferenceError(SuiteError):
    """An input reference that does not match its file stops the run.

    It is no result of the case (REQ-EVL-015).
    """


def read_reference(ref: Json, case_id: str, root: str | None = None) -> str:
    """The input text of a case from a local file whose SHA-256 is the reference's.

    The path is absolute or relative to `root`, the agent's folder (None = the working
    folder) (REQ-EVL-014, 015).

    Raises:
        InputReferenceError: the file cannot be read or differs; it names the case.
    """
    path: str = ref.get("path", "")
    if not os.path.isabs(path):
        path = os.path.join(root or os.getcwd(), path)
    try:
        with open(path, "rb") as fp:
            raw = fp.read()
    except OSError as exc:
        raise InputReferenceError(
            f"case {case_id}: the file of its input reference cannot be read ({exc})"
        ) from exc
    if hashlib.sha256(raw).hexdigest() != ref.get("sha256"):
        raise InputReferenceError(
            f"case {case_id}: the SHA-256 of {ref.get('path')} differs from the "
            "reference"
        )
    return raw.decode("utf-8")


class Suite:
    """A named set of cases and the target they run against."""

    def __init__(
        self,
        name: str,
        description: str,
        target: Json,
        cases: list[Json],
        path: str = "",
    ) -> None:
        """Keep the parts of the suite; `path` is its folder."""
        self.name, self.description, self.target = name, description, target
        self.cases, self.path = cases, path

    def select(
        self,
        tags: list[str] | None = None,
        only: list[str] | None = None,
        limit: int | None = None,
        include_retired: bool = False,
    ) -> list[Json]:
        """The cases of a run, narrowed by tags, ids and a number of cases.

        Retired cases are left out unless asked for (REQ-EVAL-002), and a dev run
        never reads a held-out case (REQ-EVL-002 of N-4.1).
        """
        cases = self.cases
        if not include_retired:
            cases = [c for c in cases if "retired" not in c.get("tags", [])]
        if not self.name.endswith(".holdout"):
            cases = [c for c in cases if "split:holdout" not in c.get("tags", [])]
        if only:
            cases = [c for c in cases if c["id"] in only]
        if tags:
            cases = [c for c in cases if set(tags) <= set(c.get("tags", []))]
        return cases[:limit] if limit else cases


def _read_meta(folder: str, name: str) -> Json:
    try:
        with open(os.path.join(folder, "suite.json"), encoding="utf-8") as fp:
            return json.load(fp)
    except (OSError, ValueError) as exc:
        raise SuiteError(f"{name}: suite.json cannot be read ({exc})") from exc


def _read_lines(folder: str, name: str) -> list[str]:
    try:
        with open(os.path.join(folder, "cases.jsonl"), encoding="utf-8") as fp:
            return [line for line in fp if line.strip()]
    except OSError as exc:
        raise SuiteError(f"{name}: cases.jsonl cannot be read ({exc})") from exc


def _target_of(meta: Json, name: str, problems: list[str]) -> Json:
    if meta.get("name") != name:
        problems.append(f"suite.json: 'name' must be the folder name '{name}'")
    target: Any = meta.get("target")
    if not is_dict(target) or "kind" not in target:
        problems.append("suite.json: 'target' needs a 'kind'")
        return {"kind": "?"}
    return target


def _parse_case(number: int, line: str, problems: list[str]) -> Json | None:
    """The case of a line, or None with the problem noted."""
    label = f"cases.jsonl line {number}"
    try:
        case: Any = json.loads(line)
    except ValueError as exc:
        problems.append(f"{label}: not valid JSON ({exc})")
        return None
    if is_dict(case) and isinstance(case.get("id"), str) and case["id"]:
        return case
    problems.append(f"{label}: every case needs an 'id'")
    return None


def _field_problems(label: str, case: Json, kind: str) -> list[str]:
    key = INPUT_KEY.get(kind, "input")
    problems = [f"{label}: unknown field '{k}'" for k in case if k not in CASE_KEYS]
    if key not in case:
        problems.append(f"{label}: needs '{key}' for a {kind} target")
    if case.get("truth") is None and case.get("expect") is None:
        problems.append(f"{label}: needs 'truth' or 'expect' (what is right?)")
    return problems


def _value_problems(label: str, case: Json) -> list[str]:
    problems: list[str] = []
    if case.get("truth") is not None and not isinstance(case["truth"], bool):
        problems.append(f"{label}: 'truth' must be true or false")
    expect = case.get("expect")
    if expect is not None and metrics.normalize_status(expect) not in EXPECTATIONS:
        allowed = ", ".join(EXPECTATIONS)
        problems.append(f"{label}: 'expect' must be one of {allowed}")
    if not is_list(case.get("tags", [])):
        problems.append(f"{label}: 'tags' must be a list")
    return problems


def _read_cases(
    lines: list[str], kind: str, gold_checks: GoldChecks, problems: list[str]
) -> list[Json]:
    cases: list[Json] = []
    seen: set[str] = set()
    check = gold_checks.get(kind)
    for number, line in enumerate(lines, 1):
        case = _parse_case(number, line, problems)
        if case is None:
            continue
        label = f"case '{case['id']}'"
        if case["id"] in seen:
            problems.append(f"{label}: the id is used twice")
        seen.add(case["id"])
        problems += _field_problems(label, case, kind)
        found = check(label, case) if check else None
        if found:
            problems.append(found)
        problems += _value_problems(label, case)
        cases.append(case)
    return cases


def read_suite(folder: str, gold_checks: GoldChecks) -> Suite:
    """A suite from its folder, its cases checked for the kind of its target.

    Args:
        folder: the folder with suite.json and cases.jsonl.
        gold_checks: per kind of target, what it asks of a case.

    Raises:
        SuiteError: with every problem found.
    """
    name = os.path.basename(os.path.normpath(folder))
    problems: list[str] = []
    meta = _read_meta(folder, name)
    target = _target_of(meta, name, problems)
    lines = _read_lines(folder, name)
    cases = _read_cases(lines, target["kind"], gold_checks, problems)
    if not cases:
        problems.append("the suite has no cases")
    if problems:
        raise SuiteError(f"{name}: {'; '.join(problems)}")
    return Suite(name, meta.get("description", ""), target, cases, folder)


def suite_sha1(folder: str | None) -> dict[str, str]:
    """{file name: SHA-1} of the files of a suite.

    A saved run says so which version of the cases it ran (REQ-EVAL-001); the digest
    names a version and protects nothing.
    """
    hashes: dict[str, str] = {}
    for name in ("suite.json", "cases.jsonl"):
        path = os.path.join(folder or "", name)
        if os.path.isfile(path):
            with open(path, "rb") as fp:
                digest = hashlib.sha1(fp.read(), usedforsecurity=False)
            hashes[name] = digest.hexdigest()
    return hashes


def _units(cases: list[Json]) -> list[list[int]]:
    """The positions of the active cases, a pair (tag pair:<id>) as one unit."""
    units: dict[str, list[int]] = {}
    for index, case in enumerate(cases):
        tags: list[str] = case.get("tags", [])
        if "retired" in tags:
            continue
        pair = next((t for t in tags if t.startswith("pair:")), None)
        units.setdefault(pair or f"case:{index}", []).append(index)
    return list(units.values())


def sample_cases(cases: list[Json], n: int, seed: Any) -> list[Json]:
    """N active cases chosen with the seed, in the order of the suite (REQ-EVAL-004).

    The cases of a pair stay together, so a sample never splits a true and a false
    half. Fewer than n are returned only when the units cannot add up to n.
    """
    order = _units(cases)
    random.Random(seed).shuffle(order)
    chosen: list[int] = []
    for unit in order:
        if len(chosen) + len(unit) <= n:
            chosen += unit
    return [cases[i] for i in sorted(chosen)]


def case_input(case: Json, pin: Json) -> Json:
    """What the harness hands to the gate (IF-005).

    The claim, the evidence, and the seed and temperature of the pin.
    """
    given: Json = case["input"]
    return {
        "claim": given["claim"],
        "evidence": given.get("evidence", ""),
        "seed": pin["seed"],
        "temperature": pin["temperature"],
    }
