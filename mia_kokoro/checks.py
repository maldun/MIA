# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The hard checks (ui/REQUIREMENTS_CORE.md 12.2): programs and the world as evidence.

Programs and the outside world as evidence, not a model's opinion. Every check returns
the same shape,

  {"status": "pass" | "fail" | "inconclusive" | "not_applicable",
   "check": name, "detail": text, "evidence": [...]}

  pass            the claim holds as far as this check can see (evidence, not proof)
  fail            the claim is wrong (a quote that is not in the source, 2 + 2 = 5,
                  a Sunday that is a Monday)
  inconclusive    the check could not decide (a near match, a page that did not
                  load, sources that disagree); the claim goes on to the next stage
  not_applicable  the check does not fit the data it got (a missing field, an unknown
                  unit)

The exact checks need nothing but Python. The web checks (citation, web confirmation)
are built around the search and fetch tools of web_tools.py. CheckRunner picks the
checks that apply to a claim from the library, runs the cheap ones first and combines
the results with one rule (combine()): a failed check decides, passes are evidence.
"""

import ast
import calendar
import datetime
import difflib
import inspect
import itertools
import math
import re
import time
import unicodedata
from collections.abc import Callable, Mapping
from decimal import Decimal, InvalidOperation, localcontext
from types import MappingProxyType
from typing import Any
from urllib.parse import urlparse

from . import web_tools
from .checks_constants import ALIASES as _ALIASES
from .checks_constants import (
    ARITHMETIC_TOLERANCE,
    AROUND_WIDTH,
    BINARY_OPERATORS,
    BOUND_TESTS,
    BOUNDS,
    CONSTANTS,
    DATE_FIELDS,
    DATE_KINDS,
    DATE_PATTERNS,
    DAY_FIRST_DATE,
    DECIMAL_BASE,
    DECIMAL_PRECISION,
    DEFAULT_DISCONFIRMING,
    DETAIL_CLIP,
    DETAIL_LIMIT,
    DISPUTE,
    DISPUTE_WINDOW,
    DOMAIN_LABELS,
    ELLIPSIS,
    EVALUATIONS_AGREE_ABS,
    EVALUATIONS_AGREE_REL,
    EXPRESSION_FUNCTIONS,
    EXPRESSION_REPLACEMENTS,
    FAHRENHEIT_DENOMINATOR,
    FAHRENHEIT_NUMERATOR,
    FAHRENHEIT_ZERO,
    FAIL,
    FILLER,
    GONE_STATUSES,
    HALF,
    INCONCLUSIVE,
    KELVIN_OFFSET,
    KEYS_SHOWN,
    MAX_DEPTH,
    MAX_EXPRESSION,
    MAX_KIND_DEPTH,
    MAX_NODES,
    MAX_POWER,
    MAX_POWER_DIGITS,
    MAX_PROBLEMS_SHOWN,
    MAX_QUERY_ENTITIES,
    MAX_SHINGLE_WORDS,
    MILLISECONDS,
    MIN_QUOTE_CHARS,
    MIN_QUOTE_WORDS,
    MIN_SHARED_WORDS,
    MIN_SOURCE_WORDS,
    MONEY,
    MONEY_SYMBOLS,
    MONTH_FIRST_DATE,
    MONTHS,
    MULTI_SUFFIX,
    NEAR_MATCH,
    NOT_APPLICABLE,
    NOT_UNITS,
    NOUN_WORDS,
    NUMBER,
    NUMBER_TOLERANCE,
    OFFLINE_FUNCTIONS,
    OPERATIONS,
    PASS,
    PERCENT,
    PERCENT_FORMAT,
    PIECE_CONTEXT_CHARS,
    PLAIN_NUMBER,
    PROBLEMS_SHOWN,
    PUNCTUATION,
    QUERY_REPEAT_MAX,
    REFERENCE_YEAR,
    RESULT_DIGITS,
    ROUNDING_CAP,
    ROUNDING_DIGIT,
    ROUNDING_SLACK,
    RUN_SECONDS_DIGITS,
    SAME_CONTENT_THRESHOLD,
    SANDBOX_KEYS,
    SCALES,
    SCRIPT_CHECK_DEFAULTS,
    SCRIPT_CLIP,
    SCRIPT_SECONDS_DIGITS,
    SCRIPT_TIMEOUT,
    SCRIPT_VERBS,
    SEARCH_COUNT,
    SEARCH_PAGES,
    SHINGLE_WORDS,
    SNIPPET_CHARS,
    STDOUT_CLIP,
    SUFFIX_DOMAIN_LABELS,
    THOUSANDS_FORM,
    TITLE_OVERLAP_MIN,
    UNIT_TOLERANCE,
    WEB_CONFIRM_DEFAULTS,
    WEB_SCRIPT_TIMEOUT,
    WEEKDAY_NAMES,
    WHOLE_NUMBER_TOLERANCE,
    WINDOW_GROW,
    WINDOW_SHRINK,
    WORD,
)
from .checks_constants import UNITS as _UNITS
from .checks_constants import WEEKDAYS as _WEEKDAYS
from .json_types import Json, is_dict, is_sequence
from .keywords import add_positional
from .sandbox import Operation
from .schema_check import check as check_schema

__all__ = [
    "DECIMAL_PRECISION",
    "DEFAULT_DISCONFIRMING",
    "DISPUTE_WINDOW",
    "FAIL",
    "INCONCLUSIVE",
    "MAX_EXPRESSION",
    "MAX_POWER",
    "NOT_APPLICABLE",
    "OFFLINE_FUNCTIONS",
    "PASS",
    "ROUNDING_CAP",
    "CheckRunner",
    "ExpressionError",
    "arithmetic_claim",
    "build_script_checks",
    "build_web_checks",
    "combine",
    "date_claim",
    "describe_data",
    "evaluate_two_ways",
    "make_citation_check",
    "make_script_check",
    "make_web_confirm",
    "normalize",
    "number_check",
    "parse_date",
    "parse_number",
    "quote_in_source",
    "registered_domain",
    "result",
    "same_content",
    "schedule_overlap",
    "schema_valid",
    "unit_conversion",
]


def result(
    status: str, check: str, detail: str = "", evidence: list[Any] | None = None
) -> Json:
    """The one shape every check returns: status, check name, detail, evidence."""
    return {
        "status": status,
        "check": check,
        "detail": detail,
        "evidence": evidence if evidence is not None else [],
    }


def _or_empty(value: Any) -> Json:
    """The value, or an empty dict for None and other empty values."""
    found: Json = value or {}
    return found


def _declare(function: Any, parameters: Mapping[str, Any]) -> None:
    """Make `inspect.signature` show the settings that a check takes by name.

    The check has `**extra` (a function of 15 parameters cannot be read), but the
    library entries declare their inputs by the names of the parameters of the function
    (tests/test_checks.py), and a caller that reads the signature sees every setting.
    The value `inspect.Parameter.empty` is a parameter without default.
    """
    vars(function)["__signature__"] = inspect.Signature(
        [
            inspect.Parameter(
                name, inspect.Parameter.POSITIONAL_OR_KEYWORD, default=default
            )
            for name, default in parameters.items()
        ]
    )


def _keywords(
    function: Any,
    positional: tuple[Any, ...],
    given: Json,
    known: Mapping[str, Any],
) -> Json:
    """The settings of a check: the defaults, then what was given.

    By position they come in the order of `known`. A name the check does not know is
    refused as Python refuses it.
    """
    given = add_positional(function.__qualname__, tuple(known), positional, given)
    for key in given:
        if key not in known:
            raise TypeError(
                f"{function.__qualname__}() got an unexpected keyword argument {key!r}"
            )
    return {**known, **given}


# --- text: quotes in sources ------------------------------------------------------


def normalize(text: Any, ignore_case: bool = True) -> str:
    """Text as a reader sees it.

    Compatibility forms (ligatures, full-width letters) are unfolded, typographic
    quotes and dashes made plain, spaces squeezed.
    """
    text = unicodedata.normalize("NFKC", str(text))
    text = "".join(PUNCTUATION.get(c, c) for c in text)
    text = re.sub(r"\s+", " ", text).strip()
    return text.casefold() if ignore_case else text


def _for_matching(text: Any, ignore_case: bool = True) -> str:
    """Normalised and without double quotation marks.

    Sources and quotations often set them differently (curly, straight, guillemets,
    none).
    """
    return re.sub(r" +", " ", normalize(text, ignore_case).replace('"', "")).strip()


def _tokens(text: str) -> list[str]:
    return re.findall(r"\w+", text)


def _shared_counts(quote_tokens: list[str], source_tokens: list[str]) -> list[int]:
    """Prefix sums of the source words that also occur in the quote."""
    wanted = set(quote_tokens)
    prefix = [0]
    for token in source_tokens:
        prefix.append(prefix[-1] + (1 if token in wanted else 0))
    return prefix


def _candidate_windows(
    quote_tokens: list[str], source_tokens: list[str]
) -> list[list[str]]:
    """The windows of the source that share enough words with the quote."""
    n = len(quote_tokens)
    prefix = _shared_counts(quote_tokens, source_tokens)
    sizes = sorted({n, max(1, int(n * WINDOW_SHRINK)), int(n * WINDOW_GROW) + 1})
    windows: list[list[str]] = []
    for size in sizes:
        for i in range(max(1, len(source_tokens) - size + 1)):
            shared = prefix[min(i + size, len(source_tokens))] - prefix[i]
            if shared >= MIN_SHARED_WORDS * n:
                end = i + size
                windows.append(source_tokens[i:end])
    return windows


def _closest_window(
    quote_tokens: list[str], source_tokens: list[str]
) -> tuple[float, list[str]]:
    """The stretch of the source most like the quote: (ratio, tokens).

    Only windows that share enough words are compared.
    """
    if len(quote_tokens) < MIN_QUOTE_WORDS or len(source_tokens) < MIN_SOURCE_WORDS:
        return 0.0, []
    best, best_window = 0.0, []
    for window in _candidate_windows(quote_tokens, source_tokens):
        matcher = difflib.SequenceMatcher(None, quote_tokens, window, autojunk=False)
        ratio = matcher.ratio()
        if ratio > best:
            best, best_window = ratio, window
    return best, best_window


def _find_pieces(wanted: str, text: str) -> tuple[list[str], list[Json] | None]:
    """The pieces of a quote (split at its ellipses) and where each is in the text.

    The second part is None when a piece is missing or does not follow the one
    before.
    """
    pieces = [p.strip(" .\"'") for p in ELLIPSIS.split(wanted)]
    pieces = [p for p in pieces if p]
    position = 0
    found: list[Json] = []
    for piece in pieces:
        at = text.find(piece, position)
        if at < 0:
            return pieces, None
        first = max(0, at - PIECE_CONTEXT_CHARS)
        last = at + len(piece) + PIECE_CONTEXT_CHARS
        around = text[first:last]
        found.append({"at": at, "text": around})
        position = at + len(piece)
    return pieces, found


def _usable_quote(quote: Any, source: Any) -> bool:
    """A quote of enough characters and a source text."""
    if not isinstance(quote, str) or not isinstance(source, str):
        return False
    return len(normalize(quote)) >= MIN_QUOTE_CHARS


def quote_in_source(
    quote: Any, source: Any, ignore_case: bool = True, near: float = NEAR_MATCH
) -> Json:
    """The quote occurs in the source after normalising typography and spaces.

    '...' or '[...]' inside the quote skip text between the pieces. A near match (word
    order or one word differs) is inconclusive and shows the closest passage: a
    quotation must be exact to pass.
    """
    name = "quote_in_source"
    if not _usable_quote(quote, source):
        return result(
            NOT_APPLICABLE,
            name,
            f"a quote of at least {MIN_QUOTE_CHARS} characters and a source text "
            "are needed",
        )
    wanted, text = _for_matching(quote, ignore_case), _for_matching(source, ignore_case)
    pieces, found = _find_pieces(wanted, text)
    if found:
        many = f" ({len(pieces)} pieces in order)" if len(pieces) > 1 else ""
        return result(PASS, name, "the quote occurs in the source" + many, found)
    ratio, window = _closest_window(_tokens(wanted), _tokens(text))
    if ratio >= near:
        return result(
            INCONCLUSIVE,
            name,
            f"only a near match ({ratio:{PERCENT_FORMAT}} of the words in order): "
            "the quote is not exact",
            [{"closest": " ".join(window)}],
        )
    return result(FAIL, name, "the quote does not occur in the source")


# --- numbers: arithmetic and units ------------------------------------------------


class ExpressionError(ValueError):
    """An expression that is not plain arithmetic, or cannot be calculated."""


def _is_number(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)
    )


def _is_binary(node: ast.AST) -> bool:
    return isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPERATORS


def _is_unary(node: ast.AST) -> bool:
    return isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub))


def _is_name(node: ast.AST) -> bool:
    return isinstance(node, ast.Name) and node.id in CONSTANTS


def _is_call(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in EXPRESSION_FUNCTIONS
        and len(node.args) == 1
        and not node.keywords
    )


class _Walker:
    """Walks the tree of an expression; what a number, an operator ... is, is given.

    Two walkers with different arithmetic (floats, decimals) evaluate the same tree.
    """

    def __init__(
        self,
        number: Callable[[Any], Any],
        binary: Callable[[str, Any, Any], Any],
        unary: Callable[[bool, Any], Any],
        call: Callable[[str, Any], Any],
        name: Callable[[str], Any],
    ) -> None:
        """Remember how each kind of node is evaluated."""
        self._number, self._binary, self._unary = number, binary, unary
        self._call, self._name = call, name

    def walk(self, node: Any, depth: int = 0) -> Any:
        """The value of a node; anything but plain arithmetic is refused."""
        if depth > MAX_DEPTH:
            raise ExpressionError("the expression is nested too deeply")
        if isinstance(node, ast.Expression):
            return self.walk(node.body, depth + 1)
        for matches, evaluate in (
            (_is_number, self._of_number),
            (_is_binary, self._of_binary),
            (_is_unary, self._of_unary),
            (_is_name, self._of_name),
            (_is_call, self._of_call),
        ):
            if matches(node):
                return evaluate(node, depth + 1)
        raise ExpressionError(
            "only numbers, + - * / // % **, parentheses, pi, e, sqrt() and abs() "
            "are allowed"
        )

    def _of_number(self, node: Any, depth: int) -> Any:
        return self._number(node.value)

    def _of_binary(self, node: Any, depth: int) -> Any:
        symbol = BINARY_OPERATORS[type(node.op)]
        return self._binary(
            symbol, self.walk(node.left, depth), self.walk(node.right, depth)
        )

    def _of_unary(self, node: Any, depth: int) -> Any:
        return self._unary(
            isinstance(node.op, ast.USub), self.walk(node.operand, depth)
        )

    def _of_name(self, node: Any, depth: int) -> Any:
        return self._name(node.id)

    def _of_call(self, node: Any, depth: int) -> Any:
        return self._call(node.func.id, self.walk(node.args[0], depth))


def _power_too_large(a: Any, b: Any, log10: Callable[[Any], Any]) -> bool:
    """A power with an exponent or a result of too many digits."""
    return abs(b) > MAX_POWER or (a != 0 and abs(b * log10(abs(a))) > MAX_POWER_DIGITS)


def _decimal_log10(value: Any) -> Any:
    return Decimal(value).log10()


def _float_op(op: str, a: Any, b: Any) -> Any:
    if op == "**" and _power_too_large(a, b, math.log10):
        raise ExpressionError("the power is too large")
    return OPERATIONS[op](a, b)


def _decimal_op(op: str, a: Any, b: Any) -> Any:
    if op == "**" and _power_too_large(a, b, _decimal_log10):
        raise ExpressionError("the power is too large")
    return OPERATIONS[op](a, b)


def _negate(negative: bool, value: Any) -> Any:
    return -value if negative else value


def _float_call(function: str, value: Any) -> Any:
    return math.sqrt(value) if function == "sqrt" else abs(value)


def _decimal_call(function: str, value: Any) -> Any:
    return value.sqrt() if function == "sqrt" else abs(value)


def _float_constant(name: str) -> Any:
    return CONSTANTS[name][1]


def _decimal_constant(name: str) -> Any:
    return Decimal(CONSTANTS[name][0])


def _decimal_number(value: Any) -> Any:
    return Decimal(repr(value)) if isinstance(value, float) else Decimal(value)


def _parse_expression(expression: Any) -> ast.Expression:
    """The tree of an expression of limited size; anything else is refused."""
    if (
        not isinstance(expression, str)
        or not expression.strip()
        or len(expression) > MAX_EXPRESSION
    ):
        raise ExpressionError(
            f"an expression of up to {MAX_EXPRESSION} characters is needed"
        )
    text = expression
    for old, new in EXPRESSION_REPLACEMENTS:
        text = text.replace(old, new)
    try:
        tree = ast.parse(text.strip(), mode="eval")
    except (SyntaxError, ValueError, RecursionError, MemoryError) as exc:
        raise ExpressionError("this is not an arithmetic expression") from exc
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ExpressionError("the expression is too long")
    return tree


def _evaluate_floats(tree: ast.Expression) -> Any:
    walker = _Walker(float, _float_op, _negate, _float_call, _float_constant)
    return walker.walk(tree)


def _evaluate_decimals(tree: ast.Expression) -> Any:
    walker = _Walker(
        _decimal_number, _decimal_op, _negate, _decimal_call, _decimal_constant
    )
    with localcontext() as context:
        context.prec = DECIMAL_PRECISION
        return walker.walk(tree)


def evaluate_two_ways(expression: Any) -> tuple[float, Any]:
    """(float value, Decimal value) of an arithmetic expression.

    It is evaluated without eval() by two independent evaluators.
    """
    tree = _parse_expression(expression)
    try:
        as_float = _evaluate_floats(tree)
        as_decimal = _evaluate_decimals(tree)
    except (ZeroDivisionError, OverflowError, ValueError, InvalidOperation) as exc:
        raise ExpressionError(
            f"cannot be calculated ({exc.__class__.__name__})"
        ) from exc
    if isinstance(as_float, complex) or isinstance(as_decimal, complex):
        raise ExpressionError("the result is not a real number")
    return float(as_float), as_decimal


def parse_number(value: Any) -> float:
    """A number from a number or a text such as '1,234.5', '1.234,5' or '3,5'.

    The last separator is the decimal mark when both occur; a comma followed by
    exactly three digits is a thousands mark.
    """
    if isinstance(value, bool):
        raise ValueError("not a number")
    if isinstance(value, (int, float)):
        return float(value)
    return float(_clean_number(value))


def _unify_marks(text: str) -> str:
    """A written number with a point as the decimal mark and no thousands marks."""
    if "," in text and "." in text:
        decimal = "," if text.rfind(",") > text.rfind(".") else "."
        thousands = "." if decimal == "," else ","
        return text.replace(thousands, "").replace(decimal, ".")
    if "," in text:
        is_thousands = re.fullmatch(THOUSANDS_FORM, text)
        return text.replace(",", "" if is_thousands else ".")
    if text.count(".") > 1:
        return text.replace(".", "")
    return text


def _clean_number(value: Any) -> str:
    """The digits of a written number with a point as the decimal mark.

    There are no thousands marks (see parse_number).
    """
    text = re.sub(r"[\s\u00a0'_]", "", str(value)).replace("\u2212", "-")
    if re.fullmatch(PLAIN_NUMBER, text):
        return text
    text = _unify_marks(text)
    float(text)  # raises ValueError for anything that is not a number
    return text


def _exact(value: Any) -> Decimal:
    """The claimed number as an exact Decimal (floats through their shortest text)."""
    if isinstance(value, bool):
        raise ValueError("not a number")
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, float):
        return Decimal(repr(value))
    return Decimal(_clean_number(value))


def _decimals(value: Any) -> int:
    """How many decimals the claimed number shows ('3.1' -> 1).

    The claim may be rounded to that many.
    """
    if isinstance(value, str):
        shown = re.search(r"[.,](\d+)\s*$", value.strip())
        if shown and not re.fullmatch(THOUSANDS_FORM, value.strip()):
            return len(shown.group(1))
        return 0
    if isinstance(value, float):
        return len(repr(float(value)).partition(".")[2].rstrip("0"))
    return 0


def _agrees(claimed: float, actual: float, tolerance: float, claimed_raw: Any) -> bool:
    """Within the relative tolerance, or within the rounding the claimed number shows.

    The rounding is half a unit of its last digit, but never more than ROUNDING_CAP
    of the real value. An exact result (a whole number) has nothing to round: the
    claim has to equal it within the rounding it shows and no relative tolerance
    applies, so 250 * 4 is not 1004.
    """
    half_unit = HALF * DECIMAL_BASE ** -_decimals(claimed_raw)
    nearest = round(actual)
    if abs(actual - nearest) <= WHOLE_NUMBER_TOLERANCE * max(1.0, abs(actual)):
        return abs(claimed - nearest) <= half_unit * ROUNDING_SLACK
    rounding = min(half_unit * ROUNDING_SLACK, ROUNDING_CAP * abs(actual))
    return abs(claimed - actual) <= max(tolerance * abs(actual), rounding)


def _fmt(number: float) -> str:
    return f"{number:.{RESULT_DIGITS}g}"


def _agrees_exactly(value: Any, as_decimal: Any) -> bool:
    """A very big whole number agrees digit by digit (floats cannot tell them apart)."""
    try:
        gap = abs(_exact(value) - as_decimal)
        return gap <= Decimal(ROUNDING_DIGIT) / Decimal(DECIMAL_BASE) ** (
            _decimals(value) + 1
        )
    except (ValueError, InvalidOperation):
        return False


def arithmetic_claim(
    expression: Any, value: Any, tolerance: float = ARITHMETIC_TOLERANCE
) -> Json:
    """'expression = value' holds (relative tolerance and the rounding the value shows).

    Evaluated twice, with floats and with 40-digit decimals; if they disagree the
    check is inconclusive.
    """
    name = "arithmetic"
    try:
        claimed = parse_number(value)
        as_float, as_decimal = evaluate_two_ways(expression)
    except (ValueError, TypeError) as exc:
        problem = (
            str(exc)
            if isinstance(exc, ExpressionError)
            else "the claimed value is not a number"
        )
        return result(NOT_APPLICABLE, name, problem)
    decimal_float = float(as_decimal)
    if not math.isclose(
        as_float,
        decimal_float,
        rel_tol=EVALUATIONS_AGREE_REL,
        abs_tol=EVALUATIONS_AGREE_ABS,
    ):
        return result(
            INCONCLUSIVE,
            name,
            f"the two evaluations disagree ({as_float!r} and {decimal_float!r})",
            [{"float": as_float, "decimal": str(as_decimal)}],
        )
    evidence = [{"expression": expression, "result": as_float, "claimed": claimed}]
    if as_decimal == as_decimal.to_integral_value():
        # an exact whole number, also a very big one (floats cannot tell
        # 121932631112635269 from ...270, the decimals can)
        agrees = _agrees_exactly(value, as_decimal)
    else:
        agrees = _agrees(claimed, as_float, tolerance, value)
    if agrees:
        return result(PASS, name, f"{expression} = {_fmt(as_float)}", evidence)
    detail = f"{expression} is {_fmt(as_float)}, not {value}"
    return result(FAIL, name, detail, evidence)


def _from_celsius(value: float) -> float:
    return value + KELVIN_OFFSET


def _to_celsius(kelvin: float) -> float:
    return kelvin - KELVIN_OFFSET


def _from_fahrenheit(value: float) -> float:
    steps = (value - FAHRENHEIT_ZERO) * FAHRENHEIT_NUMERATOR / FAHRENHEIT_DENOMINATOR
    return steps + KELVIN_OFFSET


def _to_fahrenheit(kelvin: float) -> float:
    steps = (kelvin - KELVIN_OFFSET) * FAHRENHEIT_DENOMINATOR / FAHRENHEIT_NUMERATOR
    return steps + FAHRENHEIT_ZERO


def _identity(value: float) -> float:
    return value


# temperatures: unit -> (to kelvin, from kelvin)
_TEMPERATURE = MappingProxyType(
    {
        "c": (_from_celsius, _to_celsius),
        "f": (_from_fahrenheit, _to_fahrenheit),
        "k": (_identity, _identity),
    }
)


def _unit(text: Any) -> str:
    u = re.sub(r"[\u00b0\s]", "", str(text).lower().replace("\u00b5", "u"))
    return _ALIASES.get(u, u)


def _convert(amount: float, a: str, b: str) -> float | None:
    """The amount of unit a in unit b, or None for units that do not fit together."""
    if a in _TEMPERATURE and b in _TEMPERATURE:
        return _TEMPERATURE[b][1](_TEMPERATURE[a][0](amount))
    dimension = next(
        (d for d, table in _UNITS.items() if a in table and b in table), None
    )
    if dimension is None:
        return None
    return amount * _UNITS[dimension][a] / _UNITS[dimension][b]


def unit_conversion(
    value: Any,
    from_unit: Any,
    to_unit: Any,
    result_value: Any,
    tolerance: float = UNIT_TOLERANCE,
) -> Json:
    """'value from_unit = result to_unit' holds.

    The rounding the result shows is allowed; default relative tolerance 1%. Length,
    mass, time, volume (US), speed, area, data, energy, pressure, temperature.
    """
    name = "unit_conversion"
    try:
        amount, claimed = parse_number(value), parse_number(result_value)
    except (ValueError, TypeError):
        return result(NOT_APPLICABLE, name, "value and result must be numbers")
    actual = _convert(amount, _unit(from_unit), _unit(to_unit))
    if actual is None:
        return result(
            NOT_APPLICABLE,
            name,
            f"the units '{from_unit}' and '{to_unit}' are unknown or measure "
            "different things",
        )
    evidence = [{"computed": actual, "claimed": claimed}]
    start = f"{_fmt(amount)} {from_unit}"
    if _agrees(claimed, actual, tolerance, result_value):
        return result(PASS, name, f"{start} = {_fmt(actual)} {to_unit}", evidence)
    detail = f"{start} is {_fmt(actual)} {to_unit}, not {result_value}"
    return result(FAIL, name, detail, evidence)


# --- dates ------------------------------------------------------------------------


def _numeric_date(text: str) -> datetime.date | None:
    """A date written with numbers (2024-02-29, 29.02.2024, 29/02/2024), or None."""
    for pattern, order in DATE_PATTERNS:
        found = re.fullmatch(pattern, text)
        if found:
            parts = dict(zip(order, map(int, found.groups()), strict=True))
            return datetime.date(parts["y"], parts["m"], parts["d"])
    return None


def _named_date(text: str) -> datetime.date | None:
    """A date with the month as a word ('February 29, 2024'), or None."""
    found = re.fullmatch(MONTH_FIRST_DATE, text)
    if found:
        word, day, year = found.groups()
        if word.lower() in MONTHS:
            return datetime.date(int(year), MONTHS[word.lower()], int(day))
    found = re.fullmatch(DAY_FIRST_DATE, text)
    if found:
        day, word, year = found.groups()
        if word.lower() in MONTHS:
            return datetime.date(int(year), MONTHS[word.lower()], int(day))
    return None


def parse_date(value: Any) -> datetime.date:
    """A date from 2024-02-29, 29.02.2024, 29/02/2024 (day first) or a month name.

    'February 29, 2024' and '29 February 2024' are read.
    """
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    text = str(value).strip().rstrip(".")
    found = _numeric_date(text)
    if found is None:
        found = _named_date(text)
    if found is None:
        raise ValueError(f"'{text}' is not a date I can read")
    return found


def _weekday_fact(f: Json) -> tuple[Any, bool, str]:
    actual = parse_date(f["date"]).weekday()
    claimed = _WEEKDAYS[str(f["weekday"]).strip().lower().rstrip(".")]
    detail = f"{parse_date(f['date']).isoformat()} was a {WEEKDAY_NAMES[actual]}"
    return actual, actual == claimed, detail


def _days_between_fact(f: Json) -> tuple[Any, bool, str]:
    actual = (parse_date(f["end"]) - parse_date(f["start"])).days
    start, end = parse_date(f["start"]).isoformat(), parse_date(f["end"]).isoformat()
    return actual, actual == int(f["days"]), f"{start} to {end} are {actual} days"


def _add_days_fact(f: Json) -> tuple[Any, bool, str]:
    actual = parse_date(f["start"]) + datetime.timedelta(days=int(f["days"]))
    start = parse_date(f["start"]).isoformat()
    detail = f"{start} + {int(f['days'])} days is {actual.isoformat()}"
    return actual, actual == parse_date(f["result_date"]), detail


def _age_fact(f: Json) -> tuple[Any, bool, str]:
    birthday, today = parse_date(f["birth"]), parse_date(f["on"])
    passed = (today.month, today.day) < (birthday.month, birthday.day)
    actual = today.year - birthday.year - passed
    detail = f"born {birthday.isoformat()}, on {today.isoformat()} the age is {actual}"
    return actual, actual == int(f["years"]), detail


def _leap_year_fact(f: Json) -> tuple[Any, bool, str]:
    actual = calendar.isleap(int(f["year"]))
    verb = "is" if actual else "is not"
    return actual, actual == bool(f["leap"]), f"{int(f['year'])} {verb} a leap year"


def _order_fact(f: Json) -> tuple[Any, bool, str]:
    first, second = parse_date(f["a"]), parse_date(f["b"])
    actual = "before" if first < second else "after" if first > second else "same"
    detail = f"{first.isoformat()} is {actual} {second.isoformat()}"
    return actual, actual == str(f["relation"]).strip().lower(), detail


_DATE_FACTS = (
    ("weekday", _weekday_fact),
    ("days_between", _days_between_fact),
    ("add_days", _add_days_fact),
    ("age", _age_fact),
    ("leap_year", _leap_year_fact),
    ("order", _order_fact),
)


def date_claim(
    kind: Any, date: Any = None, weekday: Any = None, *positional: Any, **extra: Any
) -> Json:
    """Calendar facts, with the data already in fields.

    Reading dates from prose is the model's job, checking them is code's.
    weekday {date, weekday}; days_between {start, end, days} (end minus start);
    add_days {start, days, result_date}; age {birth, on, years}; leap_year {year,
    leap}; order {a, b, relation: before | after | same}. The other fields are given
    by name.
    """
    name = "date_claim"
    fields = _keywords(date_claim, positional, extra, DATE_FIELDS)
    fields.update(date=date, weekday=weekday)
    fact = next((check for known, check in _DATE_FACTS if known == kind), None)
    if fact is None:
        return result(NOT_APPLICABLE, name, f"unknown kind '{kind}' ({DATE_KINDS})")
    try:
        actual, ok, detail = fact(fields)
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError) as exc:
        return result(NOT_APPLICABLE, name, f"the data cannot be read: {exc}")
    detail += "" if ok else ", which is not what was claimed"
    return result(PASS if ok else FAIL, name, detail, [{"computed": str(actual)}])


_declare(
    date_claim,
    {
        "kind": inspect.Parameter.empty,
        "date": None,
        "weekday": None,
        **DATE_FIELDS,
    },
)


# --- structure --------------------------------------------------------------------


def schema_valid(value: Any, schema: Any) -> Json:
    """The value fits the schema (schema_check); a schema object is needed."""
    problems = check_schema(value, schema) if is_dict(schema) else None
    if problems is None:
        return result(NOT_APPLICABLE, "schema_valid", "a schema object is needed")
    if not problems:
        return result(PASS, "schema_valid", "the value fits the schema")
    return result(
        FAIL,
        "schema_valid",
        "; ".join(problems[:MAX_PROBLEMS_SHOWN]),
        [{"problems": problems}],
    )


def _moment(value: Any) -> datetime.datetime:
    if isinstance(value, datetime.datetime):
        return value
    text = str(value).strip()
    if re.fullmatch(r"\d{1,2}:\d{2}", text):
        hours, minutes = map(int, text.split(":"))
        return datetime.datetime(REFERENCE_YEAR, 1, 1, hours, minutes)
    return datetime.datetime.fromisoformat(text)


def _ordered_events(
    events: Any,
) -> list[tuple[datetime.datetime, datetime.datetime, str]]:
    """(start, end, label) of every event, the earliest start first."""
    items = [
        (_moment(e["start"]), _moment(e["end"]), str(e.get("name", i)))
        for i, e in enumerate(events)
    ]
    return sorted(items, key=lambda item: item[0])


def _clashes(items: list[Any], allow_touching: bool) -> list[Json]:
    """The pairs of neighbours of which the second starts before the first ends."""
    clashes: list[Json] = []
    for (_, end, first), (start, _, second) in itertools.pairwise(items):
        if start < end or (not allow_touching and start == end):
            clashes.append({"first": first, "second": second})
    return clashes


def schedule_overlap(events: Any, allow_touching: bool = True) -> Json:
    """No two events overlap (one may start when the other ends).

    events: [{name, start, end}] with ISO times or HH:MM.
    """
    name = "schedule_overlap"
    try:
        items = _ordered_events(events)
        backwards = next((label for start, end, label in items if end <= start), None)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        return result(NOT_APPLICABLE, name, f"the events cannot be read ({exc})")
    if backwards is not None:
        return result(
            FAIL, name, f"'{backwards}' ends before it starts", [{"event": backwards}]
        )
    clashes = _clashes(items, allow_touching)
    if clashes:
        pairs = ", ".join(f"{c['first']} / {c['second']}" for c in clashes)
        return result(FAIL, name, f"{len(clashes)} overlap(s): {pairs}", clashes)
    return result(PASS, name, f"{len(items)} events without overlap")


# --- web checks -------------------------------------------------------------------


def registered_domain(host: Any) -> str:
    """example.co.uk for www.news.example.co.uk.

    A short list of two-part suffixes; good enough to tell sources apart.
    """
    labels = [x for x in str(host).lower().strip(".").split(".") if x]
    if len(labels) <= DOMAIN_LABELS:
        return ".".join(labels)
    if ".".join(labels[-DOMAIN_LABELS:]) in MULTI_SUFFIX:
        return ".".join(labels[-SUFFIX_DOMAIN_LABELS:])
    return ".".join(labels[-DOMAIN_LABELS:])


def _window(words: list[str], start: int, size: int) -> list[str]:
    """The words from start on, at most size of them."""
    end = start + size
    return words[start:end]


def _shingles(text: Any, size: int = SHINGLE_WORDS) -> set[str]:
    words = _tokens(normalize(text))[:MAX_SHINGLE_WORDS]
    starts = range(max(1, len(words) - size + 1))
    return {" ".join(_window(words, start, size)) for start in starts}


def same_content(a: Any, b: Any, threshold: float = SAME_CONTENT_THRESHOLD) -> bool:
    """Two pages that are copies of each other (mirrors, syndicated) count as one."""
    sa, sb = _shingles(a), _shingles(b)
    if not sa or not sb:
        return False
    return len(sa & sb) / min(len(sa), len(sb)) >= threshold


def _citation_problem(name: str, url: Any) -> Json | None:
    """The result for an address that cannot be a source without loading it, or None."""
    if not isinstance(url, str) or not url.strip():
        return result(NOT_APPLICABLE, name, "an address is needed")
    if SEARCH_PAGES.search(url):
        return result(
            FAIL, name, "this is a search results page, not a source", [{"url": url}]
        )
    return None


def _status_failure(name: str, url: str, exc: Any) -> Json:
    """A server answer that is an error: gone pages fail, the others are doubts."""
    evidence = [{"url": url, "status": exc.status}]
    if exc.status in GONE_STATUSES:
        return result(FAIL, name, f"the page does not exist ({exc.status})", evidence)
    return result(
        INCONCLUSIVE, name, f"the page could not be read now ({exc.status})", evidence
    )


def _fetch_failure(name: str, url: str, exc: Any) -> Json:
    """The result for a page that could not be fetched."""
    if isinstance(exc, web_tools.HttpStatusError):
        return _status_failure(name, url, exc)
    if isinstance(exc, web_tools.UnsafeUrlError):
        detail = f"the address cannot be a source: {exc}"
        return result(FAIL, name, detail, [{"url": url}])
    if isinstance(exc, web_tools.UnsupportedContentError):
        return result(INCONCLUSIVE, name, str(exc), [{"url": url}])
    detail = f"the page could not be loaded: {exc}"
    return result(INCONCLUSIVE, name, detail, [{"url": url}])


def _quote_on_page(name: str, quote: Any, page: Json, evidence: list[Json]) -> Json:
    """The cited page contains the quote; a clipped page cannot prove an absence."""
    outcome = quote_in_source(quote, page.get("text", ""))
    clipped = bool(page.get("clipped")) and outcome["status"] == FAIL
    note = (
        " (the page was clipped, the quote may be in the part that was not read)"
        if clipped
        else ""
    )
    status = INCONCLUSIVE if note else outcome["status"]
    detail = "the page loads; " + outcome["detail"] + note
    return result(status, name, detail, evidence + outcome["evidence"])


def _title_overlap(title: Any, page_title: Any) -> float:
    """The share of the words of the cited title that the title of the page has."""
    wanted, got = set(_tokens(normalize(title))), set(_tokens(normalize(page_title)))
    return len(wanted & got) / len(wanted) if wanted else 0.0


def _judge_page(name: str, page: Json, url: str, quote: Any, title: Any) -> Json:
    """The result for a page that loaded: has it the quote, is it the cited one."""
    evidence = [
        {
            "url": page.get("url", url),
            "title": page.get("title", ""),
            "clipped": page.get("clipped", False),
            "signals": page.get("signals", []),
        }
    ]
    if quote:
        return _quote_on_page(name, quote, page, evidence)
    if title and _title_overlap(title, page.get("title", "")) < TITLE_OVERLAP_MIN:
        detail = (
            f"the page loads, but its title ('{page.get('title', '')}') "
            "hardly matches the cited one"
        )
        return result(INCONCLUSIVE, name, detail, evidence)
    return result(PASS, name, "the page loads and is a real page", evidence)


def make_citation_check(fetch: Callable[[str], Json]) -> Callable[..., Json]:
    """The citation check for a fetch function.

    citation_check(url, quote=None, title=None): the cited page loads, is not a search
    result page, and contains the quote. fetch(url) -> page dict of web_tools; raises
    WebError.
    """
    name = "citation"

    def citation_check(url: Any, quote: Any = None, title: Any = None) -> Json:
        problem = _citation_problem(name, url)
        if problem is not None:
            return problem
        try:
            page = fetch(url)
        except web_tools.WebError as exc:
            return _fetch_failure(name, url, exc)
        return _judge_page(name, page, url, quote, title)

    return citation_check


def _fact_in(fact: Any, text: str) -> bool:
    f, t = normalize(str(fact)), normalize(text)
    if f in t:
        return True
    digits = re.sub(r"[,\s]", "", f)  # 1,000 and 1000
    return bool(re.fullmatch(r"[\d.]+", digits)) and digits in re.sub(
        r"(?<=\d)[,\s](?=\d{3})", "", t
    )


def _disputed(snippet: Any, facts: list[str], width: int = DISPUTE_WINDOW) -> bool:
    """A correction marker (myth, false ...) within `width` characters of a fact.

    The marker alone is not enough: a search for 'X myth' returns pages about myths in
    general, and those mention the fact in passing.
    """
    text = normalize(snippet)
    for fact in facts:
        needle = normalize(str(fact))
        start = text.find(needle)
        while needle and start >= 0:
            first = max(0, start - width)
            last = start + len(needle) + width
            near = text[first:last]
            if DISPUTE.search(near):
                return True
            start = text.find(needle, start + 1)
    return False


def _around(fact: Any, text: str, width: int = AROUND_WIDTH) -> str:
    t = re.sub(r"\s+", " ", text)
    at = t.lower().find(str(fact).lower())
    if at < 0:
        return ""
    first = max(0, at - width)
    last = at + len(str(fact)) + width
    return t[first:last]


def _jaccard(a: Any, b: Any) -> float:
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if a | b else 0.0


def _clean_list(values: Any) -> list[str]:
    """The non-empty entries of a list as stripped texts."""
    items: list[Any] = values or []
    return [str(v).strip() for v in items if str(v).strip()]


class _Confirmation:
    """What one web confirmation has searched, fetched and found so far."""

    def __init__(
        self,
        search: Callable[..., Json],
        fetch: Callable[[str], Json],
        query: str,
        facts: list[str],
        settings: Json,
    ) -> None:
        """Start a confirmation of the facts by the query."""
        self.search, self.fetch, self.query, self.facts = search, fetch, query, facts
        self.settings = settings
        self.calls = {"searches": 0, "fetches": 0}
        self.notes: list[str] = []
        self.sources: list[Json] = []
        self.signals: list[Json] = []
        self.disputes: list[Json] = []
        self.mirrors = 0
        self.disconfirm_ran = 0
        self._domains: set[str] = set()
        self._texts: list[str] = []

    def search_for(self, query: str) -> Json:
        """One search with the language and time range of the settings."""
        found = self.search(
            query,
            count=SEARCH_COUNT,
            language=self.settings["language"],
            time_range=self.settings["time_range"],
        )
        self.calls["searches"] += 1
        return found

    def collect(self, found: Json) -> None:
        """Fetch the results of different domains and keep what contains the facts."""
        limit = self.settings["max_fetches"]
        for item in found.get("results", []):
            if len(self.sources) + self.mirrors >= limit:
                break
            if self.calls["fetches"] >= limit:
                break
            url: str = item["url"]
            domain = registered_domain(urlparse(url).hostname or "")
            if domain not in self._domains:
                self._domains.add(domain)
                self._visit(item, domain)

    def _visit(self, item: Json, domain: str) -> None:
        """Fetch one result and sort it: failed, no facts, a mirror or a source."""
        try:
            page = self.fetch(item["url"])
            self.calls["fetches"] += 1
        except web_tools.WebError as exc:
            self.calls["fetches"] += 1
            self.notes.append(f"{domain}: {exc}")
            return
        text = page.get("text", "")
        if page.get("signals"):
            self.signals.append({"domain": domain, "signals": page["signals"]})
        if not all(_fact_in(f, text) for f in self.facts):
            return
        if any(same_content(text, other) for other in self._texts):
            self.mirrors += 1
            return
        self._texts.append(text)
        self.sources.append(
            {
                "domain": domain,
                "url": page.get("url", item["url"]),
                "title": page.get("title", ""),
                "passage": _around(self.facts[0], text),
            }
        )

    def disconfirm(self) -> None:
        """Search for each disconfirming word and note the results that dispute."""
        for word in tuple(self.settings["disconfirming"] or ()):
            try:
                other = self.search_for(f"{self.query} {word}")
                self.disconfirm_ran += 1
            except web_tools.SearchError as exc:
                self.notes.append(f"disconfirming search '{word}' failed: {exc}")
                continue
            self._note_disputes(word, other)

    def _note_disputes(self, word: str, other: Json) -> None:
        for item in other.get("results", []):
            if _disputed(item.get("snippet", ""), self.facts):
                snippet = item.get("snippet", "")[:SNIPPET_CHARS]
                self.disputes.append(
                    {"url": item["url"], "snippet": snippet, "query": word}
                )

    def verdict(self, name: str) -> Json:
        """The result: disputes and too few sources leave it open."""
        minimum = self.settings["min_sources"]
        sources = len(self.sources)
        evidence = [
            {
                "sources": self.sources,
                "disputes": self.disputes,
                "mirrors_ignored": self.mirrors,
                "notes": self.notes,
                "injection_signals": self.signals,
                "calls": self.calls,
                "query": self.query,
            }
        ]
        if self.disputes:
            detail = (
                f"{sources} independent source(s) agree, but {len(self.disputes)} "
                "result(s) look like a correction or a debunking"
            )
        elif sources < minimum:
            ignored = f" ({self.mirrors} mirror(s) ignored)" if self.mirrors else ""
            detail = (
                f"{sources} of {int(minimum)} independent sources contain the "
                f"facts{ignored}"
            )
        elif not self.disconfirm_ran:
            detail = (
                f"{sources} independent sources agree, but the disconfirming search "
                "could not run"
            )
        else:
            detail = (
                f"{sources} independent sources contain the facts, no sign of a "
                "correction"
            )
            return result(PASS, name, detail, evidence)
        return result(INCONCLUSIVE, name, detail, evidence)


def make_web_confirm(
    search: Callable[..., Json], fetch: Callable[[str], Json]
) -> Callable[..., Json]:
    """The web confirmation for a search and a fetch function.

    web_confirm(entities, facts=None, claim=None, ...): independent confirmation on
    the web. search(query, count, language, time_range) and fetch(url) are the tools of
    web_tools. The query is built from the key entities and numbers (never from the
    wording of the claim); a disconfirming query always runs; at least `min_sources`
    independent domains (no mirrors) must contain all the facts; nothing found or
    disagreement is `inconclusive`, never `fail`. The settings `language`,
    `max_fetches`, `min_sources`, `disconfirming` and `time_range` are given by name.
    """
    name = "web_confirm"

    def web_confirm(
        entities: Any,
        facts: Any = None,
        claim: Any = None,
        *positional: Any,
        **extra: Any,
    ) -> Json:
        settings = _keywords(web_confirm, positional, extra, WEB_CONFIRM_DEFAULTS)
        entities = _clean_list(entities)
        facts = _clean_list(facts if facts is not None else entities)
        if not entities or not facts:
            return result(
                NOT_APPLICABLE, name, "key entities or numbers of the claim are needed"
            )
        query = " ".join(entities[:MAX_QUERY_ENTITIES])
        if claim and _repeats(query, claim):
            return result(
                NOT_APPLICABLE,
                name,
                "the query would repeat the wording of the claim: give the key "
                "entities and numbers only",
            )
        state = _Confirmation(search, fetch, query, facts, settings)
        try:
            found = state.search_for(query)
        except web_tools.SearchError as exc:
            return result(
                INCONCLUSIVE,
                name,
                f"no search backend answered: {exc}",
                [{"calls": state.calls}],
            )
        state.collect(found)
        state.disconfirm()
        return state.verdict(name)

    _declare(
        web_confirm,
        {
            "entities": inspect.Parameter.empty,
            "facts": None,
            "claim": None,
            **WEB_CONFIRM_DEFAULTS,
        },
    )
    return web_confirm


def _repeats(query: str, claim: Any) -> bool:
    """The query has nearly the words of the claim."""
    words = _jaccard(_tokens(normalize(query)), _tokens(normalize(claim)))
    return words > QUERY_REPEAT_MAX


# --- scripts: the model writes a check, the sandbox runs it -----------------------


def _clip(text: Any, limit: int) -> str:
    text = str(text)
    if len(text) <= limit:
        return text
    return text[:limit] + f"...[+{len(text) - limit} characters]"


def _script_problem(
    name: str, script: Any, router: Any, usable_web: bool
) -> Json | None:
    """The result for a script that cannot run at all, or None."""
    if not isinstance(script, str) or not script.strip():
        return result(NOT_APPLICABLE, name, "a script is needed")
    if router is None:
        return result(
            INCONCLUSIVE, name, "no sandbox is configured, scripts cannot run"
        )
    if not usable_web:
        return result(NOT_APPLICABLE, name, "web access for scripts is not configured")
    return None


def _run_script(
    router: Any, broker_factory: Callable[[], Any] | None, web: bool, call: Json
) -> tuple[Any, Any]:
    """Run the script in the sandbox (web: with a broker); (run, broker)."""
    operation = Operation(
        "web_script" if web else "compute",
        call["origin"],
        call["tainted"],
        call["stakes"],
    )
    broker = broker_factory() if web and broker_factory is not None else None
    if broker is not None:
        with broker:
            seconds = call["timeout"] or WEB_SCRIPT_TIMEOUT
            run = router.run(
                call["script"],
                call["data"],
                operation=operation,
                broker=broker,
                timeout=seconds,
            )
    else:
        seconds = call["timeout"] or SCRIPT_TIMEOUT
        run = router.run(
            call["script"], call["data"], operation=operation, timeout=seconds
        )
    return run, broker


def _script_evidence(run: Any, script: str, broker: Any) -> Json:
    """What a run shows: the script, its hash, the backend, the output."""
    evidence = {
        "run_status": run.status,
        "script_hash": run.script_hash,
        "script": _clip(script, SCRIPT_CLIP),
        "backend": run.backend,
        "tier": run.tier,
        "degraded": run.degraded,
        "seconds": round(run.seconds, SCRIPT_SECONDS_DIGITS),
        "stdout": _clip(run.stdout, STDOUT_CLIP),
        "result": run.result,
    }
    if broker is not None:
        evidence["web_log"] = broker.log
    return evidence


def _failed_run(name: str, run: Any, evidence: Json, data: Any) -> Json:
    """The result for a run that did not end in status ok: always inconclusive."""
    if run.status == "rejected":
        problems = "; ".join(run.problems[:PROBLEMS_SHOWN])
        return result(
            INCONCLUSIVE,
            name,
            f"the script was not run: {problems}",
            [dict(evidence, problems=run.problems)],
        )
    if run.status == "unavailable":
        message = _or_empty(run.error).get("message", "")
        return result(
            INCONCLUSIVE,
            name,
            f"no sandbox for this operation: {message}",
            [evidence],
        )
    error = _or_empty(run.error)
    where = f" (line {error['line']})" if error.get("line") else ""
    message = error.get("message", run.status)
    if error.get("type") == "KeyError" and is_dict(data):
        # so that a repair knows what exists
        keys = ", ".join(repr(k) for k in list(data)[:KEYS_SHOWN])
        message += f" (KeyError: `data` has only the keys {keys})"
    verb = SCRIPT_VERBS.get(run.status, run.status)
    return result(
        INCONCLUSIVE,
        name,
        f"the script {verb}: {message}{where}",
        [dict(evidence, error=error)],
    )


def _holds_result(name: str, report: Json, evidence: Json) -> Json:
    """The result for a script that reports `holds`; it must say what it used."""
    holds, values = report["holds"], report.get("values")
    if not isinstance(holds, bool):
        return result(INCONCLUSIVE, name, "`holds` must be true or false", [evidence])
    if not is_dict(values) or not values:
        said = "true" if holds else "false"
        return result(
            INCONCLUSIVE,
            name,
            f"the script says {said} but does not report the values it used, so it "
            "cannot be reviewed",
            [evidence],
        )
    fallback = (
        "the script confirms the claim" if holds else "the script refutes the claim"
    )
    detail = str(report.get("explanation") or fallback)
    return result(
        PASS if holds else FAIL,
        name,
        _clip(detail, DETAIL_CLIP),
        [dict(evidence, values=values)],
    )


def _value_result(name: str, report: Json, evidence: Json, expect: Any) -> Json:
    """The result for a script that reports a `value` for an expected value."""
    try:
        actual, wanted = parse_number(report["value"]), parse_number(expect)
        agrees = _agrees(wanted, actual, ARITHMETIC_TOLERANCE, expect)
    except (ValueError, TypeError):
        agrees = report["value"] == expect
    detail = f"the script computed {report['value']}, the claim says {expect}"
    return result(PASS if agrees else FAIL, name, detail, [evidence])


def _report_result(name: str, report: Any, evidence: Json, expect: Any) -> Json:
    """The result for what the script reported."""
    if is_dict(report) and "holds" in report:
        return _holds_result(name, report, evidence)
    if expect is not None and is_dict(report) and "value" in report:
        return _value_result(name, report, evidence, expect)
    return result(
        INCONCLUSIVE,
        name,
        "the script did not report `holds` (or `value` with an expected value)",
        [evidence],
    )


def make_script_check(
    router: Any, broker_factory: Callable[[], Any] | None = None, web: bool = False
) -> Callable[..., Json]:
    """The script check for a sandbox router.

    script_check(script, data=None, expect=None, ...): a script written for a claim
    runs in the sandbox (sandbox.py) and its result is the evidence. The contract of
    the script: `result = {"holds": True | False, "values": {the numbers and facts it
    used}, "explanation": "..."}` (see sandbox.SCRIPT_GUIDE). Because a script written
    by the model that made the claim can share its misconception (HC3), a verdict
    needs the values: a script that does not say what it used cannot be reviewed, so
    it stays inconclusive. The script text, its hash, the output and the backend are in
    the evidence. web=True: the script may use `web.get` / `web.search` through the
    broker (broker_factory() makes one per run); such a script is a strong-tier
    operation (podman). `tainted` says that the input comes from unchecked web or
    file text. The settings `tainted`, `origin`, `stakes` and `timeout` are given by
    name.
    """
    name = "script_web" if web else "script"

    def script_check(
        script: Any,
        data: Any = None,
        expect: Any = None,
        *positional: Any,
        **extra: Any,
    ) -> Json:
        call = {
            **_keywords(script_check, positional, extra, SCRIPT_CHECK_DEFAULTS),
            "script": script,
            "data": data,
        }
        usable_web = not web or broker_factory is not None
        problem = _script_problem(name, script, router, usable_web)
        if problem is not None:
            return problem
        run, broker = _run_script(router, broker_factory, web, call)
        evidence = _script_evidence(run, script, broker)
        if run.status != "ok":
            return _failed_run(name, run, evidence, data)
        return _report_result(name, run.result, evidence, expect)

    _declare(
        script_check,
        {
            "script": inspect.Parameter.empty,
            "data": None,
            "expect": None,
            **SCRIPT_CHECK_DEFAULTS,
        },
    )
    return script_check


def _plural(kind: str) -> str:
    """The kind as a plural: 'number' -> 'numbers', but 'dict with 2 keys' stays."""
    if kind.startswith(("dict", "list")) or kind.endswith("s"):
        return kind
    return kind + "s"


def _scalar_kind(value: Any) -> str | None:
    """The kind of a number, a text, a truth value or null; None for other values."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true or false"
    if isinstance(value, (int, float)):
        return "number"
    return "text" if isinstance(value, str) else None


