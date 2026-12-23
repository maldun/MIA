# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the edit semantics of stored graphs."""

from types import MappingProxyType
from typing import Final

# the ops of the editor (IF-104 v2); `restore` is the restore route's
ADD_STEP: Final = "add_step"
ADD_CONNECTION: Final = "add_connection"
STEP_OPS: Final = (ADD_STEP, "remove_step", "change_step")
CONNECTION_OPS: Final = (ADD_CONNECTION, "remove_connection", "change_connection")
EDITOR_OPS: Final = (*STEP_OPS, *CONNECTION_OPS, "change_header")
# IF-104 v3 graph body, in contract order
HEADER_FIELDS: Final = ("categories", "relations", "budget")
# the kinds whose header carries them (IF-301 v6); every other kind has none
# (REQ-API-076)
KIND_HEADER_FIELDS: Final = MappingProxyType({"context": HEADER_FIELDS})
# the status of a refused save (IF-104 v2)
UNPROCESSABLE: Final = 422

# keep: the options that may be given by position, in their order
KEEP_POSITIONAL: Final = ("author", "kind", "entries_of")
