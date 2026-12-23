# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The validation of a pipeline file (ui/REQUIREMENTS_CORE.md 4).

A pipeline file:  {"name": "research", "version": 1, "result": "answer",
                  "nodes": [ node, ... ]}
A node:           {"id", "kind", "plain": "text for the status block with
                  {{variables}}", "output": "name in the context", "on_error":
                  "fail" | "skip" | "default", ...}
  model     "prompt" (stage of the skill), "schema" (optional, name in the skill),
            "inputs" {var: ref}, "retries" (default 1)
  tool      "tool" (registered tool, must be listed in the skill), "args" {name: ref}
  code      "function" (registered function), "args" {name: ref}
  script    "script" (Python text), "data" {name: ref} (the input of the script), "web"
            (may use the web broker), "operation" {kind, origin, tainted, stakes},
            "limits": runs in the sandbox; the output is {status, result, stdout, error,
            backend, tier ...}; a script that does not end with status ok is an error of
            the node
  map       "over" ref, "as" name, "body" [nodes], "collect" name (taken from each
            item's context), "workers" (default 1)
  branch    "if" condition, "then" [nodes], "else" [nodes]
  loop      "body" [nodes], "until" condition (checked after each pass), "max" (1..20)
  ask_user  "question", "options" (optional): the answer of the user
"""

from collections.abc import Collection
from typing import Any

from .json_types import Json, is_dict, is_list
from .pipeline_constants import (
    INTERNET_TOOLS,
    KINDS,
    MAX_LOOP,
    NODE_ID,
    ON_ERROR,
    OPS,
)

__all__ = ["reaches_internet", "validate_pipeline"]


def reaches_internet(skill: Json) -> bool:
    """Whether the task of a skill reaches the internet (REQ-RUN-001).

    It does when it lists a web tool or allows scripts that read the web.
    """
    max_safety: Json = skill.get("max_safety") or {}
    return bool(set(skill.get("tools") or []) & set(INTERNET_TOOLS)) or bool(
        max_safety.get("reads_web")
    )


def _condition_problems(cond: object, where: str) -> list[str]:
    if not is_dict(cond):
        return [f"{where}: a condition must be an object"]
    problems: list[str] = []
    for key in ("all", "any"):
        if key in cond:
            for sub in cond[key]:
                problems.extend(_condition_problems(sub, where))
            return problems
    if "not" in cond:
        return _condition_problems(cond["not"], where)
    if "ref" not in cond:
        problems.append(f"{where}: a condition needs 'ref'")
    if cond.get("op", "true") not in OPS:
        problems.append(f"{where}: unknown operator {cond.get('op')!r}")
    return problems


class _Validator:
    """Walks the nodes of a pipeline and collects what is wrong with them."""

    def __init__(
        self,
        tools: Collection[str] | None,
        functions: Collection[str] | None,
        skill: Json | None,
    ) -> None:
        self.tools, self.functions, self.skill = tools, functions, skill
        self.problems: list[str] = []
        self.seen: set[str] = set()

    def walk(self, nodes: list[Any], where: str) -> None:
        """Check the nodes of a list and, in a construct, the lists below it."""
        for node in nodes:
            if not is_dict(node):
                self.problems.append(f"{where}: a node must be an object")
                continue
            nid, kind = node.get("id"), node.get("kind")
            if not isinstance(nid, str) or not NODE_ID.fullmatch(nid):
                self.problems.append(
                    f"{where}: every node needs an id (letters, digits, _ and -)"
                )
                continue
            label = f"node '{nid}'"
            if nid in self.seen:
                self.problems.append(f"{label}: the id is used twice")
            self.seen.add(nid)
            if kind not in KINDS:
                self.problems.append(f"{label}: unknown kind {kind!r}")
                continue
            if node.get("on_error", "fail") not in ON_ERROR:
                self.problems.append(
                    f"{label}: on_error must be one of {', '.join(ON_ERROR)}"
                )
            getattr(self, "_" + kind)(node, label)

    def _model(self, node: Json, label: str) -> None:
        if node.get("template"):
            return  # prompt and schema come with the node (library entries)
        if self.skill is None:
            if not node.get("prompt"):
                self.problems.append(f"{label}: a model node needs 'prompt'")
            return
        if node.get("prompt") not in self.skill["prompts"]:
            self.problems.append(
                f"{label}: the skill has no prompt '{node.get('prompt')}'"
            )
        if (
            node.get("schema") is not None
            and node["schema"] not in self.skill["schemas"]
        ):
            self.problems.append(f"{label}: the skill has no schema '{node['schema']}'")

    def _tool(self, node: Json, label: str) -> None:
        name = node.get("tool")
        if not name:
            self.problems.append(f"{label}: a tool node needs 'tool'")
        if self.tools is not None and name not in self.tools:
            self.problems.append(f"{label}: the tool '{name}' is not registered")
        if self.skill is not None and name not in self.skill["tools"]:
            self.problems.append(f"{label}: the skill does not list the tool '{name}'")

    def _script(self, node: Json, label: str) -> None:
        if not isinstance(node.get("script"), str) or not node["script"].strip():
            self.problems.append(f"{label}: a script node needs 'script'")

    def _code(self, node: Json, label: str) -> None:
        if not node.get("function"):
            self.problems.append(f"{label}: a code node needs 'function'")
        elif self.functions is not None and node["function"] not in self.functions:
            self.problems.append(
                f"{label}: the function '{node['function']}' is not registered"
            )

    def _map(self, node: Json, label: str) -> None:
        for key in ("over", "as", "body"):
            if not node.get(key):
                self.problems.append(f"{label}: a map node needs '{key}'")
        self.walk(node.get("body") or [], label)

    def _branch(self, node: Json, label: str) -> None:
        self.problems.extend(_condition_problems(node.get("if"), label))
        self.walk(node.get("then") or [], label)
        self.walk(node.get("else") or [], label)

    def _loop(self, node: Json, label: str) -> None:
        limit = node.get("max")
        if not isinstance(limit, int) or not 1 <= limit <= MAX_LOOP:
            self.problems.append(
                f"{label}: a loop needs 'max' between 1 and {MAX_LOOP}"
            )
        if node.get("until") is not None:
            self.problems.extend(_condition_problems(node["until"], label))
        if not node.get("body"):
            self.problems.append(f"{label}: a loop needs a 'body'")
        self.walk(node.get("body") or [], label)

    def _ask_user(self, node: Json, label: str) -> None:
        if not node.get("question"):
            self.problems.append(f"{label}: an ask_user node needs 'question'")


def validate_pipeline(
    graph: object,
    tools: Collection[str] | None = None,
    functions: Collection[str] | None = None,
    skill: Json | None = None,
) -> list[str]:
    """The problems of a pipeline (empty = valid).

    Args:
        graph: The pipeline.
        tools: Names of the tools that exist (None = not checked).
        functions: Names of the functions that exist (None = not checked).
        skill: If given, the prompts, schemas and tools are checked against it.
    """
    if not is_dict(graph) or not is_list(graph.get("nodes")) or not graph["nodes"]:
        return ["the pipeline needs a non-empty list 'nodes'"]
    work = _Validator(tools, functions, skill)
    work.walk(graph["nodes"], "pipeline")
    problems = work.problems
    if not graph.get("result"):
        problems.append(
            "the pipeline needs 'result' (the context name of the final answer)"
        )
    if skill and reaches_internet(skill) and skill.get("triggers"):
        problems.append(
            "a skill that reaches the internet starts only by a command:"
            f" remove its triggers {skill['triggers']} (REQ-RUN-001)"
        )
    return problems