def _dict_kind(value: dict[Any, Any], depth: int) -> str:
    if not value:
        return "dict"
    if depth >= MAX_KIND_DEPTH:
        return f"dict with {len(value)} keys"
    keys = ", ".join(
        f"{k} ({_kind(v, depth + 1)})" for k, v in list(value.items())[:KEYS_SHOWN]
    )
    return "dict with the keys: " + keys


def _dict_list_kind(value: list[Any] | tuple[Any, ...], depth: int) -> str:
    keys = ", ".join(
        f"{k} ({_kind(v, depth + MAX_KIND_DEPTH)})"
        for k, v in list(value[0].items())[:KEYS_SHOWN]
    )
    return f"list of {len(value)} dicts, each with the keys: {keys}"


def _list_kind(value: list[Any] | tuple[Any, ...], depth: int) -> str:
    if not value:
        return "empty list"
    if all(is_dict(v) for v in value) and depth < MAX_KIND_DEPTH and value[0]:
        return _dict_list_kind(value, depth)
    kinds = {_kind(v, depth + 1) for v in value}
    if len(kinds) == 1:
        return f"list of {len(value)} {_plural(next(iter(kinds)))}"
    return f"list of {len(value)} mixed values"


def _kind(value: Any, depth: int = 0) -> str:
    """The kind of a value as words (names and kinds, never the values)."""
    scalar = _scalar_kind(value)
    if scalar is not None:
        return scalar
    if is_dict(value):
        return _dict_kind(value, depth)
    if is_sequence(value):
        return _list_kind(value, depth)
    return type(value).__name__


