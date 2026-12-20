# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the snapshots: the kinds of items a snapshot holds, the format."""

from typing import Final

KINDS: Final = ("skills", "workflows", "context_graphs", "transforms")
# IF-203 v4 (A-240): one item per stored graph beside the four kinds, restored as a new
# version, never by a pointer
GRAPHS: Final = "graphs"
TRANSFORMS: Final = "transforms"
SNAPSHOTS: Final = "snapshots"  # the kind of the records of the snapshots themselves
# their records may be gone after the move: then the stored version their `migrate`
# entry names
OLD_KINDS: Final = ("workflows", "context_graphs")
# raised when the meaning of the stored record changes (A-121: the record is open, a
# reader ignores what it does not know)
FORMAT: Final = 1
KEPT_NAME: Final = "before restore of {name}"
KEPT_NAME_AGAIN: Final = "before restore of {name} ({count})"
FIRST_COUNT: Final = 1  # the kept name of a second restore of one snapshot ends in (2)
RESTORE_REASON: Final = "restore of {name}"
PUT_BACK_REASON: Final = "put back after the failed restore of {name}"
