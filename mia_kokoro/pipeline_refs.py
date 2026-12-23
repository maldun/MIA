# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""References, templates and conditions of a pipeline (ui/REQUIREMENTS_CORE.md 4).

A reference is the string "$name" or "$name.field.0" into the context ("$input" is what
the run was started with). A condition is {"ref", "op" (==, !=, <, <=, >, >=, in,
not_in, empty, not_empty, true, false), "value"} or {"all": [..]}, {"any": [..]},
{"not": cond}. No code is evaluated.
"""

import json
import re
from typing import Any

from .json_types import Json, is_dict, is_list, is_sequence
from .pipeline_constants import COMPARISONS, MISSING, SINGLE_TESTS, TEMPLATE_VARIABLE
from .pipeline_errors import NodeError

__all__ = ["MISSING", "lookup", "render", "resolve", "test_condition"]


def lookup(path: str, ctx: Any) -> Any:
    """Find "name.field.0" in the context; MISSING when it is not there."""
    value = ctx
    for part in path.split("."):
        if is_dict(value) and part in value:
            value = value[part]
        elif is_sequence(value) and _index_of(part, len(value)) is not None:
            value = value[int(part)]
        else:
            return MISSING
    return value


def _index_of(part: str, length: int) -> int | None:
    """The index a part of a path names, or None if it is no index of a list."""
    if part.lstrip("-").isdigit() and -length <= int(part) < length:
        return int(part)
    return None


def resolve(value: Any, ctx: Json) -> Any:
    """Replace "$ref" strings by the value they point to.

    It goes through lists and dicts; everything else stays as it is.

    Raises:
        NodeError: If a reference points to nothing.
    """
    if isinstance(value, str) and value.startswith("$") and len(value) > 1:
        found = lookup(value[1:], ctx)
        if found is MISSING:
            raise NodeError(f"unknown reference {value}")
        return found
    if is_dict(value):
        return {k: resolve(v, ctx) for k, v in value.items()}
    if is_list(value):
        return [resolve(v, ctx) for v in value]
    return value


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def render(template: str, ctx: Json, strict: bool = True) -> str:
    """Replace {{name}} in a text by the value (JSON for lists and dicts).

    An unknown name is an error, or stays visible when not strict.
    """

    def fill(match: re.Match[str]) -> str:
        name = match.group(1).strip()
        found = lookup(name, ctx)
        if found is MISSING:
            if strict:
                raise NodeError(f"the text uses {{{{{name}}}}} which has no value")
            return match.group(0)
        return _text(found)

    return TEMPLATE_VARIABLE.sub(fill, template)


def _single(cond: Json, ctx: Json) -> bool:
    """A condition on one reference: a comparison with a value, or a test of it."""
    value = lookup(cond["ref"], ctx)
    if value is MISSING:
        value = None
    op, other = cond.get("op", "true"), cond.get("value")
    if isinstance(op, str) and op in COMPARISONS:
        try:
            return COMPARISONS[op](value, other)
        except TypeError:
            return False
    if isinstance(op, str) and op in SINGLE_TESTS:
        return SINGLE_TESTS[op](value)
    raise NodeError(f"unknown condition operator {op!r}")


def test_condition(cond: Json, ctx: Json) -> bool:
    """Whether a condition holds in the context.

    Raises:
        NodeError: If an operator is unknown.
    """
    if "all" in cond:
        return all(test_condition(c, ctx) for c in cond["all"])
    if "any" in cond:
        return any(test_condition(c, ctx) for c in cond["any"])
    if "not" in cond:
        return not test_condition(cond["not"], ctx)
    return _single(cond, ctx)
