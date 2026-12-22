# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the counting part of the verification styles: words and panel."""

from collections.abc import Callable
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

# what a voice may say, and the status of the hard checks each word stands for
VERDICTS: Final = ("supported", "refuted", "unclear")
STATUS: Final = MappingProxyType(
    {"supported": "pass", "refuted": "fail", "unclear": "inconclusive"}
)
# the two words that take a side
SIDES: Final = ("supported", "refuted")
UNCLEAR: Final = "unclear"

# the winner needs at least this share of all votes: best * HALF >= total
HALF: Final = 2
# the two sides have the same number of votes
SPLIT_LEADERS: Final = 2
AGREEMENT_DIGITS: Final = 3
# the most answers sequence() makes
MAX_SEQUENCE: Final = 20

DETAIL_NO_VOTES: Final = "no votes"

# the panel of a jury that is given no experts: voices that look at the claim from
# different sides
DEFAULT_EXPERTS: Final = (
    MappingProxyType(
        {
            "name": "fact checker",
            "context": (
                "You check statements against what is well documented. You only call"
                " a claim supported when you know it is documented, and refuted when"
                " you know of a documented contradiction."
            ),
        }
    ),
    MappingProxyType(
        {
            "name": "sceptic",
            "context": (
                "You look for what could make the claim wrong: wrong numbers, wrong"
                " names, wrong dates, a popular myth that sounds right. You say"
                " unclear when you cannot rule such an error out."
            ),
        }
    ),
    MappingProxyType(
        {
            "name": "domain reader",
            "context": (
                "You read the claim as a specialist of its subject would: you check"
                " whether the details fit together and whether the wording means"
                " what it seems to mean."
            ),
        }
    ),
)

# the counting steps; verification.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
