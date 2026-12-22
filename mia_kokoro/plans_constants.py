# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the plans of research questions: operations, words, limits."""

from types import MappingProxyType
from typing import Final

# the operations of a typed plan with their number of arguments (13b ST10); a lookup
# takes an attribute and an entity instead
OPS: Final = MappingProxyType(
    {
        "lookup": 0,
        "difference": 2,
        "compare": 2,
        "weekday": 1,
        "days_between": 2,
        "years_between": 2,
        "add_days": 2,
    }
)
# the operations done by code
CODE_OPS: Final = tuple(op for op in OPS if op != "lookup")
# words that say nothing about what a text is about
STOP_WORDS: Final = frozenset(
    {
        "the",
        "and",
        "for",
        "are",
        "was",
        "were",
        "how",
        "what",
        "when",
        "who",
        "does",
        "did",
        "has",
        "have",
        "with",
        "from",
        "that",
        "this",
        "which",
        "into",
        "than",
        "then",
        "its",
        "his",
        "her",
        "can",
        "you",
        "your",
        "our",
        "not",
        "but",
        "any",
        "all",
        "one",
        "of",
        "is",
        "in",
        "on",
        "at",
        "a",
        "an",
        "to",
        "by",
        "or",
    }
)
# how many lookups a good plan has when the gold of a case does not say
DEFAULT_LOOKUPS: Final = (1, 4)
# lookups with this share of their words in common are redundant in a score
REDUNDANT_SHARE: Final = 0.8
