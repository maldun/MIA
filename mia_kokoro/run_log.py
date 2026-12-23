# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The log of the runs (ui/REQUIREMENTS_CORE.md 9, EL1).

Every run of a skill is stored as one JSON line with its input, the events of all nodes
with timings, the result and (later) the feedback of the user. The file is append-only,
one file per month (`runs-YYYY-MM.jsonl`); feedback is a separate line that refers to
the run, read() joins both. This is the data for the evaluation harness and for
everything that learns.
"""

import contextlib
import json
import os
import secrets
import threading
import time
from collections.abc import Callable, Generator, Iterator
from typing import Any, TypedDict, Unpack

from .json_types import Json, is_dict, is_sequence
from .keywords import add_positional, check_keywords
from .run_log_constants import (
    FILE_PREFIX,
    FILE_SUFFIX,
    ID_RANDOM_BYTES,
    ID_STAMP_FORMAT,
    KIND_FEEDBACK,
    KIND_RUN,
    KIND_SIGNAL,
    KIND_TRANSFORM_REPLACED,
    MAX_TEXT,
    MONTH_FORMAT,
    PENALTY,
    SECONDS_DIGITS,
    STAMP_FORMAT,
    START_POSITIONAL,
)

__all__ = ["MAX_TEXT", "Run", "RunLog", "StartOptions", "utc_stamp"]

type Clipped = str | int | float | bool | list[Clipped] | dict[str, Clipped] | None


class StartOptions(TypedDict, total=False):
    """The details of a run that `RunLog.start` takes besides the skill."""

    pipeline: str | None
    pipeline_version: object
    model: str | None
    input: object
    uses: list[str] | None


def _clip_text(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"…[+{len(text) - limit} characters]"


def _clip(value: object, limit: int = MAX_TEXT) -> Clipped:
    """A copy of the value for the log: texts cut at `limit`, other types as text."""
    if is_dict(value):
        return {str(k): _clip(v, limit) for k, v in value.items()}
    if is_sequence(value):
        return [_clip(v, limit) for v in value]
    if value is None or isinstance(value, bool | int | float):
        return value
    return _clip_text(str(value), limit)


def utc_stamp(now: float | None = None) -> str:
    """The time (default: now) as a stamp in UTC, to the second."""
    return time.strftime(
        STAMP_FORMAT, time.gmtime(now if now is not None else time.time())
    )


class Run:
    """One run in progress: collects the events and writes the record when it ends."""

    def __init__(self, log: "RunLog", record: Json) -> None:
        """Hold the record of the run that `log` writes at the end."""
        self._log = log
        self.record = record
        self.id = record["id"]
        self.events: list[Any] = record["events"]
        self._lock = threading.Lock()

    def event(self, event: object) -> None:
        """Append one event (clipped) to the record."""
        with self._lock:
            self.events.append(_clip(event))

    def finish(
        self,
        status: str,
        output: object = None,
        seconds: float = 0.0,
        error: str | None = None,
    ) -> None:
        """End the run: add the outcome to the record and write it to the log."""
        self.record.update(
            {
                "status": status,
                "output": _clip(output),
                "seconds": round(seconds, SECONDS_DIGITS),
                "error": error,
            }
        )
        self._log.write(self.record)


class ReplacedTransforms:
    """The sink of a toolbox's events: each one a line of the agent's run log."""

    def __init__(self, log: Callable[[], "RunLog"]) -> None:
        """Write into the run log that `log` gives when an event comes."""
        self._log = log

    def event(self, event: Json) -> None:
        """Write the replacing of a trusted transform (REQ-WFM-093)."""
        self._log().write(
            {**event, "kind": KIND_TRANSFORM_REPLACED, "created": utc_stamp()}
        )


class RunLog:
    """The folder of the run files: starts runs, adds feedback, reads all."""

    def __init__(self, folder: str, clock: Callable[[], float] = time.time) -> None:
        """Log into `folder`; `clock` gives the time in seconds."""
        self.folder = folder
        self._clock = clock
        self._lock = threading.Lock()
        self._next = threading.local()

    @contextlib.contextmanager
    def next_run_fields(self, **fields: Any) -> Generator[None]:
        """Name fields for the next run started in this thread inside the block.

        Only that run gets them (a nested sub-run gets none): how the Core names
        `graph_unused` on a run of the old runner, whose code does not know the field
        (REQ-RUN-061 to 063).

        Args:
            **fields: The fields of the record of that run.

        Yields:
            Nothing; the fields are cleared when the block ends.
        """
        self._next.fields = fields
        try:
            yield
        finally:
            self._next.fields = None

    def _file(self, when: float | None = None) -> str:
        stamp = time.gmtime(when if when is not None else self._clock())
        name = FILE_PREFIX + time.strftime(MONTH_FORMAT, stamp) + FILE_SUFFIX
        return os.path.join(self.folder, name)

    def write(self, record: Json) -> None:
        """Append one record as a line to the file of the month."""
        os.makedirs(self.folder, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False)
        with self._lock, open(self._file(), "a", encoding="utf-8") as fp:
            fp.write(line + "\n")

    def start(
        self,
        task: str,
        skill: str | None = None,
        skill_version: object = None,
        *positional: Any,
        **details: Unpack[StartOptions],
    ) -> Run:
        """Begin a run; nothing is written before `Run.finish`.

        Args:
            task: What the run does.
            skill: The name of the skill, if it runs one.
            skill_version: The version of that skill.
            *positional: Details in the order of START_POSITIONAL.
            **details: `pipeline`, `pipeline_version`, `model`, `input` and `uses`
                (the library entries the run used).

        Returns:
            The run, which collects events until it is finished.
        """
        given = StartOptions(
            **add_positional("RunLog.start", START_POSITIONAL, positional, details)
        )
        check_keywords("RunLog.start", given, StartOptions.__optional_keys__)
        now = self._clock()
        stamp = time.strftime(ID_STAMP_FORMAT, time.gmtime(now))
        record: Json = {
            "kind": KIND_RUN,
            "id": f"r-{stamp}-{secrets.token_hex(ID_RANDOM_BYTES)}",
            "created": utc_stamp(now),
            "task": task,
            "skill": skill,
            "skill_version": skill_version,
            "pipeline": given.get("pipeline"),
            "pipeline_version": given.get("pipeline_version"),
            "uses": list(given.get("uses") or []),
            "model": given.get("model"),
            "input": _clip(given.get("input")),
            "events": [],
        }
        record.update(getattr(self._next, "fields", None) or {})
        self._next.fields = None
        return Run(self, record)

    def add_feedback(
        self, run_id: str, kind: str, value: object = None, note: str = ""
    ) -> None:
        """Add thumbs up/down, a correction, a free note ... to the run `run_id`."""
        self.write(
            {
                "kind": KIND_FEEDBACK,
                "run": run_id,
                "created": utc_stamp(self._clock()),
                "type": kind,
                "value": _clip(value),
                "note": _clip(note),
            }
        )

    def add_signal(
        self,
        run_id: str,
        rule: str,
        sign: str = PENALTY,
        node: str | None = None,
        detail: str = "",
        **fields: object,
    ) -> None:
        """Add a reward or a penalty for a rule (ui/REQUIREMENTS_CORE.md 13a, BF2).

        It names the run, the node, the rule and the sign; read() joins the signals to
        their run as "signals" and signals_by_rule() counts them.

        Args:
            run_id: The run the signal is about.
            rule: The rule that was kept or broken.
            sign: "penalty" or "reward".
            node: The node of the run it was seen at.
            detail: A text that says what happened.
            **fields: More fields (span, text, severity) that are kept.
        """
        self.write(
            {
                "kind": KIND_SIGNAL,
                "run": run_id,
                "created": utc_stamp(self._clock()),
                "rule": rule,
                "sign": sign,
                "node": node,
                "detail": _clip(detail),
                **{k: _clip(v) for k, v in fields.items()},
            }
        )

    @staticmethod
    def _file_records(path: str) -> Iterator[Json]:
        """The records of one file; a line that is no JSON object is skipped."""
        with open(path, encoding="utf-8") as fp:
            for line in fp:
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if is_dict(record):
                    yield record

    def _records(self) -> Iterator[Json]:
        """Every readable record of every file, in file order.

        A half written last line must not hide the rest.
        """
        if not os.path.isdir(self.folder):
            return
        for name in sorted(os.listdir(self.folder)):
            if name.startswith(FILE_PREFIX) and name.endswith(FILE_SUFFIX):
                yield from self._file_records(os.path.join(self.folder, name))

    def signals_by_rule(self) -> dict[str, dict[str, int]]:
        """Count the signals over the whole log.

        Returns:
            {rule: {"penalty": n, "reward": n, "runs": number of runs}}
        """
        table: dict[str, dict[str, int]] = {}
        runs: dict[str, set[object]] = {}
        for record in self._records():
            if record.get("kind") != KIND_SIGNAL:
                continue
            row = table.setdefault(record["rule"], {PENALTY: 0, "reward": 0, "runs": 0})
            sign = record.get("sign", PENALTY)
            row[sign] = row.get(sign, 0) + 1
            runs.setdefault(record["rule"], set()).add(record.get("run"))
        for rule, ids in runs.items():
            table[rule]["runs"] = len(ids)
        return table

    def read(self, limit: int | None = None) -> list[Json]:
        """Read the runs, oldest first, with their feedback and signals joined.

        Args:
            limit: Keep only this many of the newest runs.

        Returns:
            The run records; feedback is joined as "feedback", signals as "signals".
        """
        runs: dict[str, Json] = {}
        order: list[str] = []
        joined: list[Json] = []
        for record in self._records():
            if record.get("kind") == KIND_RUN:
                runs[record["id"]] = record
                order.append(record["id"])
            elif record.get("kind") in (KIND_FEEDBACK, KIND_SIGNAL):
                joined.append(record)
        for item in joined:
            key = "feedback" if item["kind"] == KIND_FEEDBACK else "signals"
            if item.get("run") in runs:
                runs[item["run"]].setdefault(key, []).append(item)
        result = [runs[i] for i in order]
        return result[-limit:] if limit else result
