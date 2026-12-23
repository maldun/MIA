# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Claims out of prose (ui/REQUIREMENTS_CORE.md 13.1, step 5).

The stage that turns an answer or a document into the structured claims that the
checks accept. This module holds the two things every extractor needs, whatever it is
made of:

  score_extraction(source, predicted, gold)   how good a list of claims is, against the
                                              claims a person found in the same text
  extract_claims_rules(text)                  a baseline extractor made of patterns,
                                              without a model

A claim is {"type", "text", "data"}. `text` is a **verbatim span of the source** (a
sentence or part of it): that is what makes an invented claim detectable by code (the
quote check of the library), `type` is the claim type of the checks and `data` has the
fields that type needs:

  numeric    {"expression": "12*1.5+3", "value": 21}             an arithmetic statement
  unit       {"value": 5, "from_unit": "km", "to_unit": "mi", "result_value": 3.1}
                                                                 a conversion
  date       {"kind": "weekday", "date": "2000-01-01", "weekday": "Saturday"}
                                                  calendar facts (see checks.date_claim)
  fact       {"entities": ["Eiffel Tower"], "facts": ["330 metres"]}
                                              a statement about the world that the web
                                              can confirm
  quotation  {"quote": "...", "attributed_to": "Eiffel"}      somebody is quoted
  citation   {"url": "https://...", "quote": "..."}            a source is cited

