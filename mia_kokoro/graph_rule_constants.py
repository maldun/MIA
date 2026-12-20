# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The table of the rules of a stored graph: the name of a rule and its function.

It lives here, apart from graph_rule_checks, as the constants live apart from the code
(conventions section 12).
"""

from types import MappingProxyType
from typing import Final

from . import graph_rule_checks as checks

RULES: Final = MappingProxyType(
    {
        "header": checks.header,
        "category": checks.category,
        "budget": checks.budget,
        "source_note": checks.source_note,
        "relation": checks.relation,
        "step_identity": checks.step_identity,
        "step_kind": checks.step_kind,
        "connection_endpoints": checks.connection_endpoints,
        "duplicate_connection": checks.duplicate_connection,
        "adjacency": checks.adjacency,
        "single_writer": checks.single_writer,
        "stop_limit": checks.stop_limit,
        "cycle": checks.cycle,
    }
)
