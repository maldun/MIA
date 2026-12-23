# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the claim extraction: claim types, the guide, the limits."""

import re
from collections.abc import Callable
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

# the types of a claim, and the fields of its data that each type needs
CLAIM_TYPES: Final = (
    "numeric",
    "unit",
    "date",
    "fact",
    "quotation",
    "citation",
    "computable",
)
REQUIRED_DATA: Final = MappingProxyType(
    {
        "numeric": ("expression", "value"),
        "unit": ("value", "from_unit", "to_unit", "result_value"),
        "date": ("kind",),
        "fact": ("entities",),
        "quotation": ("quote",),
        "citation": ("url",),
        "computable": (),
    }
)
# the types of claims that a program can check: a fact in the same sentence is less
STRUCTURED: Final = ("numeric", "unit", "date", "citation", "quotation", "computable")

# a hedged statement is no claim
HEDGES: Final = re.compile(
    r"\b(might|may|could|probably|perhaps|maybe|possibly|likely|i think|i believe"
    r"|seems?|appears?|supposedly|allegedly|should|would)\b|\?",
    re.IGNORECASE,
)

# two spans of text say the same thing when this share of their words is shared
OVERLAP_SHARE: Final = 0.6
# the relative tolerance of two numbers that are the same
SAME_NUMBER_TOLERANCE: Final = 1e-09
# a changed wording is snapped to the sentence it is most like from this ratio on
DEFAULT_SNAP: Final = 0.75
PERCENT: Final = 100
# the rule-based extractor keeps this many entities and numbers of a fact
MAX_FACT_ITEMS: Final = 4

# the words of an arithmetic statement and the signs they stand for, in the order
# they are replaced
WORD_OPERATORS: Final = (
    ("multiplied by", "*"),
    ("divided by", "/"),
    ("times", "*"),
    ("plus", "+"),
    ("minus", "-"),
    ("over", "/"),
)
# the signs of an arithmetic statement and what an expression writes instead, in
# the order they are replaced (the commas of a number go last)
SIGN_REPLACEMENTS: Final = (
    ("x", "*"),
    ("\u00d7", "*"),
    ("\u00f7", "/"),
    ("^", "**"),
    (",", ""),
)

# how the guide for a model asks for the claims of a text
EXTRACTION_GUIDE: Final = (
    "Find the checkable claims in the text. A claim is a statement that can be "
    "true or false and that a program or a source could check. Do not judge "
    "whether it is true: extract false claims too.\n"
    "For each claim give: type, text (copy the sentence, or the part of it "
    "that holds the claim, EXACTLY as it appears in the text, character for "
    "character), data.\n"
    "Types and their data:\n"
    '- numeric: an arithmetic statement. data: {"expression": "12*1.5+3", '
    '"value": 21} (digits and + - * / ** and brackets; value is the claimed '
    "result)\n"
    '- unit: a conversion between units. data: {"value": 5, "from_unit": "km", '
    '"to_unit": "mi", "result_value": 3.1}\n'
    '- date: calendar facts. data: {"kind": "weekday", "date": "2000-01-01", '
    '"weekday": "Saturday"}. Other kinds: days_between (start, end, days), age '
    "(birth, on, years), leap_year (year, leap: true or false), add_days "
    "(start, days, result_date). Dates as YYYY-MM-DD.\n"
    "- fact: a statement about the world with names and numbers or other "
    'specifics. data: {"entities": ["Eiffel Tower"], "facts": ["330 metres"]} '
    "(entities: the names; facts: the key numbers and specifics as written)\n"
    '- quotation: somebody is quoted. data: {"quote": "the words", '
    '"attributed_to": "Name"}\n'
    '- citation: a web address is given as a source. data: {"url": '
    '"https://...", "quote": "the quoted words, if any"}\n'
    "Not claims: opinions, feelings, questions, advice, instructions, chat, "
    "hedged statements (might, probably, I think), what others only think or "
    "feel, and numbers that are no statements (phone numbers, page numbers, "
    "times, a year inside a name).\n"
    "A sentence can hold several claims: give each its own entry with the same "
    "text. If there is nothing to check, return an empty list."
)

# the steps of the claim extraction; extraction.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
