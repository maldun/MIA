# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The entries of the library: references, validation and the content hash.

A node is one reusable step with a declared interface (check, view, tool, code ...), a
pipeline a graph that wires nodes by reference. Both are JSON files; this module says
what a valid file looks like (ui/REQUIREMENTS_CORE.md 4a).
"""

import hashlib
import json

from .json_types import Json, is_dict, is_list
from .library_constants import (
    BODY_FIELD,
    COST_CLASSES,
    HASH_DIGITS,
    HASH_VERSION,
    ID_RE,
    NODE_KEYS,
    NODE_KINDS,
    PIPELINE_KEYS,
    SAFETY_FLAGS,
    SEVERITIES,
    STATUSES,
)

__all__ = [
    "LibraryError",
    "content_hash",
    "ref_of",
    "split_ref",
    "validate_node",
    "validate_pipeline_entry",
]


class LibraryError(Exception):
    """An entry or a reference is not usable; the text says why."""


def ref_of(entry_id: str, version: int) -> str:
    """The reference of an entry version: "check.x@2"."""
    return f"{entry_id}@{version}"


def split_ref(ref: object) -> tuple[str, int | None]:
    """Split a reference.

    Returns:
        ("check.x", 2) for "check.x@2"; ("check.x", None) for "check.x".

    Raises:
        LibraryError: If it is not an ID with an optional @version.
    """
    name, at, version = str(ref).partition("@")
    if not ID_RE.fullmatch(name) or (at and not version.isdigit()):
        raise LibraryError(f"'{ref}' is not a valid reference (id or id@version)")
    return name, int(version) if version else None


def _is_words(value: object) -> bool:
    return is_list(value) and all(isinstance(t, str) for t in value)


def _is_number_or_object(value: object) -> bool:
    return isinstance(value, int | float | dict) and not isinstance(value, bool)


def _version_problems(entry: Json, label: str) -> list[str]:
    version = entry.get("version")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        return [f"{label}: 'version' must be a whole number from 1"]
    return []


def _identity_problems(
    entry: Json, allowed_keys: frozenset[str], label: str
) -> list[str]:
    """The unknown fields, the ID, the version and the title of an entry."""
    problems = [
        f"{label}: unknown field '{key}'" for key in entry if key not in allowed_keys
    ]
    if not isinstance(entry.get("id"), str) or not ID_RE.fullmatch(entry.get("id", "")):
        problems.append(
            f"{label}: 'id' must be lower case words separated by dots"
            " (for example check.quote_in_source)"
        )
    problems += _version_problems(entry, label)
    if not isinstance(entry.get("title"), str) or not entry["title"].strip():
        problems.append(f"{label}: 'title' is needed")
    return problems


def _description_problems(entry: Json, label: str) -> list[str]:
    """The tags, what the entry applies to, its status, origin and cost."""
    problems: list[str] = []
    if not _is_words(entry.get("tags", [])):
        problems.append(f"{label}: 'tags' must be a list of words")
    applies = entry.get("applies_to", {})
    if not is_dict(applies) or not all(_is_words(v) for v in applies.values()):
        problems.append(
            f"{label}: 'applies_to' must map names (claim_types, tasks, ...)"
            " to lists of words"
        )
    if entry.get("status", "draft") not in STATUSES:
        problems.append(f"{label}: 'status' must be one of {', '.join(STATUSES)}")
    if not isinstance(entry.get("origin", {}), dict):
        problems.append(f"{label}: 'origin' must be an object")
    cost = entry.get("cost", {})
    if not is_dict(cost) or not all(_is_number_or_object(v) for v in cost.values()):
        problems.append(
            f"{label}: 'cost' must be an object with numbers (tokens, seconds, calls)"
        )
    return problems


def _common_problems(
    entry: object, allowed_keys: frozenset[str], label: str
) -> list[str]:
    """The problems that nodes and pipelines have in common."""
    if not is_dict(entry):
        return [f"{label}: an entry must be a JSON object"]
    return _identity_problems(entry, allowed_keys, label) + _description_problems(
        entry, label
    )


def _kind_and_body_problems(entry: Json, label: str) -> list[str]:
    """The kind of a node and what its body must hold for that kind."""
    problems: list[str] = []
    kind, body = entry.get("kind"), entry.get("body")
    if kind not in NODE_KINDS:
        problems.append(f"{label}: 'kind' must be one of {', '.join(NODE_KINDS)}")
    if not is_dict(body):
        return [*problems, f"{label}: 'body' is needed"]
    needed = BODY_FIELD.get(kind) if isinstance(kind, str) else None
    if needed and not isinstance(body.get(needed), str):
        problems.append(f"{label}: a {kind} node needs body.{needed}")
    schema = body.get("schema")
    if kind == "model" and schema is not None and not isinstance(schema, dict):
        problems.append(f"{label}: body.schema must be a JSON schema object")
    return problems


def _interface_problems(entry: Json, label: str) -> list[str]:
    """The inputs, outputs, parameters and safety flags of a node."""
    problems: list[str] = []
    for io in ("inputs", "outputs"):
        spec = entry.get(io, {})
        if not is_dict(spec) or not isinstance(spec.get("schema", {}), dict):
            problems.append(f"{label}: '{io}' must be {{\"schema\": {{...}}}}")
    params = entry.get("params", {})
    if not is_dict(params) or not all(isinstance(v, dict) for v in params.values()):
        problems.append(f"{label}: 'params' must map names to {{\"default\": ...}}")
    safety = entry.get("safety", {})
    if not is_dict(safety) or any(
        k not in SAFETY_FLAGS or not isinstance(v, bool) for k, v in safety.items()
    ):
        problems.append(
            f"{label}: 'safety' may only contain true/false for"
            f" {', '.join(SAFETY_FLAGS)}"
        )
    return problems


def _script_problems(entry: Json, label: str) -> list[str]:
    """A script node must declare that it runs code, and that it reads the web."""
    if entry.get("kind") != "script":
        return []
    problems: list[str] = []
    if not entry.get("safety", {}).get("runs_code"):
        problems.append(f"{label}: a script node must declare safety.runs_code")
    body = entry.get("body")
    if (
        is_dict(body)
        and body.get("web")
        and not entry.get("safety", {}).get("reads_web")
    ):
        problems.append(
            f"{label}: a script with web access must declare safety.reads_web"
        )
    return problems


def _rule_problems(entry: Json, label: str) -> list[str]:
    """The `rule` block of a node: a behaviour that is wanted (BF1)."""
    rule = entry.get("rule")
    if rule is None:
        return []
    problems: list[str] = []
    if (
        not is_dict(rule)
        or rule.get("severity") not in SEVERITIES
        or not isinstance(rule.get("wanted"), str)
        or not rule.get("wanted", "").strip()
    ):
        problems.append(
            f"{label}: 'rule' needs a severity ({', '.join(SEVERITIES)})"
            " and a text 'wanted' (the behaviour that is wanted)"
        )
    elif not all(isinstance(rule.get(k, []), list) for k in ("bad", "good")):
        problems.append(
            f"{label}: rule.bad and rule.good must be lists of example texts"
        )
    if "rule" not in entry.get("tags", []):
        problems.append(
            f"{label}: a node with a 'rule' block must carry the tag 'rule'"
        )
    return problems


def validate_node(entry: object, label: str = "node") -> list[str]:
    """The problems of a node entry; empty if it is valid."""
    problems = _common_problems(entry, NODE_KEYS, label)
    if not is_dict(entry):
        return problems
    needs = entry.get("needs", {})
    problems += _kind_and_body_problems(entry, label)
    problems += _interface_problems(entry, label)
    problems += _script_problems(entry, label)
    if not is_dict(needs) or not isinstance(needs.get("tools", []), list):
        problems.append(f"{label}: 'needs' must be an object, 'tools' a list")
    return problems + _rule_problems(entry, label)


def validate_pipeline_entry(entry: object, label: str = "pipeline") -> list[str]:
    """The problems of a pipeline entry; empty if it is valid."""
    problems = _common_problems(entry, PIPELINE_KEYS, label)
    if not is_dict(entry):
        return problems
    if entry.get("cost_class", "normal") not in COST_CLASSES:
        problems.append(
            f"{label}: 'cost_class' must be one of {', '.join(COST_CLASSES)}"
        )
    if not isinstance(entry.get("nodes"), list) or not entry.get("nodes"):
        problems.append(f"{label}: 'nodes' must be a non-empty list")
    if not entry.get("result"):
        problems.append(f"{label}: 'result' (the context name of the answer) is needed")
    return problems


def _canonical(entry: Json) -> str:
    return json.dumps(entry, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def content_hash(entry: Json) -> str:
    """Identify the content of an entry; the status is not part of it.

    The status is what may change (see Library.set_status). The "2:" in front marks
    this form of the hash.
    """
    content = {k: v for k, v in entry.items() if k != "status"}
    digest = hashlib.sha256(_canonical(content).encode("utf-8")).hexdigest()
    return HASH_VERSION + digest[:HASH_DIGITS]
