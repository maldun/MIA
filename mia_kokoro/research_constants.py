# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the code steps of the research pipelines: words, limits, texts."""

import re
from collections.abc import Callable
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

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
        "day",
        "many",
        "much",
        "long",
        "often",
    }
)
# words of a question that only ask
ASK_WORDS: Final = frozenset(
    {
        "which",
        "what",
        "where",
        "when",
        "who",
        "whom",
        "whose",
        "how",
        "does",
        "did",
        "there",
    }
)
# the answer of a pipeline that cannot quote one
NO_ANSWER: Final = (
    "I could not find an answer that the pages I read support with a quote."
)

# how many addresses of a search result are fetched
TOP_URLS: Final = 3
# the size of a passage, the overlap of two, and the characters of all of them
PASSAGE_CHARS: Final = 900
PASSAGE_OVERLAP: Final = 100
CONTEXT_BUDGET: Final = 6000
# how much of a quote that is not in its passage is kept
DROPPED_QUOTE_CHARS: Final = 120

_MONTH_NAMES: Final = (
    ("january", "jan"),
    ("february", "feb"),
    ("march", "mar"),
    ("april", "apr"),
    ("may",),
    ("june", "jun"),
    ("july", "jul"),
    ("august", "aug"),
    ("september", "sep", "sept"),
    ("october", "oct"),
    ("november", "nov"),
    ("december", "dec"),
)
MONTHS: Final = MappingProxyType(
    {name: number for number, names in enumerate(_MONTH_NAMES, 1) for name in names}
)

# the limits of a plan (13b ST10, ST11)
MAX_SUBQUESTIONS: Final = 4
MAX_STEPS: Final = 8
# a sub-question shorter than this is none
MIN_QUESTION_CHARS: Final = 3
# a lookup must share this many content words with the question
MIN_SHARED: Final = 2
# a plan of several lookups must keep this share of the question's content words
MIN_COVERAGE: Final = 0.6
# lookups with this share of their words in common are the same lookup
SIMILAR: Final = 0.7
# a content word has at least this many characters and is cut to this stem
MIN_WORD_CHARS: Final = 3
STEM_CHARS: Final = 4

# "the name of the Tarn Museum": a proper name that the question has already
NAME_OF: Final = re.compile(
    r"\bnames? of (?:the )?([A-Z][\w'-]*(?:\s+[A-Z][\w'-]*)*)\s*\??$"
)
# a sign of a comparison, a chain or two questions in one
COMPOUND: Final = re.compile(
    r"\b(?:or|than|both|each|between|compare|difference|older|younger|longer|shorter"
    r"|bigger|larger|smaller|taller|earlier|later)\b"
    r"|,\s*and\b|\band\s+(?:when|who|what|where|how|which|by how)\b"
    r"|\bof the\b.*\bof the\b|\bthat (?!is\b|are\b)\w+"
    r"|\b(?:where|whose)\s+(?!is\b|are\b)\w+"
    r"|(?<=\w\s)\bwho\s+(?!is\b|are\b)\w+",
    re.I,
)
# wording that asks for a calculation
CALCULATION: Final = re.compile(
    r"\b(day of the week|what day|which day|weekday"
    r"|how many (?:years|days|months|weeks)"
    r"|(?:years?|days?|months?) (?:older|younger|earlier|later|between|passed|apart)"
    r"|older|younger|difference|"
    r"how much (?:more|less|longer|shorter|bigger|smaller|taller)|by how many)\b",
    re.I,
)

# the steps of the research pipelines; research.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
