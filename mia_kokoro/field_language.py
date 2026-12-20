# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The field language of IF-301 v6 (D-633): the schema of a node from its field list.

One description of a type of step: a field list. The schema follows from it, for the
fixed list of workflow types and for the categories of a context graph alike
(REQ-GTB-063 to 065).
"""

import math
from typing import Any

from .graph_constants import INPUTS
from .json_types import Json, is_dict, is_list


def is_number(value: Any) -> bool:
    """True for a finite int or float (a bool is no number here)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def _field_path(field: Any) -> list[str]:
    """The parts of a field's name, or ValueError for a field outside the language."""
    if (
        not is_dict(field)
        or not isinstance(field.get("name"), str)
        or field.get("input") not in INPUTS
    ):
        raise ValueError(f"not a field of the field language: {field!r}")
    parts = field["name"].split(".")
    if not all(parts):
        raise ValueError(f"an empty part in the path {field['name']!r}")
    # options and above become schema keywords: a wrong value would make a schema that
    # is no schema
    bad_options = "options" in field and not is_list(field["options"])
    bad_above = "above" in field and not is_number(field["above"])
    if bad_options or bad_above:
        raise ValueError(f"options must be a list and above a number: {field!r}")
    return parts


def _leaf(field: Json) -> Json:
    """The schema of one field, by its input kind (the table of the field language)."""
    kind = field["input"]
    if kind == "json":
        return {"type": "object"} if field.get("object") else {}
    if kind == "number":
        schema: Json = {"type": "integer" if field.get("whole") else "number"}
        if "above" in field:
            schema["exclusiveMinimum"] = field["above"]
        return schema
    if kind == "choice" and "options" in field and not field.get("keep_unknown"):
        return {"enum": list(field["options"])}
    return dict(
        {"type": "string"}, **({"minLength": 1} if field.get("required") else {})
    )


def _object_at(schema: Json, parts: list[str]) -> Json:
    """The object schema at the path `parts`, made on the way.

    ValueError for a path through a field that is not such an object.
    """
    for part in parts:
        properties = schema.setdefault("properties", {})
        schema = properties.setdefault(part, {"type": "object", "properties": {}})
        if "properties" not in schema:
            raise ValueError(f"the path goes through the field {part!r}")
    return schema


def _require(schema: Json, parts: list[str]) -> None:
    """Every part of the path in the `required` of its object.

    So the objects on the way must be there too.
    """
    for part in parts:
        required = schema.setdefault("required", [])
        if part not in required:
            required.append(part)
        schema = schema["properties"][part]


def _group_names(group: Any) -> list[str]:
    """The field names of a need_one_of group, or ValueError for a malformed group."""
    names = group.get("fields") if is_dict(group) else None
    if not is_list(names) or not names:
        raise ValueError(f"not a need_one_of group: {group!r}")
    if not all(isinstance(name, str) and name for name in names):
        raise ValueError(f"not a need_one_of group: {group!r}")
    return names


def _add_group(schema: Json, group: Any) -> None:
    """A need_one_of group: its fields share one parent object (REQ-GTB-064).

    The parent must be there and hold at least one of them.
    """
    names = _group_names(group)
    paths = [name.split(".") for name in names]
    parent = paths[0][:-1]
    if any(path[:-1] != parent for path in paths):
        raise ValueError(f"the fields of a group share one parent: {names!r}")
    _object_at(schema, parent)["anyOf"] = [{"required": [path[-1]]} for path in paths]
    _require(schema, parent)


def _add_field(schema: Json, field: Any) -> None:
    """Put the field in the schema at its path; ValueError for a contradictory list."""
    parts = _field_path(field)
    parent = _object_at(schema, parts[:-1])
    if parts[-1] in parent["properties"]:
        # a name given twice, `type`, or a leaf where a path needs an object
        raise ValueError(f"the field {field['name']!r} is described twice")
    parent["properties"][parts[-1]] = _leaf(field)
    if field.get("required"):
        _require(schema, parts)


def fields_to_schema(
    type_id: str,
    fields: Any,
    need_one_of: Any = None,
    closed: bool = False,
) -> Json:
    """IF-301 v6 (REQ-GTB-063 to 065): the JSON schema of a node of `type_id`.

    The schema follows from its field list. Categories are open; `closed` (the fixed
    list) refuses a key at the top that the list does not name. ValueError for a list
    that is not in the field language. Pure.
    """
    if not is_list(fields) or not (is_list(need_one_of) or need_one_of is None):
        raise ValueError("a field list and the need_one_of groups are lists")
    schema: Json = {
        "type": "object",
        "properties": {"type": {"const": type_id}},
        "required": ["type"],
    }
    for field in fields:
        _add_field(schema, field)
    for group in need_one_of or []:
        _add_group(schema, group)
    if closed:
        schema["additionalProperties"] = False
    return schema