def describe_data(data: Any, hint: Any = "") -> str:
    """The shape of the input of a script as text, made from the real data.

    Names and kinds, never the values, so that the model that writes the script cannot
    misread it: '`data` is a dict with the keys: numbers (list of 4 numbers), claimed
    (number)'. `hint` (what the keys mean) is appended.
    """
    text = "`data` is a " + _kind(data)
    return text + (". " + str(hint).strip() if str(hint).strip() else "")


def build_script_checks(
    router: Any, broker_factory: Callable[[], Any] | None = None
) -> Json:
    """The functions of the script checks for a sandbox router.

    For web scripts also a function that makes a broker per run
    (sandbox.SandboxRouter).
    """
    return {
        "script_check": make_script_check(router, broker_factory, web=False),
        "script_check_web": make_script_check(router, broker_factory, web=True),
    }


# --- the registry and the runner --------------------------------------------------

OFFLINE_FUNCTIONS.update(
    {
        "describe_data": describe_data,
        "quote_in_source": quote_in_source,
        "arithmetic_claim": arithmetic_claim,
        "unit_conversion": unit_conversion,
        "date_claim": date_claim,
        "schema_valid": schema_valid,
        "schedule_overlap": schedule_overlap,
    }
)


def build_web_checks(search: Callable[..., Json], fetch: Callable[[str], Json]) -> Json:
    """The functions of the web checks for the given tools.

    search(query, count, language, time_range) -> dict, fetch(url) -> dict.
    """
    return {
        "citation_check": make_citation_check(fetch),
        "web_confirm": make_web_confirm(search, fetch),
    }


