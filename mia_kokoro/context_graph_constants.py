# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the context graph of a run: the two classes of nodes, the limits.

The widths are in characters of the text of a line; a token is CHARS_PER_TOKEN of them.
"""

from types import MappingProxyType
from typing import Final

# the two classes of nodes (G2): data is never connected to data, a process is between
DATA: Final = "data"
PROCESS: Final = "process"

# derived relations and the verdict each one comes from (G2)
RELATION_VERDICTS: Final = MappingProxyType(
    {"supports": "supported", "contradicts": "contradicted"}
)
# the statuses a claim can have, in the order the summary counts them
CLAIM_STATUSES: Final = (
    "supported",
    "contradicted",
    "conflicting",
    "not_found",
    "unverified",
    "superseded",
)

# processes that only make a node: the node says it all, so a view does not list them
# (the verdicts, checks, drops, conflicts and calls carry information of their own)
CREATORS: Final = (
    "query_issued",
    "source_found",
    "page_fetched",
    "passage_extracted",
    "claim_made",
    "slot_opened",
    "draft_sentence",
    "plan_made",
)
# the nodes that belong to no sub-question of their own
NOT_SUBTASK_BOUND: Final = ("subtask", "question", "plan", "draft")

# the fields two runs of the same task are compared by (13d step 5)
COMPARED_FIELDS: Final = (
    "text",
    "quote",
    "title",
    "goal",
    "target",
    "origin",
    "template",
    "source_class",
    "drop_reason",
    "backend",
    "ref",
)

# what a group needs attention for (PG16): the weight of an open slot and of a claim by
# its status; an unanchored passage weighs UNANCHORED_WEIGHT
SLOT_OPEN_WEIGHT: Final = 5
CLAIM_WEIGHTS: Final = MappingProxyType(
    {"conflicting": 5, "contradicted": 4, "unverified": 2, "not_found": 2}
)
UNANCHORED_WEIGHT: Final = 1

MIN_GROUP_MEMBERS: Final = 2  # a group contracts at least two nodes (G4)
MAX_SUBTASK_PASSES: Final = 6  # how often the sub-question spreads to the neighbours
SECONDS_DIGITS: Final = 3  # the seconds of the model calls of an actor, rounded
DEFAULT_BUDGET_TOKENS: Final = 800  # of a rendered view
CHARS_PER_TOKEN: Final = 4
CUT_MARGIN_CHARS: Final = 40  # room for the line that says how many lines were cut

# the widths of the parts of a line (excerpts, G3, CG3)
QUERY_ID_CHARS: Final = 12  # of the hash that names a query node
NAME_PREFIX_CHARS: Final = 12  # of the name of a node in its description
PAGE_REF_CHARS: Final = 70
SOURCE_NAME_CHARS: Final = 60
SOURCE_TITLE_CHARS: Final = 70
QUERY_TEXT_CHARS: Final = 100
SLOT_TARGET_CHARS: Final = 100
OTHER_TEXT_CHARS: Final = 120
GROUP_GOAL_CHARS: Final = 60  # of the goal in the name of a sub-question's group
LINE_WHAT_CHARS: Final = 140  # of what a process line says besides its name
LABEL_CHARS: Final = 48  # of a label in the exports
