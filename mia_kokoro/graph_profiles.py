# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The profile table of IF-104 v3 route 12 `kinds`: what the editor needs per kind.

Requirements: N-2.1, G-V4.EDIT, A-210. Per kind of graph what the editor needs to build
its forms. The registry of kinds (rules, runs) stays graph_rule_set's (IF-301); this
module adds the editor's profile of each kind (REQ-API-069 to 072). A field is IF-301
v6's field language plus the form keys of IF-104 v3 (`label`, `message`, `list`,
`filter`, `start` on a type). The field lists stay in graph_constants until
G-V4.CONTEXT's IF-301 v6 gives them (D-614 (2)).
"""

import copy
from typing import Any

from . import graph_rule_set
from .graph_constants import NO_PROFILE, NOT_DESCRIBED, PROFILES, UNKNOWN_REASON

__all__ = ["NO_PROFILE", "PROFILES", "UNKNOWN_REASON", "kinds_answer"]


def kinds_answer() -> dict[str, Any]:
    """The answer of GET /api/v2/kinds (REQ-API-069).

    {"kinds": {kind: entry}, "unknown_reason": text}. The registry is read on every
    call, so a kind added to it is answered at once (as not editable until it has a
    profile). Each answer is a fresh copy of the profiles.
    """
    out: dict[str, Any] = {}
    for kind, entry in graph_rule_set.kinds().items():
        profile = dict(PROFILES.get(kind, NOT_DESCRIBED))
        out[kind] = {
            "rules": list(entry["rules"]),
            "runs": entry["runs"],
            **copy.deepcopy(profile),
        }
    return {"kinds": out, "unknown_reason": UNKNOWN_REASON}
