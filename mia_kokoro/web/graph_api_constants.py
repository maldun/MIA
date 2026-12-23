# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the graph web part: its store names, methods, statuses and codes."""

from types import MappingProxyType
from typing import Final

STORES: Final = ("files", "database")
WRITES: Final = ("POST", "PUT", "PATCH", "DELETE")
# they answer while the store is down: `store` says so itself (REQ-API-021);
# `kinds` needs no store (IF-104 v3 route 12)
OPEN_ROUTES: Final = (
    "graph_api_v2.me",
    "graph_api_v2.store",
    "graph_api_v2.kinds",
)
# why a written graph was not moved into the copy (REQ-API-103)
WHY_BEHIND: Final = MappingProxyType(
    {
        "locked": "the copy's lock is held (a sync runs)",
        "conflict": "the copy holds own versions of it",
    }
)

HTTP_ACCEPTED: Final = 202
HTTP_UNAUTHORIZED: Final = 401
HTTP_FORBIDDEN: Final = 403
HTTP_NOT_FOUND: Final = 404
HTTP_CONFLICT: Final = 409
HTTP_UNPROCESSABLE: Final = 422
HTTP_SERVER_ERROR: Final = 500
HTTP_UNAVAILABLE: Final = 503

# the codes of the access check (IF-410)
NOT_LOGGED_IN: Final = "not_logged_in"
NOT_OWNER: Final = "not_owner"
CHECK_FAILED: Final = "check_failed"

# IF-104 v1: the fields of a read record (the library adds the lifecycle status)
READ_FIELDS: Final = ("id", "version", "author", "time", "doc")
# the statuses of the library's error codes (IF-104 v1)
LIBRARY_STATUS: Final = MappingProxyType(
    {
        "not_found": HTTP_NOT_FOUND,
        "conflict": HTTP_CONFLICT,
        "immutable": HTTP_CONFLICT,
        "invalid": HTTP_UNPROCESSABLE,
    }
)