Not claims: opinions, questions, advice, instructions, hedged statements ("might",
"probably"), and statements that somebody else makes ("critics say ..."), unless the
statement is a quotation.
"""

import difflib
import json
import re
from collections.abc import Callable, Mapping
from typing import Any, cast

from . import checks
from .checks_constants import ALIASES, UNITS, WEEKDAYS
from .extraction_constants import (
    CLAIM_TYPES,
    DEFAULT_SNAP,
    EXTRACTION_GUIDE,
    FUNCTIONS,
    HEDGES,
    MAX_FACT_ITEMS,
    OVERLAP_SHARE,
    PERCENT,
    REQUIRED_DATA,
    SAME_NUMBER_TOLERANCE,
    SIGN_REPLACEMENTS,
    STRUCTURED,
    WORD_OPERATORS,
)
from .json_types import Json, is_dict, is_list

__all__ = [
    "CLAIM_TYPES",
    "EXTRACTION_GUIDE",
    "FUNCTIONS",
    "HEDGES",
    "REQUIRED_DATA",
    "STRUCTURED",
    "anchor_claims",
    "data_differences",
    "extract_claims_rules",
    "score_extraction",
    "tidy_claims",
    "validate_claim",
]


def _missing_data(claim: Json, data: Json) -> list[str]:
    """The fields of the data that the type of the claim needs and that are empty."""
    required = cast(Mapping[Any, tuple[str, ...]], REQUIRED_DATA)
    return [
        f"data.{key} is needed for a {claim.get('type')} claim"
        for key in required.get(claim.get("type"), ())
        if key not in data or data[key] in (None, "", [])
    ]


def validate_claim(claim: Any) -> list[str]:
    """Problems of one extracted claim as a list of messages.

    Empty means the claim has the shape the checks need.
    """
    if not is_dict(claim):
        return ["a claim must be an object"]
    problems: list[str] = []
    if claim.get("type") not in CLAIM_TYPES:
        problems.append("type must be one of " + ", ".join(CLAIM_TYPES))
    if not isinstance(claim.get("text"), str) or not claim.get("text", "").strip():
        problems.append("text (a verbatim span of the source) is needed")
    data = claim.get("data")
    if not is_dict(data):
        problems.append("data must be an object")
    else:
        problems.extend(_missing_data(claim, data))
    return problems


# --- scoring -----------------------------------------------------------------------


def _norm(text: Any) -> list[str]:
    plain = checks.normalize(str(text)).replace("'", "")
    return re.sub(r"[^\w\s.]", " ", plain).split()


def _norm_text(text: Any) -> str:
    return " ".join(_norm(text))


def _overlap(a: Any, b: Any) -> bool:
    """Do two spans of text say the same thing.

    One contains the other (normalised) or most of their words are shared.
    """
    na, nb = _norm_text(a), _norm_text(b)
    if not na or not nb:
        return False
    if na in nb or nb in na:
        return True
    wa, wb = set(na.split()), set(nb.split())
    return len(wa & wb) / len(wa | wb) >= OVERLAP_SHARE


def _number(value: Any) -> float | None:
    try:
        return checks.parse_number(value)
    except (ValueError, TypeError):
        return None


def _same_value(predicted: Any, wanted: Any) -> bool:
    a, b = _number(predicted), _number(wanted)
    if a is not None and b is not None and not isinstance(predicted, bool):
        return abs(a - b) <= SAME_NUMBER_TOLERANCE * max(1.0, abs(b))
    return _norm_text(predicted) == _norm_text(wanted)


def _same_expression(predicted: Any, wanted: Any) -> bool:
    """The same arithmetic: equal values, else the same text.

    So 3 + 12 * 1.5 is 12 * 1.5 + 3.
    """
    try:
        a = checks.evaluate_two_ways(str(predicted))[0]
        b = checks.evaluate_two_ways(str(wanted))[0]
    except checks.ExpressionError:
        return _norm_text(predicted) == _norm_text(wanted)
    return abs(a - b) <= SAME_NUMBER_TOLERANCE * max(1.0, abs(b))


def _unit_name(text: Any) -> str:
    """The unit as the checks name it: no degree sign, no blanks, aliases resolved."""
    unit = re.sub(r"[°\s]", "", str(text).lower().replace("µ", "u"))
    return ALIASES.get(unit, unit)


def _same_unit(predicted: Any, wanted: Any) -> bool:
    return _unit_name(predicted) == _unit_name(wanted)


def _same_date(predicted: Any, wanted: Any) -> bool:
    try:
        return checks.parse_date(predicted) == checks.parse_date(wanted)
    except (ValueError, TypeError, AttributeError):
        return _norm_text(predicted) == _norm_text(wanted)


def _weekday(text: Any) -> int | None:
    return WEEKDAYS.get(str(text).strip().lower().rstrip("."))


def _same_weekday(predicted: Any, wanted: Any) -> bool:
    a, b = _weekday(predicted), _weekday(wanted)
    return a is not None and a == b


def _mentioned(wanted: Any, items: list[str]) -> bool:
    """Does one of the items contain the wanted text, or the other way round."""
    text = _norm_text(wanted)
    return any(text in item or item in text for item in items if item)


def _contains_all(predicted: Any, wanted: Any) -> bool:
    """Every wanted item occurs in the predicted list.

    Normalised, a longer text that contains the item is fine.
    """
    given = predicted if is_list(predicted) else [predicted]
    items = [_norm_text(p) for p in given]
    return all(_mentioned(w, items) for w in wanted)


def _either_contains(predicted: Any, wanted: Any) -> bool:
    a, b = _norm_text(predicted), _norm_text(wanted)
    return b in a or a in b


def _same_url(predicted: Any, wanted: Any) -> bool:
    return str(predicted).strip().rstrip("/") == str(wanted).strip().rstrip("/")


_FIELD_RULES: dict[str, Callable[[Any, Any], bool]] = {
    "expression": _same_expression,
    "from_unit": _same_unit,
    "to_unit": _same_unit,
    "date": _same_date,
    "weekday": _same_weekday,
    "start": _same_date,
    "end": _same_date,
    "birth": _same_date,
    "on": _same_date,
    "a": _same_date,
    "b": _same_date,
    "result_date": _same_date,
    "entities": _contains_all,
    "facts": _contains_all,
    "quote": _either_contains,
    "attributed_to": _either_contains,
    "url": _same_url,
}


def data_differences(predicted_data: Any, gold_data: Any) -> list[str]:
    """The keys of the gold data that the predicted data gets wrong or lacks.

    Extra keys are fine.
    """
    wrong: list[str] = []
    gold: Json = gold_data or {}
    for key, wanted in gold.items():
        rule = _FIELD_RULES.get(key, _same_value)
        if key not in (predicted_data or {}) or not rule(predicted_data[key], wanted):
            wrong.append(key)
    return wrong


def _match_one(predicted: list[Json], used: set[int], g: Json) -> tuple[str, Json, int]:
    """How a gold claim was met: the kind, its entry and the predicted claim used."""
    near = [
        i
        for i, p in enumerate(predicted)
        if i not in used and _overlap(str(p.get("text", "")), g["anchor"])
    ]
    same_type = [i for i in near if predicted[i].get("type") == g["type"]]
    good = [
        i
        for i in same_type
        if not data_differences(predicted[i].get("data"), g.get("data"))
    ]
    if good:
        return "matched", {"anchor": g["anchor"], "type": g["type"]}, good[0]
    if same_type:
        got = predicted[same_type[0]].get("data")
        entry = {
            "anchor": g["anchor"],
            "type": g["type"],
            "keys": data_differences(got, g.get("data")),
            "got": got,
        }
        return "wrong_data", entry, same_type[0]
    if near:
        entry = {
            "anchor": g["anchor"],
            "wanted": g["type"],
            "got": predicted[near[0]].get("type"),
        }
        return "wrong_type", entry, near[0]
    return "missed", {"anchor": g["anchor"], "type": g["type"]}, -1


def _brief(claim: Json) -> Json:
    return {"text": claim.get("text"), "type": claim.get("type")}


def score_extraction(source: Any, predicted: Any, gold: Any) -> Json:
    """Compare extracted claims with the gold claims of a text.

    Every gold claim is matched, wrongly typed, has wrong data or is missed; every
    predicted claim is matched, spurious (no gold claim at that place), a duplicate, or
    unanchored (its text is not a verbatim span of the source). ok means a perfect
    extraction for this text.
    """
    given: list[Any] = predicted or []
    predicted = [p for p in given if is_dict(p)]
    gold = list(gold or [])
    used: set[int] = set()
    found: dict[str, list[Json]] = {
        "matched": [],
        "wrong_data": [],
        "wrong_type": [],
        "missed": [],
    }
    for g in gold:
        kind, entry, index = _match_one(predicted, used, g)
        if index >= 0:
            used.add(index)
        found[kind].append(entry)
    spurious: list[Json] = []
    duplicates: list[Json] = []
    for i, p in enumerate(predicted):
        if i in used:
            continue
        near = any(_overlap(str(p.get("text", "")), g["anchor"]) for g in gold)
        (duplicates if near else spurious).append(_brief(p))
    unanchored = [
        _brief(p)
        for p in predicted
        if checks.quote_in_source(str(p.get("text", "")), source)["status"] != "pass"
    ]
    invalid = [
        {"text": p.get("text"), "problems": validate_claim(p)}
        for p in predicted
        if validate_claim(p)
    ]
    ok = not (
        found["wrong_data"]
        or found["wrong_type"]
        or found["missed"]
        or spurious
        or duplicates
        or unanchored
        or invalid
    )
    return {
        "gold": len(gold),
        "predicted": len(predicted),
        "matched": len(found["matched"]),
        "wrong_data": found["wrong_data"],
        "wrong_type": found["wrong_type"],
        "missed": found["missed"],
        "spurious": spurious,
        "duplicates": duplicates,
        "unanchored": unanchored,
        "invalid": invalid,
        "ok": ok,
    }


# --- a baseline without a model ----------------------------------------------------

_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z“\"(])")
_NUM = r"\d[\d,]*(?:\.\d+)?"
_UNIT_WORDS = "|".join(
    sorted(
        {u for table in UNITS.values() for u in table} | set(ALIASES) | {"c", "f", "k"},
        key=len,
        reverse=True,
    )
)
_UNIT_VERB = (
    r"(?:=|is|are|equals|converts to|corresponds to|is about|is roughly"
    r"|is approximately|are about|are roughly|is equal to|\u2248)"
)
_UNIT = re.compile(
    rf"(?P<v>{_NUM})\s*(?P<a>[\u00b0]?(?:{_UNIT_WORDS}))\b\s*{_UNIT_VERB}\s*"
    rf"(?:about |roughly |approximately |around )?(?P<r>{_NUM})\s*"
    rf"(?P<b>[\u00b0]?(?:{_UNIT_WORDS}))\b",
    re.IGNORECASE,
)
# the signs of an arithmetic statement: x for times, the signs of the schoolbook
_SIGNS = "-+*/x\u00d7\u00f7^"
_ARITH = re.compile(
    rf"(?P<e>(?:{_NUM}\s*[{_SIGNS}]\s*)+{_NUM})\s*(?:=|equals|is)\s*(?P<v>{_NUM})",
    re.IGNORECASE,
)
_WORD_ARITH = re.compile(
    rf"(?P<e>{_NUM}(?:\s+(?:plus|minus|times|multiplied by|divided by|over)\s+{_NUM})"
    rf"+)\s+(?:is|equals)\s+(?P<v>{_NUM})",
    re.IGNORECASE,
)
_WEEKDAY = re.compile(
    r"(?P<d>(?:\d{4}-\d{2}-\d{2})|(?:[A-Z][a-z]+ \d{1,2}, \d{4})"
    r"|(?:\d{1,2} [A-Z][a-z]+ \d{4}))\s+(?:was|is) a "
    r"(?P<w>Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)"
)
_LEAP = re.compile(r"(?P<y>\d{4}) (?P<w>was|is) (?P<n>not )?a leap year")
_URL = re.compile(r"https?://[^\s)\]>,;\"']+[^\s)\]>,;.\"']")
_QUOTE = re.compile(r"[“\"]([^”\"]{12,})[”\"]")
_NAME = r"[A-Z][\w.'-]*(?:\s+[A-Z][\w.'-]*)*"
_SAYS = r"(?:said|says|wrote|writes|stated|states)"
_ATTRIBUTION = re.compile(
    rf"(?:according to|by|said|says|wrote|writes|stated|states)\s+({_NAME})"
    rf"|({_NAME})\s+{_SAYS}"
)
_CAPITALISED = re.compile(
    r"\b([A-Z][\w'-]*(?:\s+(?:(?:of|the|de|von|van)\s+)?[A-Z][\w'-]*)*)"
)
_FACT_NUMBER = re.compile(
    r"\b(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?:\s+(?:percent|%|metres|meters|km"
    r"|kilometres|kilometers|miles|feet|years|people|million|billion|tons|tonnes|kg"
    r"|degrees))?",
    re.IGNORECASE,
)
_INSTRUCTION = re.compile(r"\b(should|must|please|try|use|consider)\b", re.IGNORECASE)
_QUOTER = re.compile(r"\b(said|says|wrote|writes|stated|states|according to)\b")
_STOP_ENTITIES = frozenset(
    {
        "The",
        "A",
        "An",
        "It",
        "This",
        "That",
        "These",
        "Those",
        "In",
        "On",
        "At",
        "He",
        "She",
        "They",
        "We",
        "I",
        "Its",
        "His",
        "Her",
        "Their",
        "And",
        "But",
        "So",
        "Today",
        "However",
    }
)


def _as_number(text: str) -> float:
    return float(text.replace(",", ""))


def _sentences(text: Any) -> list[str]:
    parts = (s.strip() for s in _SENTENCE.split(str(text).strip()))
    return [s for s in parts if s]


def _citation(sentence: str) -> Json | None:
    url = _URL.search(sentence)
    if not url:
        return None
    data = {"url": url.group(0)}
    quote = _QUOTE.search(sentence)
    if quote:
        data["quote"] = quote.group(1)
    return {"type": "citation", "text": sentence, "data": data}


def _quotation(sentence: str) -> Json | None:
    quote = _QUOTE.search(sentence)
    if not (quote and _QUOTER.search(sentence)):
        return None
    who = _ATTRIBUTION.search(sentence)
    name = (who.group(1) or who.group(2)).strip() if who else ""
    data = {"quote": quote.group(1), "attributed_to": name}
    return {"type": "quotation", "text": sentence, "data": data}


def _expression(written: str) -> str:
    """The arithmetic as the checks read it: signs for words, no commas, no blanks."""
    for word, sign in WORD_OPERATORS:
        written = re.sub(rf"\s+{word}\s+", f" {sign} ", written)
    for old, new in SIGN_REPLACEMENTS:
        written = written.replace(old, new)
    return re.sub(r"\s+", "", written)


def _numeric(sentence: str) -> Json | None:
    found = _ARITH.search(sentence) or _WORD_ARITH.search(sentence)
    if not found:
        return None
    data = {
        "expression": _expression(found.group("e")),
        "value": _as_number(found.group("v")),
    }
    return {"type": "numeric", "text": sentence, "data": data}


def _conversion(sentence: str) -> Json | None:
    found = _UNIT.search(sentence)
    if not found:
        return None
    data = {
        "value": _as_number(found.group("v")),
        "from_unit": found.group("a").lstrip("°"),
        "to_unit": found.group("b").lstrip("°"),
        "result_value": _as_number(found.group("r")),
    }
    return {"type": "unit", "text": sentence, "data": data}


def _weekday_claim(sentence: str) -> Json | None:
    found = _WEEKDAY.search(sentence)
    if not found:
        return None
    data = {"kind": "weekday", "date": found.group("d"), "weekday": found.group("w")}
    return {"type": "date", "text": sentence, "data": data}


def _leap_year(sentence: str) -> Json | None:
    found = _LEAP.search(sentence)
    if not found:
        return None
    data = {
        "kind": "leap_year",
        "year": int(found.group("y")),
        "leap": (found.group("w") is not None) and not found.group("n"),
    }
    return {"type": "date", "text": sentence, "data": data}


def _entities(sentence: str) -> list[str]:
    """The names of a sentence: "The Eiffel Tower" is "Eiffel Tower"."""
    entities: list[str] = []
    for found in _CAPITALISED.findall(sentence):
        words = found.split()
        while words and words[0] in _STOP_ENTITIES:
            words = words[1:]
        if words and " ".join(words) not in entities:
            entities.append(" ".join(words))
    return entities


def _fact(sentence: str) -> Json | None:
    entities = _entities(sentence)
    numbers = [m.group(0).strip() for m in _FACT_NUMBER.finditer(sentence)]
    if not (entities and numbers) or _INSTRUCTION.search(sentence):
        return None
    data = {"entities": entities[:MAX_FACT_ITEMS], "facts": numbers[:MAX_FACT_ITEMS]}
    return {"type": "fact", "text": sentence, "data": data}


def _sentence_claim(sentence: str) -> Json | None:
    """The claim of one sentence: the first pattern that fits, none for a hedge."""
    claim = _citation(sentence) or _quotation(sentence)
    if claim:
        return claim
    if HEDGES.search(sentence):
        return None
    for detect in (_numeric, _conversion, _weekday_claim, _leap_year, _fact):
        claim = detect(sentence)
        if claim:
            return claim
    return None


def extract_claims_rules(text: Any) -> Json:
    """A baseline extractor made of patterns.

    Patterns for arithmetic, unit conversions, weekdays and leap years, quotations,
    citations (addresses), and a rough rule for facts (a sentence with a name and a
    number, without a hedge). It finds what has a clear form and misses what needs
    reading: the room that a model has to fill.
    """
    found = (_sentence_claim(sentence) for sentence in _sentences(text))
    return {"claims": [claim for claim in found if claim]}


def _closest(claim: Json, sentences: list[str]) -> tuple[float, str]:
    """The sentence of the source that the claim is most like, and how much."""
    wording = _norm_text(claim["text"])
    return max(
        (
            (difflib.SequenceMatcher(None, wording, _norm_text(s)).ratio(), s)
            for s in sentences
        ),
        default=(0.0, ""),
    )


def anchor_claims(text: Any, claims: Any, snap: float = DEFAULT_SNAP) -> Json:
    """Make what a model returned safe.

    Claims with the wrong shape are dropped; a claim whose text is a verbatim span of
    the source stays; a claim whose text is a slightly different wording is snapped to
    the sentence of the source it is most like (ratio >= snap); anything else is
    dropped as invented. Duplicates go. Returns {"claims", "dropped": [{claim,
    reason}], "snapped": n}.
    """
    sentences = _sentences(text)
    kept: list[Json] = []
    dropped: list[Json] = []
    snapped = 0
    seen: set[str] = set()
    for given in claims if is_list(claims) else []:
        problems = validate_claim(given)
        if problems:
            dropped.append({"claim": given, "reason": "; ".join(problems)})
            continue
        claim = {
            "type": given["type"],
            "text": given["text"].strip(),
            "data": given["data"],
        }
        if checks.quote_in_source(claim["text"], text)["status"] != "pass":
            ratio, best = _closest(claim, sentences)
            if ratio < snap:
                reason = (
                    "its text is not in the source"
                    f" (closest sentence {PERCENT * ratio:.0f}% alike)"
                )
                dropped.append({"claim": claim, "reason": reason})
                continue
            claim["text"], snapped = best, snapped + 1
        key = json.dumps(
            [claim["type"], claim["text"], claim["data"]], sort_keys=True, default=str
        )
        if key not in seen:
            seen.add(key)
            kept.append(claim)
    return {"claims": kept, "dropped": dropped, "snapped": snapped}


_DATE_SUPPORT: Mapping[Any, re.Pattern[str]] = {
    "leap_year": re.compile(r"\bleap\b", re.IGNORECASE),
    "weekday": re.compile(
        r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b", re.IGNORECASE
    ),
    "age": re.compile(r"\b(?:old|age|aged|born|birthday)\b", re.IGNORECASE),
    "days_between": re.compile(
        r"\b(?:days?|between|later|after|before|until)\b", re.IGNORECASE
    ),
    "add_days": re.compile(
        r"\b(?:days?|later|after|before|from now|ago)\b", re.IGNORECASE
    ),
}


def _data(claim: Json) -> Json:
    data: Json = claim.get("data") or {}
    return data


def _sentence_index(claim: Json, wording: list[str]) -> int:
    """The sentence a claim is in; a claim in none is a group of its own."""
    mine = _norm_text(claim.get("text", ""))
    for i, w in enumerate(wording):
        if mine and (mine in w or w in mine):
            return i
    return -1 - id(claim)  # its own group: nothing to compare with


def _drop_unsupported_dates(
    claims: list[Json], members: list[int], sentence: str, drop: dict[int, str]
) -> None:
    """Rule 1: a date claim of a kind the sentence does not talk about goes."""
    for i in members:
        c = claims[i]
        if c.get("type") != "date":
            continue
        support = _DATE_SUPPORT.get(_data(c).get("kind"))
        if support is not None and sentence and not support.search(sentence):
            kind = c["data"]["kind"].replace("_", " ")
            drop[i] = f"the sentence does not talk about a {kind}"


def _drop_facts(claims: list[Json], members: list[int], drop: dict[int, str]) -> None:
    """Rules 2 and 3: a fact yields to a structured claim, and to a longer fact."""
    alive = [i for i in members if i not in drop]
    if any(claims[i].get("type") in STRUCTURED for i in alive):
        for i in alive:
            if claims[i].get("type") == "fact":
                drop[i] = "the sentence has a more specific claim"
    facts = [i for i in alive if i not in drop and claims[i].get("type") == "fact"]
    longest_first = sorted(facts, key=lambda k: -len(str(claims[k].get("text", ""))))
    for i in longest_first[1:]:
        drop[i] = "another fact of this sentence says more"


def _repeat_reason(claims: list[Json], i: int, j: int) -> str | None:
    """Why claim i goes for claim j: it is a fragment of it, or the same calculation."""
    a, b = claims[i], claims[j]
    if a.get("type") != b.get("type"):
        return None
    mine, other = _norm_text(a.get("text", "")), _norm_text(b.get("text", ""))
    same_expression = a.get("type") == "numeric" and (
        _data(a).get("expression") == _data(b).get("expression")
    )
    if (mine != other and mine in other) or (same_expression and (i > j)):
        if same_expression:
            return "the same calculation again"
        return "a fragment of another claim"
    return None


def _drop_fragments(
    claims: list[Json], members: list[int], drop: dict[int, str]
) -> None:
    """Rule 4: a fragment of another claim of the same type, or a calculation again."""
    alive = [i for i in members if i not in drop]
    for i in alive:
        for j in alive:
            if i == j or i in drop or j in drop:
                continue
            reason = _repeat_reason(claims, i, j)
            if reason:
                drop[i] = reason


def tidy_claims(text: Any, claims: Any) -> Json:
    """What a model returned after anchoring, made tidy: one claim per statement.

    Rules, per sentence of the source:
    1. a date claim of a kind the sentence does not talk about (a leap year check for
       "1903") is dropped;
    2. a `fact` is dropped when the same sentence has a structured claim (numeric,
       unit, date, citation, quotation): the specific claim wins;
    3. of several facts in one sentence only the one with the longest text stays;
    4. a claim whose text is a fragment of another kept claim of the same type goes,
       and so does a numeric claim with an expression that is already there.
    Several structured claims of one sentence stay (two calculations in one sentence
    are two claims). Returns {"claims", "dropped": [{claim, reason}]}.
    """
    sentences = _sentences(text)
    wording = [_norm_text(x) for x in sentences]
    claims = [c for c in (claims if is_list(claims) else []) if is_dict(c)]
    groups: dict[int, list[int]] = {}
    for index, claim in enumerate(claims):
        groups.setdefault(_sentence_index(claim, wording), []).append(index)
    drop: dict[int, str] = {}
    for members in groups.values():
        position = _sentence_index(claims[members[0]], wording)
        sentence = sentences[position] if position >= 0 else ""
        _drop_unsupported_dates(claims, members, sentence, drop)
        _drop_facts(claims, members, drop)
        _drop_fragments(claims, members, drop)
    return {
        "claims": [c for i, c in enumerate(claims) if i not in drop],
        "dropped": [{"claim": claims[i], "reason": r} for i, r in sorted(drop.items())],
    }


FUNCTIONS.update(
    {
        "extract_claims_rules": extract_claims_rules,
        "anchor_claims": anchor_claims,
        "tidy_claims": tidy_claims,
    }
)