def combine(results: list[Json]) -> Json:
    """The one rule (HC1): any fail decides; passes are evidence.

    Inconclusive or nothing applicable leaves the claim open for the next stage.
    Returns {"status": fail | pass | open | not_applicable, "verdict": contradicted |
    supported | open | none}.
    """
    applicable = [r for r in results if r["status"] != NOT_APPLICABLE]
    if not applicable:
        return {"status": "not_applicable", "verdict": "none"}
    if any(r["status"] == FAIL for r in applicable):
        return {"status": "fail", "verdict": "contradicted"}
    if all(r["status"] == PASS for r in applicable):
        return {"status": "pass", "verdict": "supported"}
    return {"status": "open", "verdict": "open"}


def _cost_order(entry: Json) -> tuple[Any, Any]:
    """The cheapest check first, then by name."""
    return _or_empty(entry.get("cost")).get("seconds", 0), entry["id"]


class CheckRunner:
    """Runs the hard checks that apply to a claim.

    A claim is {"type": quotation | citation | numeric | unit | date | structured |
    schedule | fact, "text": "...", "data": {fields}}. The checks come from the library
    (nodes tagged 'check' that declare the claim type), cheapest first; a check whose
    required fields are missing in `data` is skipped.
    """

    def __init__(
        self,
        library: Any,
        functions: Callable[[], Json],
        tools: Callable[[], Any] | None = None,
        sandbox: Any = None,
    ) -> None:
        """Remember where the checks come from.

        functions: callable returning {name: function} (looked up at run time); tools:
        callable returning the names of tools that exist; sandbox: a SandboxRouter or
        None (without a working sandbox the script checks are not offered, they are
        never run unprotected).
        """
        self.library, self._functions = library, functions
        self._tools, self.sandbox = tools or (lambda: None), sandbox

    def _may_run_code(self, entry: Json, claim: Json, sandboxed: bool) -> bool:
        """A script check runs only where a backend can run it (never weakened)."""
        safety = _or_empty(entry.get("safety"))
        if not safety.get("runs_code"):
            return True
        if not sandboxed:
            return False
        # a script that reads the web is a strong-tier operation: skip it when no
        # backend can run it (the run itself would be refused, never weakened)
        kind = "web_script" if safety.get("reads_web") else "compute"
        operation = Operation(
            kind, "model", bool(claim.get("tainted")), claim.get("stakes", "normal")
        )
        return bool(self.sandbox.available_for(operation))

    def _applies(self, entry: Json, claim: Json, functions: Json) -> bool:
        """The entry is a code check that is available and declares the claim type."""
        if entry["kind"] != "code" or entry["body"]["function"] not in functions:
            return False
        types = _or_empty(entry.get("applies_to")).get("claim_types", [])
        return claim.get("type", "") in types

    def _candidates(
        self, claim: Json, functions: Json, include_web: bool, sandboxed: bool
    ) -> list[Json]:
        """The entries of the library that apply to the claim, cheapest first."""
        chosen = self.library.select(
            "node",
            tags=["check"],
            applies_to={"claim_types": claim.get("type", "")},
            allow_web=include_web,
            allow_code=sandboxed,
            tools=self._tools(),
            sandbox=sandboxed,
        )
        entries = (
            self.library.resolve(item["ref"], "node", allow_draft=True)
            for item in chosen["selected"]
        )
        candidates = [
            entry
            for entry in entries
            if self._applies(entry, claim, functions)
            and self._may_run_code(entry, claim, sandboxed)
        ]
        candidates.sort(key=_cost_order)
        return candidates

    def _arguments(
        self, entry: Json, claim: Json, data: Json, properties: Json
    ) -> Json:
        """The arguments of a check: the data it declares, the claim, the defaults."""
        kwargs = {k: v for k, v in data.items() if k in properties}
        if "claim" in properties and "claim" not in kwargs and claim.get("text"):
            kwargs["claim"] = claim["text"]
        for key in SANDBOX_KEYS:  # what the sandbox needs to choose its wall
            if key in properties and key not in kwargs and key in claim:
                kwargs[key] = claim[key]
        defaults = {
            k: spec["default"]
            for k, spec in _or_empty(entry.get("params")).items()
            if k not in kwargs and "default" in spec
        }
        return {**kwargs, **defaults}

    def _attempt(
        self, entry: Json, claim: Json, functions: Json
    ) -> tuple[Json | None, Json]:
        """Run one check; (its outcome or None when skipped, its line of the trace)."""
        data = claim.get("data", {})
        schema = _or_empty(entry.get("inputs")).get("schema", {})
        missing = [k for k in schema.get("required", []) if k not in data]
        ref = f"{entry['id']}@{int(entry['version'])}"
        if missing:
            return None, {"ref": ref, "skipped": "missing " + ", ".join(missing)}
        kwargs = self._arguments(entry, claim, data, schema.get("properties", {}))
        began = time.time()
        try:
            outcome = functions[entry["body"]["function"]](**kwargs)
        except Exception as exc:  # a check that breaks is inconclusive, not fatal
            detail = f"the check failed: {type(exc).__name__}: {exc}"
            outcome = result(INCONCLUSIVE, entry["id"], detail)
        outcome = dict(outcome, ref=ref)
        milliseconds = int((time.time() - began) * MILLISECONDS)
        line = {
            "ref": ref,
            "status": outcome["status"],
            "detail": outcome["detail"],
            "ms": milliseconds,
        }
        return outcome, line

    def run(
        self, claim: Any, include_web: bool = False, fail_fast: bool = True
    ) -> Json:
        """Run the checks that apply to the claim and combine their results."""
        started = time.time()
        if not is_dict(claim) or not is_dict(claim.get("data", {})):
            return {
                "status": "not_applicable",
                "verdict": "none",
                "results": [],
                "trace": [],
                "detail": "a claim needs a type and data fields",
            }
        functions = self._functions()
        sandboxed = self.sandbox is not None and self.sandbox.available
        candidates = self._candidates(claim, functions, include_web, sandboxed)
        results: list[Json] = []
        trace: list[Json] = []
        for entry in candidates:
            outcome, line = self._attempt(entry, claim, functions)
            trace.append(line)
            if outcome is None:
                continue
            results.append(outcome)
            if fail_fast and outcome["status"] == FAIL:
                break
        seconds = round(time.time() - started, RUN_SECONDS_DIGITS)
        return dict(combine(results), results=results, trace=trace, seconds=seconds)


