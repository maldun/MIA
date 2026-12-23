# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the evidence events: the widths payloads are cut to, the limits."""

from typing import Final

# the longest text of a claim or a draft sentence
CLAIM_MAX: Final = 7000
# the widths of the texts of a payload, in characters
TARGET_CHARS: Final = 380
REF_CHARS: Final = 1000
SMALL_CHARS: Final = 120
QUOTE_CHARS: Final = 7900
# how many of a list a payload keeps
MAX_SIGNALS: Final = 50
MAX_PLAN_CHECKS: Final = 100
MAX_CLAIM_PASSAGES: Final = 200

# an id is a letter and this part of the digest of its text (after the "sha" prefix)
ID_START: Final = 2
ID_END: Final = 12
PASSAGE_PREFIX: Final = "p"
CLAIM_PREFIX: Final = "c"
ELLIPSIS: Final = "\u2026"

# a page that was fetched
HTTP_OK: Final = 200
