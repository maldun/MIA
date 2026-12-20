# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Expand a pipeline entry into the plain graph the runner executes (pipeline.py).

A pipeline entry wires library nodes by reference ({"id", "use": "check.x@2", "params",
"wire"}); expanding it gives each such node the body of its library node, the values of
its parameters and its wires.
"""

from collections.abc import Iterable
from typing import Protocol

from .json_types import Json, is_dict, is_list
from .library_constants import (
    CHILD_KEYS,
    COPIED_KEYS,
    LOCAL_ID_RE,
    MODEL_BODY_KEYS,
    SAFETY_FLAGS,
    USABLE,
    USE_KEYS,
)
from .library_entries import LibraryError, ref_of

__all__ = ["Resolver", "expand_pipeline"]


class Resolver(Protocol):
    """The lookup of a library entry by reference (`Library.resolve`)."""

    def __call__(
        self, ref: str, entry_type: str = "pipeline", allow_draft: bool = False
    ) -> Json:
        """The entry for a reference."""
        ...


def _listed(names: Iterable[object]) -> str:
    return ", ".join(str(n) for n in names) or "none"


def _check_params(node: Json, declared: Json, where: str) -> Json:
    """The values of the parameters: the defaults, changed by what the node sets."""
    set_here: Json = node.get("params", {})
    for name in set_here:
        if name not in declared:
            raise LibraryError(
                f"{where}: the node has no parameter '{name}'"
                f" (it has: {_listed(declared)})"
            )
    values = {name: spec.get("default") for name, spec in declared.items()}
    values.update(set_here)
    return values


def _check_wires(
    node: Json, entry: Json, declared: Json, values: Json, where: str
) -> None:
    """Each wire is an input of the node, each required input is wired."""
    spec: Json = entry.get("inputs") or {}
    schema: Json = spec.get("schema", {})
    inputs: Json | None = schema.get("properties")
    wire: Json = node.get("wire", {})
    if inputs is not None:
        for name in wire:
            if name not in inputs:
                raise LibraryError(
                    f"{where}: the node has no input '{name}'"
                    f" (it has: {_listed(inputs)})"
                )
    _check_required(schema.get("required", []), wire, values, where)
    for name in wire:
        if name in values and name in declared:
            raise LibraryError(
                f"{where}: '{name}' is both a parameter and a wired input"
            )


def _check_required(required: list[str], wire: Json, values: Json, where: str) -> None:
    for name in required:
        if name not in wire and name not in values:
            raise LibraryError(f"{where}: the required input '{name}' is not wired")


def _model_fields(entry: Json, variables: Json) -> Json:
    body: Json = entry["body"]
    out: Json = {"template": body["template"], "inputs": variables}
    for key, target in MODEL_BODY_KEYS:
        if body.get(key) is not None:
            out[target] = body[key]
    return out


def _script_fields(entry: Json, node: Json, variables: Json) -> Json:
    body: Json = entry["body"]
    web = bool(body.get("web"))
    operation = {
        "kind": "web_script" if web else "compute",
        "origin": "library" if entry["status"] in USABLE else "model",
        "tainted": bool(node.get("tainted")),
        "stakes": node.get("stakes", "normal"),
    }
    return {
        "script": body["script"],
        "data": variables,
        "limits": body.get("limits") or {},
        "web": web,
        "operation": operation,
    }


def _body_fields(entry: Json, node: Json, variables: Json) -> Json:
    """What the node of the graph gets from the body of its library node."""
    body: Json = entry["body"]
    out: Json
    match entry["kind"]:
        case "model":
            out = _model_fields(entry, variables)
        case "tool":
            out = {"tool": body["tool"], "args": variables}
        case "code":
            out = {"function": body["function"], "args": variables}
        case "script":
            out = _script_fields(entry, node, variables)
        case "ask_user":
            out = {"question": body["question"], "options": variables.get("options")}
        case _:
            out = {}
    return out


class _Expansion:
    """The state of the expansion of one pipeline: the nodes used, the safety needed."""

    def __init__(self, resolve: Resolver, pipeline: Json) -> None:
        self.resolve = resolve
        self.pipeline = pipeline
        self.name = ref_of(pipeline["id"], pipeline["version"])
        self.uses: list[str] = []
        self.safety: dict[str, bool] = dict.fromkeys(SAFETY_FLAGS, False)

    def _entry(self, node: Json) -> Json:
        """The library entry a node uses; the reference must pin the version."""
        ref = node["use"]
        if "@" not in str(ref):
            raise LibraryError(
                f"{self.name}: node '{node.get('id')}' must pin the version"
                f" ('{ref}@1'): runs and evaluations refer to exact versions"
            )
        try:
            return self.resolve(ref, "node", allow_draft=True)
        except LibraryError as exc:
            raise LibraryError(f"{self.name}: {exc}") from exc

    def leaf(self, node: Json) -> Json:
        """The node of the graph for a node of the pipeline that uses a library node."""
        entry = self._entry(node)
        where = f"{self.name}, node '{node.get('id')}' ({node['use']})"
        if not isinstance(node.get("id"), str) or not LOCAL_ID_RE.fullmatch(node["id"]):
            raise LibraryError(f"{where}: every node needs an id")
        for key in node:
            if key not in USE_KEYS:
                raise LibraryError(f"{where}: unknown field '{key}'")
        declared: Json = entry.get("params") or {}
        values = _check_params(node, declared, where)
        _check_wires(node, entry, declared, values, where)
        variables = {**values, **node.get("wire", {})}
        out: Json = {
            "id": node["id"],
            "kind": entry["kind"],
            "library": ref_of(entry["id"], entry["version"]),
            **_body_fields(entry, node, variables),
        }
        if "plain" not in node:
            out["plain"] = entry["body"].get("plain") or entry["title"]
        out.update({key: node[key] for key in COPIED_KEYS if key in node})
        self.uses.append(out["library"])
        declared_safety: Json = entry.get("safety") or {}
        for flag in SAFETY_FLAGS:
            self.safety[flag] = self.safety[flag] or bool(declared_safety.get(flag))
        return out

    def _construct(self, node: Json) -> Json:
        """A copy of a construct (branch, map, loop) with its lists expanded."""
        copied: Json = dict(node)
        for key in CHILD_KEYS:
            if is_list(copied.get(key)):
                copied[key] = self.walk(copied[key])
        return copied

    def walk(self, nodes: list[object]) -> list[object]:
        """Expand the nodes of a list and, in a construct, the lists below it."""
        result: list[object] = []
        for node in nodes:
            if is_dict(node) and "use" in node:
                result.append(self.leaf(node))
            elif is_dict(node):
                result.append(self._construct(node))
            else:
                result.append(node)
        return result


def expand_pipeline(
    resolve: Resolver, pipeline: Json
) -> tuple[Json, list[str], dict[str, bool]]:
    """Expand a pipeline entry.

    Args:
        resolve: The lookup of the library nodes by reference.
        pipeline: The pipeline entry.

    Returns:
        The graph for pipeline.Runner, the node refs it uses (sorted), and the safety
        flags it needs (the maximum of its nodes).

    Raises:
        LibraryError: If a node cannot be resolved or is wired wrongly.
    """
    work = _Expansion(resolve, pipeline)
    graph: Json = {
        "name": pipeline["id"],
        "version": pipeline["version"],
        "result": pipeline["result"],
        "nodes": work.walk(pipeline["nodes"]),
        "uses": [],
        "safety": work.safety,
    }
    graph["uses"] = sorted(set(work.uses))
    return graph, graph["uses"], work.safety