# --- number check (Plan iteration 1, specs/number-gate: REQ-NUM-001 to 006) --------


def _special_dimension(word: str) -> tuple[str, float] | None:
    """(dimension, factor) of a percent or money word, or None."""
    if word in PERCENT:
        return "percent", 1.0
    if word in MONEY:
        return "money:" + MONEY[word], 1.0
    return None


def _dimension(word: str) -> tuple[str, float] | None:
    """(dimension, factor to its base unit) of a unit word, or None."""
    word = word.lower()
    special = _special_dimension(word)
    if special is not None:
        return special
    if word in NOT_UNITS:
        return None
    unit = _unit(word)
    return next(
        ((d, table[unit]) for d, table in _UNITS.items() if unit in table), None
    )


def _scale_and_unit(words: list[str], symbol: str) -> tuple[float, Any]:
    """The scale word ('million'), then the unit, taken from the front of the words."""
    scale = 1.0
    if words and words[0].lower() in SCALES:
        scale = SCALES[words.pop(0).lower()]
    unit = _dimension(words[0]) if words else None
    if unit:
        words.pop(0)
    elif symbol in MONEY_SYMBOLS:
        unit = ("money:" + MONEY[symbol], 1.0)
    return scale, unit


def _quantity_at(text: str, match: re.Match[str]) -> Json | None:
    """The quantity written at a number of the text, or None for no number."""
    try:
        value = parse_number(match.group())
    except ValueError:
        return None
    head = text[: match.start()].rstrip()
    # a currency symbol may stand between a bound and its number ("less than $ 44")
    symbol = head[-1:]
    before = head.rstrip("".join(MONEY_SYMBOLS)).rstrip()
    tail = match.end()
    after = text[tail:]
    words = WORD.findall(re.split(r"[.;!?]\s|\d", after, maxsplit=1)[0])
    scale, unit = _scale_and_unit(words, symbol)
    bound = next((c for phrase, c in BOUNDS if before.lower().endswith(phrase)), None)
    nouns = {
        w.lower().rstrip("s") for w in words[:NOUN_WORDS] if w.lower() not in FILLER
    }
    return {
        "value": value,
        "raw": match.group(),
        "scale": scale,
        "unit": unit,
        "bound": bound,
        "nouns": nouns,
    }


