# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""A small JSON schema checker for the structured outputs of the pipelines.

Requirements: ui/REQUIREMENTS_CORE.md 3, S2. It knows the part of JSON schema that the
stage schemas use: type, enum, properties, required, additionalProperties, items,
minItems, maxItems, minLength, maxLength, minimum, maximum. check() returns a list of
readable problems (empty = the value fits), which are also what a retry tells the model.
"""

from collections.abc import Callable, Mapping
from typing import Any, Final

from .json_types import is_dict, is_list

_TYPES: Final[Mapping[str, Callable[[Any], bool]]] = {
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
    "null": lambda v: v is None,
}

Schema = Mapping[str, Any]


def _type_problem(value: Any, schema: Schema, path: str) -> list[str]:
    """The problem when the value has none of the types named, else nothing."""
    kinds = schema.get("type")
    if kinds is None:
        return []
    kinds = [kinds] if isinstance(kinds, str) else list(kinds)
    if any(_TYPES[k](value) for k in kinds if k in _TYPES):
        return []
    return [f"{path}: expected {'/'.join(kinds)}, got {type(value).__name__}"]


def _string_problems(value: str, schema: Schema, path: str) -> list[str]:
    problems: list[str] = []
    if "minLength" in schema and len(value) < schema["minLength"]:
        problems.append(f"{path}: shorter than {schema['minLength']:d} characters")
    if "maxLength" in schema and len(value) > schema["maxLength"]:
        problems.append(f"{path}: longer than {schema['maxLength']:d} characters")
    return problems


def _number_problems(value: float, schema: Schema, path: str) -> list[str]:
    problems: list[str] = []
    if "minimum" in schema and value < schema["minimum"]:
        problems.append(f"{path}: below {schema['minimum']}")
    if "maximum" in schema and value > schema["maximum"]:
        problems.append(f"{path}: above {schema['maximum']}")
    return problems


def _array_problems(value: list[Any], schema: Schema, path: str) -> list[str]:
    problems: list[str] = []
    if "minItems" in schema and len(value) < schema["minItems"]:
        problems.append(f"{path}: fewer than {schema['minItems']:d} items")
    if "maxItems" in schema and len(value) > schema["maxItems"]:
        problems.append(f"{path}: more than {schema['maxItems']:d} items")
    if "items" in schema:
        for index, item in enumerate(value):
            problems += check(item, schema["items"], f"{path}[{index:d}]")
    return problems


def _object_problems(value: dict[Any, Any], schema: Schema, path: str) -> list[str]:
    problems = [
        f"{path}: missing '{key}'"
        for key in schema.get("required", [])
        if key not in value
    ]
    properties = schema.get("properties", {})
    for key, item in value.items():
        if key in properties:
            problems += check(item, properties[key], f"{path}.{key}")
        elif schema.get("additionalProperties") is False:
            problems.append(f"{path}: unexpected '{key}'")
    return problems


def check(value: Any, schema: Schema, path: str = "$") -> list[str]:
    """Readable problems of the value against the schema (empty: it fits).

    A value of the wrong type has that one problem; otherwise the problems of enum,
    text length, number range, array and object come in this order.
    """
    wrong_type = _type_problem(value, schema, path)
    if wrong_type:
        return wrong_type
    problems: list[str] = []
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str):
        problems += _string_problems(value, schema, path)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        problems += _number_problems(value, schema, path)
    if is_list(value):
        problems += _array_problems(value, schema, path)
    if is_dict(value):
        problems += _object_problems(value, schema, path)
    return problems
