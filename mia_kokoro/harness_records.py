# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The saved runs of the harness, the judges and what allows two runs to compare."""

import json
import os
import time

from .harness_constants import JUDGE_KAPPA_MIN, NAMED_CASES
from .harness_suite import SuiteError
from .json_types import Json


class Run:
    """The header of a run and one record per case and repeat."""

    def __init__(self, header: Json, records: list[Json]) -> None:
        """Keep the two parts of a run."""
        self.header, self.records = header, records

    def save(self, folder: str) -> str:
        """Write the run as JSON lines into the folder and give the file's path."""
        os.makedirs(folder, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime(self.header["started"]))
        variant = self.header["variant"]["name"]
        name = f"{self.header['suite']}__{variant}__{stamp}.jsonl"
        path = os.path.join(folder, name)
        with open(path, "w", encoding="utf-8") as fp:
            header = dict(self.header, kind="header")
            fp.write(json.dumps(header, ensure_ascii=False) + "\n")
            for record in self.records:
                line = dict(record, kind="record")
                fp.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")
        return path


def load_run(path: str) -> Run:
    """The saved run of a file.

    Raises:
        SuiteError: the file has no header line.
    """
    header: Json | None = None
    records: list[Json] = []
    with open(path, encoding="utf-8") as fp:
        for line in fp:
            item: Json = json.loads(line)
            if item.pop("kind", "record") == "header":
                header = item
            else:
                records.append(item)
    if header is None:
        raise SuiteError(f"{path} is not a saved run (no header line)")
    return Run(header, records)


def latest_run(folder: str, suite: str, variant: str | None = None) -> str | None:
    """The newest saved run of a suite (and a variant), or None."""
    if not os.path.isdir(folder):
        return None
    prefix = f"{suite}__{variant}__" if variant else f"{suite}__"
    names = sorted(
        n for n in os.listdir(folder) if n.startswith(prefix) and n.endswith(".jsonl")
    )
    return os.path.join(folder, names[-1]) if names else None


def judge_counts(calibration: Json | None) -> bool:
    """Does a calibration record ({"kappa", ...}) make a judge count."""
    kappa = (calibration or {}).get("kappa")
    return isinstance(kappa, (int, float)) and kappa >= JUDGE_KAPPA_MIN


def mark_judge_verdicts(records: list[Json], calibrations: Json) -> list[Json]:
    """Say of each verdict of a judge whether it counts (REQ-EVL-003).

    A record with a `judge` (the id of the model that gave the verdict) gets `counted`:
    true only with a calibration record of enough kappa for that judge. Records without
    a judge are not touched; the metrics leave a not counted verdict out.

    Args:
        records: the records of a run; they are changed.
        calibrations: {judge id: calibration record}.
    """
    for record in records:
        if record.get("judge") is not None:
            record["counted"] = judge_counts(calibrations.get(record["judge"]))
    return records


def load_calibrations(folder: str) -> Json:
    """{judge id: calibration record} from the *.json files of the folder.

    They are written by tools/label_agreement.py; no folder means no calibration.
    """
    found: Json = {}
    if not os.path.isdir(folder):
        return found
    for name in sorted(n for n in os.listdir(folder) if n.endswith(".json")):
        with open(os.path.join(folder, name), encoding="utf-8") as fp:
            record = json.load(fp)
        found[record["judge"]] = record
    return found


def _require_same_ids(run_a: Run, run_b: Run) -> None:
    ids_a = {r["case"] for r in run_a.records}
    ids_b = {r["case"] for r in run_b.records}
    if ids_a != ids_b:
        differing = sorted(ids_a ^ ids_b)
        named = ", ".join(differing[:NAMED_CASES])
        raise SuiteError(
            f"the runs do not have the same cases ({len(differing)} differ: {named})"
        )


def require_same_cases(run_a: Run, run_b: Run) -> None:
    """Allow a comparison only of runs on the same cases (REQ-EVL-008).

    The same cases with the same repeats and of the same suite version (D-164: the same
    ids can hide changed cases); the differing case is named. A run saved before the
    version was recorded has none and is not checked for it.

    Raises:
        SuiteError: the runs differ in cases, repeats or suite version.
    """
    _require_same_ids(run_a, run_b)
    repeats_a, repeats_b = run_a.header["repeats"], run_b.header["repeats"]
    if repeats_a != repeats_b:
        raise SuiteError(
            f"the runs do not have the same repeats ({repeats_a} and {repeats_b})"
        )
    version_a, version_b = (
        run.header.get("benchmark_version") or run.header.get("suite_sha1")
        for run in (run_a, run_b)
    )
    if version_a and version_b and version_a != version_b:
        changed = sorted(
            name
            for name in set(version_a) | set(version_b)
            if version_a.get(name) != version_b.get(name)
        )
        named = ", ".join(changed)
        raise SuiteError(
            f"the runs are not of the same suite version (changed: {named})"
        )