def _quantities(text: str) -> list[Json]:
    """The numbers of a text as quantities.

    Value, scale word, unit dimension, bound, and the content words that follow (up to
    three).
    """
    found: list[Json] = []
    for match in NUMBER.finditer(text):
        quantity = _quantity_at(text, match)
        if quantity is not None:
            found.append(quantity)
    return found


def _same_quantity(claimed: Json, seen: Json) -> bool:
    """REQ-NUM-006: the same unit dimension, or (when one side has none) the same noun.

    The noun is one of the three words after the number ("50 crore" and "18 Crore").
    """
    if claimed["unit"] and seen["unit"]:
        return claimed["unit"][0] == seen["unit"][0]
    return bool(claimed["nouns"] & seen["nouns"])


def _holds(claimed: Json, seen: Json) -> bool:
    """Does the evidence value keep the claim?

    The evidence value is expressed in the unit and scale of the claim (REQ-NUM-001,
    -003, -005).
    """
    unit = claimed["unit"][1] if claimed["unit"] else 1.0
    seen_unit = seen["unit"][1] if seen["unit"] else 1.0
    actual = seen["value"] * seen["scale"] * seen_unit / (claimed["scale"] * unit)
    bound, limit = claimed["bound"], claimed["value"]
    if bound:
        return BOUND_TESTS[bound](actual, limit)
    return _agrees(limit, actual, NUMBER_TOLERANCE, claimed["raw"])


