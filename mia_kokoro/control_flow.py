# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The controllers of the converted skills: control.branch, control.map, control.loop.

Requirements: G-V2.CONVERT, D-258, REQ-WFM-058. A pipeline's construct (the JSON of a
branch, map or loop, with the nodes below it) is ONE node of the graph; the toolbox
entries `control.<kind>` hand it to run_construct. The semantics are those of the old
runner (pipeline.py): references, conditions and `on_error` are the same functions, a
loop tests `until` after its body, a map collects `collect` (else `as`) per item in
order, a missing `else` is an empty part. Only the calls of library nodes are injected
(`call(use, args)`), so the module needs no toolbox and no model. Not done here, as in
the rest of the converted path so far: events, token counting.
"""

import contextvars
import time
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .constants import MIN_PARALLEL_ITEMS
from .json_types import Json, is_sequence

from .pipeline import BudgetExceeded, NodeError, Stopped, resolve, test_condition

Call = Callable[[str, Any], Any]


def _resolved(reference: Any, ctx: Json) -> Any:
    """The value of a reference, or of a dict of references, in the context."""
    return resolve(reference, ctx)


class Limits:
    """The stop rules of the old runner for the nodes of one construct.

    Seconds since the start, steps (every node that runs counts, a construct too) and
    a stop request.
    """

    def __init__(
        self,
        seconds: float | None = None,
        steps: int | None = None,
        should_stop: Callable[[], bool] | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Start counting now; None for a rule means no such limit."""
        self.seconds, self.steps, self.should_stop, self.clock = (
            seconds,
            steps,
            should_stop,
            clock,
        )
        self.started, self.used = clock(), 0

    def guard(self) -> None:
        """Count one step; raise Stopped or BudgetExceeded where a rule says stop."""
        if self.should_stop is not None and self.should_stop():
            raise Stopped
        if self.seconds is not None and self.clock() - self.started > self.seconds:
            raise BudgetExceeded("seconds")
        if self.steps is not None and self.used >= self.steps:
            raise BudgetExceeded("steps")
        self.used += 1


def context_of(inputs: Mapping[str, Any]) -> Json:
    """The references of a pipeline read `$name.path`.

    An edge name `input.<field>` is a field of the input.
    """
    ctx: Json = {}
    for name, value in inputs.items():
        if name.startswith("input."):
            ctx.setdefault("input", {})[name.removeprefix("input.")] = value
        else:
            ctx[name] = value
    return ctx


def run_construct(
    construct: Json,
    inputs: Mapping[str, Any],
    outputs: list[str],
    call: Call,
    limits: Limits | None = None,
) -> Json:
    """Run the construct on the variables `inputs`.

    Returns {"outputs": {name: value}} for every name of `outputs` (a name nothing
    wrote keeps the value it was read with, else None).
    """
    ctx = context_of(inputs)
    _run_nodes([construct], ctx, call, limits or Limits(), None)
    return {"outputs": {name: ctx.get(name) for name in outputs}}


def _run_nodes(
    nodes: list[Json], ctx: Json, call: Call, limits: Limits, item: int | None
) -> None:
    for node in nodes:
        _run_node(node, ctx, call, limits, item)


def _execute(
    node: Json, ctx: Json, call: Call, limits: Limits, item: int | None
) -> Any:
    """The value of one node: a library call or a construct."""
    if "use" in node:
        return call(node["use"], _resolved(node.get("wire") or {}, ctx))
    return _CONSTRUCTS[node["kind"]](node, ctx, call, limits, item)


def _failed(node: Json, exc: Exception) -> Any:
    """The value of a failed node by its `on_error` policy, or NodeError for `fail`."""
    message = str(exc) if isinstance(exc, NodeError) else f"{type(exc).__name__}: {exc}"
    policy = node.get("on_error", "fail")
    if policy == "fail":
        raise NodeError(f"{node['id']}: {message}") from exc
    return node.get("default") if policy == "default" else None


def _run_node(
    node: Json, ctx: Json, call: Call, limits: Limits, item: int | None
) -> None:
    limits.guard()
    try:
        value = _execute(node, ctx, call, limits, item)
    except (Stopped, BudgetExceeded):
        raise
    except Exception as exc:
        value = _failed(node, exc)
    if node.get("output") and node.get("kind") != "map":
        ctx[node["output"]] = value


def _branch(
    node: Json, ctx: Json, call: Call, limits: Limits, item: int | None
) -> None:
    part = "then" if test_condition(node["if"], ctx) else "else"
    _run_nodes(node.get(part) or [], ctx, call, limits, item)


def _loop(node: Json, ctx: Json, call: Call, limits: Limits, item: int | None) -> None:
    for _ in range(node["max"]):
        _run_nodes(node["body"], ctx, call, limits, item)
        if node.get("until") is not None and test_condition(node["until"], ctx):
            break


def _map_item(
    node: Json,
    ctx: Json,
    values: list[Any],
    index: int,
    run: tuple[Call, Limits],
) -> Any:
    """Run the body for one item on a copy of the context; the collected value."""
    sub = dict(ctx)
    sub[node["as"]] = values[index]
    sub["index"] = index
    _run_nodes(node["body"], sub, run[0], run[1], index)
    collect = node.get("collect")
    return sub.get(collect) if collect else sub.get(node["as"])


def _map(node: Json, ctx: Json, call: Call, limits: Limits, item: int | None) -> Any:
    values = _resolved(node["over"], ctx)
    if not is_sequence(values):
        raise NodeError("'over' must be a list")
    items = list(values)
    results: list[Any] = [None] * len(items)

    def one(index: int) -> None:
        results[index] = _map_item(node, ctx, items, index, (call, limits))

    workers = max(1, int(node.get("workers", 1)))
    if workers == 1 or len(items) < MIN_PARALLEL_ITEMS:
        for index in range(len(items)):
            one(index)
    else:
        contexts = [contextvars.copy_context() for _ in items]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for future in [
                pool.submit(contexts[i].run, one, i) for i in range(len(items))
            ]:
                future.result()  # the first error, stop or budget end ends the run
    if node.get("output"):
        ctx[node["output"]] = results
    return results


_CONSTRUCTS: dict[str, Callable[[Json, Json, Call, Limits, int | None], Any]] = {
    "branch": _branch,
    "loop": _loop,
    "map": _map,
}
