# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants that follow from the field language and the node classes.

They are computed once when the module is imported: the JSON schema of each fixed node
type (from the field lists in graph_constants) and the class of each type ID.
"""

from types import MappingProxyType
from typing import Final

from .field_language import fields_to_schema
from .graph_constants import TYPE_FIELDS
from .graph_node_types import DataNode, MasterNode, TransformNode

# The JSON field of a node names its type; the types are closed (REQ-GTB-022).
TYPE_SCHEMAS: Final = MappingProxyType(
    {
        type_id: fields_to_schema(type_id, fields, groups, closed=True)
        for type_id, fields, groups in TYPE_FIELDS
    }
)

# the class of each type ID (REQ-GTB-009): the type ID alone decides, so a new type is a
# new class in graph_node_types and a new schema in graph_constants
CLASSES: Final = MappingProxyType(
    {"data": DataNode, "transform": TransformNode, "master": MasterNode}
)