def _judge_quantity(claimed: Json, seen_values: list[Json]) -> str | None:
    """Pass, fail or None (nothing of the evidence decides) for one claimed quantity.

    A bound in the evidence ("more than 23 million") decides nothing.
    """
    deciding = [s for s in seen_values if _same_quantity(claimed, s) and not s["bound"]]
    if not deciding:
        return None
    return PASS if any(_holds(claimed, s) for s in deciding) else FAIL


def number_check(claim: Any, evidence: Any) -> Json:
    """Compares the numbers of a claim with the values of the same quantity in evidence.

    Status: pass, fail (the evidence states the quantity with another value),
    inconclusive (nothing of the evidence decides) or not_applicable (no evidence, or
    no number in the claim). The detail is at most 200 characters.
    """
    name = "number_check"
    if not str(evidence).strip():
        return result(NOT_APPLICABLE, name, "no evidence")
    claimed = _quantities(str(claim))
    if not claimed:
        return result(NOT_APPLICABLE, name, "the claim has no number")
    seen = _quantities(str(evidence))
    verdicts = [(c, _judge_quantity(c, seen)) for c in claimed]
    for status, text in (
        (FAIL, "the evidence gives another value for {}"),
        (PASS, "the evidence agrees with {}"),
    ):
        hit = next((c for c, v in verdicts if v == status), None)
        if hit:
            return result(
                status,
                name,
                text.format(hit["raw"])[:DETAIL_LIMIT],
                [{"claimed": hit["raw"]}],
            )
    return result(INCONCLUSIVE, name, "no value of the same quantity in the evidence")
