# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the hard checks: the statuses, the limits, the word and unit tables.

The tables are read-only. A character that looks like another one is written as its
code point, so that the table can be read.
"""

import ast
import calendar
import math
import operator
import re
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

# the four statuses a check returns
PASS: Final = "pass"
FAIL: Final = "fail"
INCONCLUSIVE: Final = "inconclusive"
NOT_APPLICABLE: Final = "not_applicable"


def _frozen(tables: Mapping[str, Mapping[str, Any]]) -> Mapping[str, Mapping[str, Any]]:
    """A table of tables that nobody can change."""
    return MappingProxyType({k: MappingProxyType(dict(v)) for k, v in tables.items()})


# --- text: quotes in sources -------------------------------------------------------

# typographic quotes, dashes and invisible characters made plain
PUNCTUATION: Final = MappingProxyType(
    {
        "\u2018": "'",
        "\u2019": "'",
        "\u201a": "'",
        "\u201b": "'",
        "\u2032": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u201e": '"',
        "\u00ab": '"',
        "\u00bb": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
        "\u2010": "-",
        "\u2011": "-",
        "\u00ad": "",
        "\u200b": "",
        "\u200c": "",
        "\u200d": "",
        "\ufeff": "",
        "\u2026": "...",
    }
)
# "..." or "[...]" inside a quote: the text between the pieces is skipped
ELLIPSIS: Final = re.compile(r"\.\.\.|\[\s*\.\.\.\s*\]|\[\s*" "\u2026" r"\s*\]")
MIN_QUOTE_CHARS: Final = 4  # a shorter quote proves nothing
MIN_QUOTE_WORDS: Final = 4  # fewer words are not compared by window
MIN_SOURCE_WORDS: Final = 2
NEAR_MATCH: Final = 0.85  # the share of words in order that makes a near match
WINDOW_SHRINK: Final = 0.9  # the windows compared are this much shorter ...
WINDOW_GROW: Final = 1.1  # ... and longer than the quote
MIN_SHARED_WORDS: Final = 0.6  # a window shares at least this share of the quote
PIECE_CONTEXT_CHARS: Final = 40  # the text around a found piece in the evidence
PERCENT_FORMAT: Final = ".0%"

# --- numbers: arithmetic -----------------------------------------------------------

DECIMAL_PRECISION: Final = 40
MAX_EXPRESSION: Final = 200
MAX_POWER: Final = 1000
MAX_POWER_DIGITS: Final = 300  # a power with more digits than this is too large
MAX_DEPTH: Final = 30
MAX_NODES: Final = 80
BINARY_OPERATORS: Final = MappingProxyType(
    {
        ast.Add: "+",
        ast.Sub: "-",
        ast.Mult: "*",
        ast.Div: "/",
        ast.FloorDiv: "//",
        ast.Mod: "%",
        ast.Pow: "**",
    }
)
OPERATIONS: Final[Mapping[str, Callable[[Any, Any], Any]]] = MappingProxyType(
    {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "/": lambda a, b: a / b,
        "//": lambda a, b: a // b,
        "%": lambda a, b: a % b,
        "**": lambda a, b: a**b,
    }
)
# the named constants of an expression: the digits for the decimals, the float
CONSTANTS: Final = MappingProxyType(
    {
        "pi": ("3.14159265358979323846264338327950288419716939937510", math.pi),
        "e": ("2.71828182845904523536028747135266249775724709369995", math.e),
    }
)
EXPRESSION_FUNCTIONS: Final = ("sqrt", "abs")
EXPRESSION_REPLACEMENTS: Final = (
    ("^", "**"),
    ("\u00d7", "*"),
    ("\u00f7", "/"),
    ("\u2212", "-"),
    (",", ""),
)
ARITHMETIC_TOLERANCE: Final = 0.005
DECIMAL_BASE: Final = 10
ROUNDING_DIGIT: Final = 5  # half of the base: the digit that rounds up
ROUNDING_CAP: Final = 0.02  # rounding explains at most 2 percent of the real value
ROUNDING_SLACK: Final = 1.0000001  # for the last bit of a float
WHOLE_NUMBER_TOLERANCE: Final = (
    1e-9  # relative: a result this close to a whole number is one
)
EVALUATIONS_AGREE_REL: Final = 1e-9  # the float and the decimal evaluation agree
EVALUATIONS_AGREE_ABS: Final = 1e-12
HALF: Final = 0.5
THOUSANDS_FORM: Final = r"[-+]?\d{1,3}(,\d{3})+"  # "1,234": a comma and three digits
PLAIN_NUMBER: Final = r"[-+]?\d+(\.\d+)?"
RESULT_DIGITS: Final = 10  # significant digits shown in a detail

# --- numbers: units ----------------------------------------------------------------

# dimension -> {unit: factor to the base unit of the dimension}
UNITS: Final = _frozen(
    {
        "length": {
            "mm": 1e-3,
            "cm": 1e-2,
            "m": 1.0,
            "km": 1e3,
            "in": 0.0254,
            "ft": 0.3048,
            "yd": 0.9144,
            "mi": 1609.344,
            "nmi": 1852.0,
        },
        "mass": {
            "mg": 1e-6,
            "g": 1e-3,
            "kg": 1.0,
            "t": 1000.0,
            "oz": 0.028349523125,
            "lb": 0.45359237,
            "st": 6.35029318,
        },
        "time": {
            "ms": 1e-3,
            "s": 1.0,
            "min": 60.0,
            "h": 3600.0,
            "day": 86400.0,
            "week": 604800.0,
        },
        "volume": {
            "ml": 1e-3,
            "l": 1.0,
            "m3": 1000.0,
            "gal": 3.785411784,
            "qt": 0.946352946,
            "pt": 0.473176473,
            "floz": 0.0295735295625,
            "cup": 0.2365882365,
            "tbsp": 0.01478676478125,
            "tsp": 0.00492892159375,
        },
        "speed": {
            "m/s": 1.0,
            "km/h": 1 / 3.6,
            "mph": 0.44704,
            "kn": 1852 / 3600,
            "ft/s": 0.3048,
        },
        "area": {
            "cm2": 1e-4,
            "m2": 1.0,
            "km2": 1e6,
            "ha": 1e4,
            "acre": 4046.8564224,
            "ft2": 0.09290304,
            "in2": 6.4516e-4,
            "mi2": 2589988.110336,
        },
        "data": {
            "bit": 0.125,
            "b": 1.0,
            "kb": 1e3,
            "mb": 1e6,
            "gb": 1e9,
            "tb": 1e12,
            "kib": 1024.0,
            "mib": 1048576.0,
            "gib": 1073741824.0,
            "tib": 1099511627776.0,
        },
        "energy": {
            "j": 1.0,
            "kj": 1e3,
            "cal": 4.184,
            "kcal": 4184.0,
            "wh": 3600.0,
            "kwh": 3.6e6,
        },
        "pressure": {
            "pa": 1.0,
            "hpa": 100.0,
            "kpa": 1e3,
            "bar": 1e5,
            "atm": 101325.0,
            "psi": 6894.757293168,
            "mmhg": 133.322387415,
        },
    }
)
# the words people write for a unit (lower case) -> the unit of UNITS
ALIASES: Final = MappingProxyType(
    {
        "meter": "m",
        "metre": "m",
        "meters": "m",
        "metres": "m",
        "kilometer": "km",
        "kilometre": "km",
        "kilometers": "km",
        "kilometres": "km",
        "centimeter": "cm",
        "centimeters": "cm",
        "millimeter": "mm",
        "millimeters": "mm",
        "inch": "in",
        "inches": "in",
        "foot": "ft",
        "feet": "ft",
        "yard": "yd",
        "yards": "yd",
        "mile": "mi",
        "miles": "mi",
        "gram": "g",
        "grams": "g",
        "kilogram": "kg",
        "kilograms": "kg",
        "kilo": "kg",
        "tonne": "t",
        "tonnes": "t",
        "ounce": "oz",
        "ounces": "oz",
        "pound": "lb",
        "pounds": "lb",
        "lbs": "lb",
        "second": "s",
        "seconds": "s",
        "sec": "s",
        "minute": "min",
        "minutes": "min",
        "hour": "h",
        "hours": "h",
        "hr": "h",
        "days": "day",
        "weeks": "week",
        "liter": "l",
        "litre": "l",
        "liters": "l",
        "litres": "l",
        "milliliter": "ml",
        "milliliters": "ml",
        "gallon": "gal",
        "gallons": "gal",
        "quart": "qt",
        "pint": "pt",
        "cups": "cup",
        "kph": "km/h",
        "kmh": "km/h",
        "kmph": "km/h",
        "knot": "kn",
        "knots": "kn",
        "mps": "m/s",
        "hectare": "ha",
        "acres": "acre",
        "byte": "b",
        "bytes": "b",
        "kilobyte": "kb",
        "megabyte": "mb",
        "gigabyte": "gb",
        "terabyte": "tb",
        "joule": "j",
        "joules": "j",
        "calorie": "cal",
        "calories": "cal",
        "kilocalorie": "kcal",
        "pascal": "pa",
        "celsius": "c",
        "centigrade": "c",
        "fahrenheit": "f",
        "kelvin": "k",
        "km\u00b2": "km2",
        "m\u00b2": "m2",
        "cm\u00b2": "cm2",
        "m\u00b3": "m3",
        "sqft": "ft2",
        "sqm": "m2",
        "teaspoon": "tsp",
        "tablespoon": "tbsp",
    }
)
KELVIN_OFFSET: Final = 273.15
FAHRENHEIT_ZERO: Final = 32
FAHRENHEIT_NUMERATOR: Final = 5
FAHRENHEIT_DENOMINATOR: Final = 9
UNIT_TOLERANCE: Final = 0.01

# --- dates -------------------------------------------------------------------------

GERMAN_MONTHS: Final = MappingProxyType(
    {
        "januar": 1,
        "februar": 2,
        "m\u00e4rz": 3,
        "maerz": 3,
        "mai": 5,
        "juni": 6,
        "juli": 7,
        "oktober": 10,
        "dezember": 12,
        "sept": 9,
    }
)
ENGLISH_WEEKDAYS: Final = (
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
)
GERMAN_WEEKDAYS: Final = (
    "montag",
    "dienstag",
    "mittwoch",
    "donnerstag",
    "freitag",
    "samstag",
    "sonntag",
)
WEEKDAY_ALIASES: Final = MappingProxyType(
    {
        "mon": 0,
        "tue": 1,
        "tues": 1,
        "wed": 2,
        "thu": 3,
        "thur": 3,
        "thurs": 3,
        "fri": 4,
        "sat": 5,
        "sun": 6,
        "sonnabend": 5,
    }
)
# yyyy-mm-dd and the two forms with the day first
DATE_PATTERNS: Final = (
    (r"(\d{4})-(\d{1,2})-(\d{1,2})", "ymd"),
    (r"(\d{1,2})\.(\d{1,2})\.(\d{4})", "dmy"),
    (r"(\d{1,2})/(\d{1,2})/(\d{4})", "dmy"),
)
MONTH_FIRST_DATE: Final = (
    r"([A-Za-z\u00e4\u00c4]+)\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})"
)
DAY_FIRST_DATE: Final = (
    r"(\d{1,2})(?:st|nd|rd|th)?\.? ([A-Za-z\u00e4\u00c4]+)\.? (\d{4})"
)
REFERENCE_YEAR: Final = 2000  # a time without a date is a time on a day of this year
DATE_FIELDS: Final[Mapping[str, Any]] = MappingProxyType(
    dict.fromkeys(
        (
            "start",
            "end",
            "days",
            "birth",
            "on",
            "years",
            "year",
            "leap",
            "a",
            "b",
            "relation",
            "result_date",
        )
    )
)
DATE_KINDS: Final = "weekday, days_between, add_days, age, leap_year, order"


def _month_names() -> Mapping[str, int]:
    """The English month names and their short forms, and the German ones."""
    months = {n.lower(): i for i, n in enumerate(calendar.month_name) if n}
    months.update({n.lower(): i for i, n in enumerate(calendar.month_abbr) if n})
    months.update(GERMAN_MONTHS)
    return MappingProxyType(months)


def _weekday_names() -> Mapping[str, int]:
    """Every name of a weekday: full, short and German, as its number (Monday is 0)."""
    names: dict[str, int] = {}
    for number, (english, german) in enumerate(
        zip(ENGLISH_WEEKDAYS, GERMAN_WEEKDAYS, strict=True)
    ):
        for name in (english, english[:3], german, german[:2]):
            names[name] = number
    names.update(WEEKDAY_ALIASES)
    return MappingProxyType(names)


MONTHS: Final = _month_names()
WEEKDAYS: Final = _weekday_names()
WEEKDAY_NAMES: Final = tuple(name.capitalize() for name in ENGLISH_WEEKDAYS)

# --- structure ---------------------------------------------------------------------

MAX_PROBLEMS_SHOWN: Final = 5

# --- web checks --------------------------------------------------------------------

# two-part suffixes of a registered domain (a short list: enough to tell sources apart)
MULTI_SUFFIX: Final = frozenset(
    {
        "co.uk",
        "org.uk",
        "ac.uk",
        "gov.uk",
        "com.au",
        "net.au",
        "org.au",
        "co.jp",
        "co.nz",
        "co.za",
        "co.in",
        "com.br",
        "com.cn",
        "com.mx",
        "com.tr",
        "co.kr",
    }
)
DOMAIN_LABELS: Final = 2  # example.com
SUFFIX_DOMAIN_LABELS: Final = 3  # example.co.uk
SEARCH_PAGES: Final = re.compile(
    r"^https?://([a-z0-9-]+\.)*"
    r"(google|bing|duckduckgo|yahoo|ecosia|startpage|baidu|yandex)\.[a-z.]+"
    r"(:\d+)?(/search\b|/?(\?|$)|/html\b)|/search\?|[?&]q=",
    re.IGNORECASE,
)
SHINGLE_WORDS: Final = 5
MAX_SHINGLE_WORDS: Final = 600
SAME_CONTENT_THRESHOLD: Final = 0.8
GONE_STATUSES: Final = (404, 410)  # the page does not exist
TITLE_OVERLAP_MIN: Final = 0.3
DISPUTE: Final = re.compile(
    r"\b(myth|misconception|false|incorrect|debunk\w*|hoax|not true|untrue|wrong"
    r"|fake|correction|retract\w*|disproved?)\b",
    re.IGNORECASE,
)
DEFAULT_DISCONFIRMING: Final = ("myth", "false")
DISPUTE_WINDOW: Final = 90
AROUND_WIDTH: Final = 120
SEARCH_COUNT: Final = 8
MAX_QUERY_ENTITIES: Final = 6
QUERY_REPEAT_MAX: Final = 0.8  # a query this like the claim only repeats its wording
SNIPPET_CHARS: Final = 300
# the settings of web_confirm that a caller may give by name
WEB_CONFIRM_DEFAULTS: Final = MappingProxyType(
    {
        "language": None,
        "max_fetches": 4,
        "min_sources": 2,
        "disconfirming": DEFAULT_DISCONFIRMING,
        "time_range": None,
    }
)

# --- scripts -----------------------------------------------------------------------

SCRIPT_CLIP: Final = 1500
STDOUT_CLIP: Final = 500
DETAIL_CLIP: Final = 300
SCRIPT_SECONDS_DIGITS: Final = 3
PROBLEMS_SHOWN: Final = 3
KEYS_SHOWN: Final = 15
WEB_SCRIPT_TIMEOUT: Final = 60
SCRIPT_TIMEOUT: Final = 10
SCRIPT_VERBS: Final = MappingProxyType(
    {"timeout": "did not finish", "crashed": "was stopped", "error": "failed"}
)
# the settings of a script check that a caller may give by name
SCRIPT_CHECK_DEFAULTS: Final = MappingProxyType(
    {
        "tainted": False,
        "origin": "model",
        "stakes": "normal",
        "timeout": None,
    }
)
MAX_KIND_DEPTH: Final = 2  # how deep describe_data looks into dicts and lists

# --- the runner --------------------------------------------------------------------

SANDBOX_KEYS: Final = ("tainted", "stakes", "origin")
MILLISECONDS: Final = 1000
RUN_SECONDS_DIGITS: Final = 3

# --- number check ------------------------------------------------------------------

NUMBER_TOLERANCE: Final = 0.01
SCALES: Final = MappingProxyType(
    {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
)
NOT_UNITS: Final = frozenset({"in", "st", "b", "pt", "cup"})  # "40 in the room"
PERCENT: Final = MappingProxyType({"%": "percent", "percent": "percent"})
MONEY: Final = MappingProxyType(
    {
        "$": "usd",
        "\u20ac": "eur",
        "\u00a3": "gbp",
        "\u20b9": "inr",
        "\u00a5": "jpy",
        "dollars": "usd",
        "euros": "eur",
        "usd": "usd",
        "eur": "eur",
    }
)
MONEY_SYMBOLS: Final = tuple(k for k in MONEY if len(k) == 1)
BOUNDS: Final = (
    ("at least", "ge"),
    ("at most", "le"),
    ("more than", "gt"),
    ("less than", "lt"),
    ("fewer than", "lt"),
    ("over", "gt"),
    ("under", "lt"),
)
BOUND_TESTS: Final[Mapping[str, Callable[[float, float], bool]]] = MappingProxyType(
    {"gt": operator.gt, "ge": operator.ge, "lt": operator.lt, "le": operator.le}
)
FILLER: Final = frozenset(
    {
        "the",
        "a",
        "an",
        "of",
        "in",
        "on",
        "at",
        "and",
        "or",
        "is",
        "are",
        "was",
        "were",
        "has",
        "have",
        "had",
        "by",
        "for",
        "to",
        "with",
        "as",
        "about",
        "around",
        "approximately",
        "than",
        "more",
        "less",
        "over",
        "under",
        "least",
        "most",
        "long",
        "tall",
        "high",
        "that",
        "it",
        "its",
        "which",
        "from",
    }
)
# the class holds a no-break space: a thousands mark in typeset text
NUMBER: Final = re.compile(r"(?<![\w.,])\d(?:[\d,." "\u00a0" r"']*\d)?")
WORD: Final = re.compile(r"[^\W\d_]+(?:/[^\W\d_]+)?|%")
NOUN_WORDS: Final = 3  # the content words after a number that name its quantity
DETAIL_LIMIT: Final = 200

# the checks that need no web and no sandbox; checks.py adds them
OFFLINE_FUNCTIONS: Final = OpenTable[Callable[..., Any]]()
