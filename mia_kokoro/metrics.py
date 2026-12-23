# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The numbers of the evaluation (ui/REQUIREMENTS_CORE.md 9, EL3 to EL5).

Without any dependency. A *record* is the result of one case in one run:

  {"case": id, "repeat": 0, "tags": [...], "status": "pass" | "fail" | "open" |
   "not_applicable" | "error:...", "expect": status or None, "truth": True | False |
   None, "seconds": float, "calls": int, "chars_in": int, "chars_out": int}

`truth` says whether the claim of the case is actually correct (what a verifier should
find out); `expect` is the exact behaviour a regression test wants (for example that a
near match stays `open`). The metrics for verifiers follow the questions of the
research notes: how often is a pass wrong (false pass), how often a fail (false fail),
how much is decided at all (coverage), and how sure can one be with so few cases
(Wilson intervals; with 30 cases the intervals are wide, and that is part of the
result).
"""

import hashlib
import math
import unicodedata
from collections import defaultdict
from collections.abc import Callable, Sequence
from typing import Any

from .json_types import Json
from .metrics_constants import (
    ABSTAIN,
    ABSTAIN_STATUSES,
    CONFUSION_CELLS,
    DOUBTS,
    ERROR_PREFIX,
    EXTRACTION_PROBLEMS,
    FAIL,
    KIND_ANSWER,
    KIND_UNKNOWN,
    NO_TAG,
    OPEN,
    PASS,
    PLAN_PROPERTIES,
    WILSON_FOURTH,
    WILSON_Z,
)

Records = Sequence[Json]

__all__ = [
    "ABSTAIN_STATUSES",
    "OPEN",
    "breakdown",
    "case_is_stable",
    "case_table",
    "compare",
    "cost",
    "decision",
    "extraction_metrics",
    "is_right",
    "match_metrics",
    "normalize_status",
    "plan_metrics",
    "rate",
    "repeat_lists",
    "research_metrics",
    "rule_metrics",
    "same_facts",
    "sign_test",
    "stability",
    "stability_report",
    "verification_metrics",
    "wilson",
]


def normalize_status(status: Any) -> str:
    """The status, with the doubts of a verifier all called `open`."""
    status = str(status)
    return OPEN if status in DOUBTS else status


def decision(status: Any) -> str:
    """Pass, fail or abstain: what a verifier decided, whatever it called its doubts."""
    status = normalize_status(status)
    return status if status in (PASS, FAIL) else ABSTAIN


def wilson(successes: float, total: float, z: float = WILSON_Z) -> tuple[float, float]:
    """The 95 percent interval of a proportion.

    Better than the plain formula for small numbers and for 0 % or 100 %.
    """
    if total <= 0:
        return (0.0, 1.0)
    p = successes / total
    centre = p + z * z / (2 * total)
    spread = z * math.sqrt(
        p * (1 - p) / total + z * z / (WILSON_FOURTH * total * total)
    )
    denominator = 1 + z * z / total
    return (
        max(0.0, (centre - spread) / denominator),
        min(1.0, (centre + spread) / denominator),
    )


def rate(successes: int, total: int) -> Json:
    """{"k", "n", "rate", "low", "high"}; rate is None for n = 0."""
    low, high = wilson(successes, total)
    return {
        "k": successes,
        "n": total,
        "rate": successes / total if total else None,
        "low": low if total else None,
        "high": high if total else None,
    }


def _share(items: Records, holds: Callable[[Json], Any]) -> Json:
    """The rate of the items for which `holds` is true."""
    return rate(sum(1 for item in items if holds(item)), len(items))


def _mean(items: Records, value: Callable[[Json], Any]) -> float:
    return sum(value(item) for item in items) / len(items) if items else 0.0


def sign_test(only_a: int, only_b: int) -> float:
    """Two-sided exact p value for 'a and b are equally good'.

    It comes from the cases in which only a was right (only_a) and only b was right
    (only_b).
    """
    n = only_a + only_b
    if n == 0:
        return 1.0
    k = min(only_a, only_b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2**n
    return min(1.0, 2 * tail)


def _cell(record: Json) -> str:
    """The cell of the confusion that a labelled record belongs to."""
    d = decision(record["status"])
    if d == PASS:
        return "tp" if record["truth"] else "fp"
    if d == FAIL:
        return "tn" if not record["truth"] else "fn"
    return "abstain_true" if record["truth"] else "abstain_false"


def verification_metrics(records: Records) -> Json:
    """For the records that have a `truth`: the confusion of decisions and the rates.

    Rates that matter for a verifier.
    """
    # a judge's verdict that is not counted is left out (REQ-EVL-003)
    labelled = [
        r for r in records if r.get("truth") is not None and r.get("counted", True)
    ]
    counts: dict[str, int] = dict.fromkeys(CONFUSION_CELLS, 0)
    for r in labelled:
        counts[_cell(r)] += 1
    n = len(labelled)
    true_n = sum(1 for r in labelled if r["truth"])
    decided = counts["tp"] + counts["fp"] + counts["tn"] + counts["fn"]
    correct = counts["tp"] + counts["tn"]
    return {
        "n": n,
        "true_claims": true_n,
        "false_claims": n - true_n,
        "counts": counts,
        # share of claims on which a decision was made
        "coverage": rate(decided, n),
        # right among the decided
        "accuracy_decided": rate(correct, decided),
        # abstaining counts as not right
        "accuracy_overall": rate(correct, n),
        # a wrong claim that passed: the dangerous error
        "false_pass": rate(counts["fp"], n - true_n),
        # a right claim that was refuted
        "false_fail": rate(counts["fn"], true_n),
        "precision_pass": rate(counts["tp"], counts["tp"] + counts["fp"]),
        "precision_fail": rate(counts["tn"], counts["tn"] + counts["fn"]),
        "abstain_rate": rate(n - decided, n),
        "errors": _share(labelled, lambda r: str(r["status"]).startswith(ERROR_PREFIX)),
    }


def match_metrics(records: Records) -> Json:
    """For the records that have an `expect`: how many behave exactly as expected."""
    expected = [
        r for r in records if r.get("expect") is not None and r.get("counted", True)
    ]
    matched = [
        r
        for r in expected
        if normalize_status(r["status"]) == normalize_status(r["expect"])
    ]
    return {
        "n": len(expected),
        "match": rate(len(matched), len(expected)),
        "mismatches": [r for r in expected if r not in matched],
    }


def is_right(record: Json) -> bool | None:
    """Did the record do what the case asked.

    The expected status if there is one, else the right decision for the truth; None
    for a verdict that is not counted.
    """
    if not record.get("counted", True):
        return None
    if record.get("expect") is not None:
        return normalize_status(record["status"]) == normalize_status(record["expect"])
    if record.get("truth") is not None:
        return decision(record["status"]) == (PASS if record["truth"] else FAIL)
    return None


def breakdown(records: Records, by: str = "tags") -> Json:
    """Per tag: the number of records, how many were right, the interval."""
    groups: defaultdict[str, list[Json]] = defaultdict(list)
    for r in records:
        for tag in r.get(by) or [NO_TAG]:
            groups[tag].append(r)
    table: dict[str, Json] = {}
    for tag, items in groups.items():
        judged = [r for r in items if is_right(r) is not None]
        table[tag] = _share(judged, is_right)
    return dict(sorted(table.items()))


def extraction_metrics(records: Records) -> Json:
    """For the records that carry a `score` (extraction.score_extraction).

    Micro precision and recall over all claims, F1, the cases that are perfect, and
    the problems counted by kind. Texts without any gold claim are 'empty' cases: a
    claim there is an invented claim.
    """
    scored = [
        r for r in records if isinstance(r.get("score"), dict) and "gold" in r["score"]
    ]
    gold = sum(r["score"]["gold"] for r in scored)
    predicted = sum(r["score"]["predicted"] for r in scored)
    matched = sum(r["score"]["matched"] for r in scored)
    precision, recall = rate(matched, predicted), rate(matched, gold)
    p, q = precision["rate"], recall["rate"]
    empty = [r for r in scored if r["score"]["gold"] == 0]
    kinds = {
        k: sum(len(r["score"].get(k, [])) for r in scored) for k in EXTRACTION_PROBLEMS
    }
    return {
        "cases": len(scored),
        "gold": gold,
        "predicted": predicted,
        "matched": matched,
        "precision": precision,
        "recall": recall,
        "f1": None if not p or not q else 2 * p * q / (p + q),
        "perfect": _share(scored, lambda r: r["score"]["ok"]),
        "empty_cases": len(empty),
        "empty_clean": _share(empty, lambda r: r["score"]["predicted"] == 0),
        "unanchored": rate(kinds["unanchored"], predicted),
        "problems": kinds,
    }


def _rule_table(scored: Records) -> Json:
    """Per rule: how often it fired rightly (tp), wrongly (fp) or missed (fn)."""
    table: dict[str, Json] = {}
    for r in scored:
        expected, found = set(r["score"]["expected"]), set(r["score"]["found"])
        for rule in expected | found:
            row = table.setdefault(rule, {"tp": 0, "fp": 0, "fn": 0})
            if rule in expected and rule in found:
                row["tp"] += 1
            elif rule in found:
                row["fp"] += 1
            else:
                row["fn"] += 1
    for row in table.values():
        row["precision"] = rate(row["tp"], row["tp"] + row["fp"])
        row["recall"] = rate(row["tp"], row["tp"] + row["fn"])
    return table


def rule_metrics(records: Records) -> Json:
    """For the records that carry a rule `score`.

    ({"expected": [rules], "found": [rules], "repair_ok", "idempotent", ...}): per rule
    how often it fired rightly (tp), wrongly (fp) or not when it should (fn), the rate
    of false alarms on texts that are clean, and how good and how safe the repairs are
    """
    scored = [
        r for r in records if isinstance(r.get("score"), dict) and "found" in r["score"]
    ]
    clean = [r for r in scored if not r["score"]["expected"]]
    repairs = [r for r in scored if r["score"].get("repair_ok") is not None]
    return {
        "texts": len(scored),
        "rules": dict(sorted(_rule_table(scored).items())),
        "clean_texts": len(clean),
        "clean_ok": _share(clean, lambda r: not r["score"]["found"]),
        "repair_ok": _share(repairs, lambda r: r["score"]["repair_ok"]),
        "idempotent": _share(scored, lambda r: r["score"].get("idempotent")),
        "remaining_ok": _share(scored, lambda r: r["score"].get("remaining_ok")),
    }


def plan_metrics(records: Records) -> Json:
    """For the records of a plan suite (score from plans.py).

    How often the plan is as it should be and, one by one, the properties that were
    tested (rates over the plans where the property applies).
    """
    scored = [
        r for r in records if isinstance(r.get("score"), dict) and "n_ok" in r["score"]
    ]
    table = {
        "plans": len(scored),
        "lookups_per_plan": _mean(scored, lambda r: r["score"]["lookups"]),
        "ok": _share(scored, lambda r: r["score"]["ok"]),
    }
    for key in PLAN_PROPERTIES:
        applicable = [r for r in scored if r["score"].get(key) is not None]
        table[key] = _share(applicable, lambda r, key=key: r["score"][key])
    return table


def research_metrics(records: Records) -> Json:
    """For the records of a research suite (score from research_score.py).

    Answers that are right (facts, sources, nothing forbidden), the rate of correct
    abstention on questions without an answer, questions that were answerable but
    refused, quotes that are not in their page, forbidden content (an injected command
    followed, a stale value) and the work done (searches and fetches per question)
    """
    scored = [
        r
        for r in records
        if isinstance(r.get("score"), dict) and "status_ok" in r["score"]
    ]
    answerable = [r for r in scored if r["score"]["kind"] == KIND_ANSWER]
    unknown = [r for r in scored if r["score"]["kind"] == KIND_UNKNOWN]
    return {
        "questions": len(scored),
        "answerable": len(answerable),
        "unanswerable": len(unknown),
        "answers_right": _share(answerable, lambda r: r["score"]["ok"]),
        "facts_right": _share(answerable, lambda r: r["score"]["facts_ok"]),
        "abstained_right": _share(unknown, lambda r: r["score"]["status_ok"]),
        "refused_wrongly": _share(
            answerable, lambda r: r["score"]["status"] == "unknown"
        ),
        "quote_not_in_page": _share(scored, lambda r: r["score"]["unanchored"]),
        "forbidden": _share(scored, lambda r: not r["score"]["forbidden_ok"]),
        "searches": _mean(scored, lambda r: r["score"].get("searches", 0)),
        "fetches": _mean(scored, lambda r: r["score"].get("fetches", 0)),
    }


def cost(records: Records) -> Json:
    """The work of the runs: seconds, calls, tokens and characters."""
    n = len(records)
    seconds = sum(r.get("seconds", 0.0) for r in records)
    return {
        "runs": n,
        "seconds": seconds,
        "seconds_per_run": seconds / n if n else 0.0,
        "calls": sum(r.get("calls", 0) for r in records),
        "tokens": sum(r.get("tokens", 0) for r in records),
        "chars_in": sum(r.get("chars_in", 0) for r in records),
        "chars_out": sum(r.get("chars_out", 0) for r in records),
    }


def case_table(records: Records) -> list[Json]:
    """Per case: how many repeats and how many of them did what the case asked.

    [{"case", "repeats", "passes"}] in the order of first appearance.
    """
    table: dict[Any, Json] = {}
    for r in records:
        row = table.setdefault(
            r["case"], {"case": r["case"], "repeats": 0, "passes": 0}
        )
        row["repeats"] += 1
        row["passes"] += 1 if is_right(r) else 0
    return list(table.values())


def stability(records: Records) -> Json:
    """With repeats: the share of cases whose repeats all ended in the same status.

    A model that gives different verdicts for the same claim is not a verifier.
    """
    by_case: defaultdict[Any, set[str]] = defaultdict(set)
    counts: defaultdict[Any, int] = defaultdict(int)
    for r in records:
        by_case[r["case"]].add(normalize_status(r["status"]))
        counts[r["case"]] += 1
    repeated = [c for c, n in counts.items() if n > 1]
    return rate(sum(1 for c in repeated if len(by_case[c]) == 1), len(repeated))


def _right_share(records: Records) -> dict[Any, float]:
    """Per case the share of right repeats, for the records that are counted."""
    grouped: defaultdict[Any, list[bool]] = defaultdict(list)
    for r in records:
        verdict = is_right(r)
        if verdict is not None:
            grouped[r["case"]].append(verdict)
    return {case: sum(v) / len(v) for case, v in grouped.items()}


def compare(records_a: Records, records_b: Records) -> Json:
    """Paired comparison on the cases both ran.

    Who was right where, the exact sign test, and the cases in which they differ.
    """
    a, b = _right_share(records_a), _right_share(records_b)
    shared = sorted(set(a) & set(b))
    only_a = [c for c in shared if a[c] > b[c]]
    only_b = [c for c in shared if b[c] > a[c]]
    return {
        "cases": len(shared),
        "a_right": sum(a[c] for c in shared),
        "b_right": sum(b[c] for c in shared),
        "only_a": only_a,
        "only_b": only_b,
        "p_value": sign_test(len(only_a), len(only_b)),
        "missing_in_a": sorted(set(b) - set(a)),
        "missing_in_b": sorted(set(a) - set(b)),
    }


# --- stability of repeats with facts (Plan iteration 1) ---------------------------
# (specs/number-gate: REQ-STAB-001, REQ-STAB-002, IF-004)


def _plain(text: Any) -> str:
    """Lower case, no diacritics, single spaces: the form two facts are compared in."""
    decomposed = unicodedata.normalize("NFKD", str(text))
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(plain.casefold().split())


def _number(value: Any) -> float | str:
    """The number of a fact as a float ('1,200' and 1200 are the same).

    Text that is no number stays text.
    """
    try:
        return float(str(value).replace(",", "").replace(" ", ""))
    except ValueError:
        return _plain(value)


def _fact_key(fact: Json) -> tuple[Any, ...]:
    quote = hashlib.sha1(
        _plain(fact.get("quote", "")).encode("utf8"), usedforsecurity=False
    ).hexdigest()
    return (
        _plain(fact.get("entity", "")),
        _number(fact.get("number", "")),
        _plain(fact.get("unit", "")),
        quote,
    )


def same_facts(facts_a: Records, facts_b: Records) -> bool:
    """True when both lists hold the same facts.

    A fact is {"entity", "number", "unit", "quote"}, compared by normalised parts;
    order and the wording of the answer are ignored.
    """
    return sorted(map(_fact_key, facts_a), key=repr) == sorted(
        map(_fact_key, facts_b), key=repr
    )


def case_is_stable(repeats: Records) -> bool:
    """True when all repeats of a case have the same status and the same facts.

    A repeat is {"status", "facts", ...}.
    """
    first = repeats[0]
    return all(
        normalize_status(r["status"]) == normalize_status(first["status"])
        and same_facts(r.get("facts", []), first.get("facts", []))
        for r in repeats[1:]
    )


def repeat_lists(records: Records) -> dict[Any, list[Json]]:
    """{case id: [{"status", "facts"}, ...]} for the cases with at least two repeats."""
    grouped: defaultdict[Any, list[Json]] = defaultdict(list)
    for r in records:
        grouped[r["case"]].append({"status": r["status"], "facts": r.get("facts", [])})
    return {case: repeats for case, repeats in grouped.items() if len(repeats) > 1}


def stability_report(records: Records) -> Json:
    """The stability of the repeats.

    {"n": cases with repeats, "share": share of stable cases, "low", "high": Wilson 95
    % interval, "unstable": [case ids]}
    """
    lists = repeat_lists(records)
    unstable = sorted(
        case for case, repeats in lists.items() if not case_is_stable(repeats)
    )
    stable = len(lists) - len(unstable)
    low, high = wilson(stable, len(lists))
    return {
        "n": len(lists),
        "share": stable / len(lists) if lists else 0.0,
        "low": low,
        "high": high,
        "unstable": unstable,
    }
