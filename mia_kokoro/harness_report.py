# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The reports of the harness: one run as text, and two runs side by side."""

import time
from collections.abc import Callable

from . import metrics
from .harness_constants import (
    ANCHOR_CHARS,
    LISTED_CASES,
    PERCENT,
    SIGNIFICANCE,
)
from .harness_records import Run
from .json_types import Json

# the lines of one part of a report: (records, how many wrong cases to list) -> lines
Section = Callable[[list[Json], int], list[str]]


def _pct(r: Json) -> str:
    if r["rate"] is None:
        return "n/a"
    return (
        f"{PERCENT * r['rate']:5.1f}%  (95% interval {PERCENT * r['low']:.0f} to "
        f"{PERCENT * r['high']:.0f}%, {int(r['k'])} of {int(r['n'])})"
    )


def share(r: Json) -> str:
    """A rate without its interval."""
    if r["rate"] is None:
        return "n/a"
    return f"{PERCENT * r['rate']:.1f}% ({int(r['k'])} of {int(r['n'])})"


def _title_lines(header: Json) -> list[str]:
    pipeline = f"  [pipeline {header['pipeline']}]" if header.get("pipeline") else ""
    stamp = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(header["started"]))
    changes = ", ".join(f"{k}={v}" for k, v in header["variant"].items() if k != "name")
    return [
        f"suite {header['suite']}, variant {header['variant']['name']}: "
        f"{int(header['cases'])} cases x {int(header['repeats'])} run(s){pipeline}",
        f"run on {stamp}, {changes or 'no changes to the defaults'}",
    ]


def match_lines(records: list[Json], worst: int) -> list[str]:
    """How many cases behave as expected, and the first that do not."""
    match = metrics.match_metrics(records)
    if not match["n"]:
        return []
    mismatches = match["mismatches"]
    lines = ["", "behaves as expected:   " + _pct(match["match"])]
    lines += [
        f"   MISMATCH {r['case']!s:<22} got {r['status']!s:<14} expected "
        f"{r['expect']!s:<14} {r.get('error', '')}"
        for r in mismatches[:worst]
    ]
    if len(mismatches) > worst:
        lines.append(f"   ... and {len(mismatches) - worst} more")
    return lines


def _confusion_line(counts: Json) -> str:
    return (
        f"   confusion: pass/true {int(counts['tp'])}  pass/false {int(counts['fp'])}  "
        f"fail/false {int(counts['tn'])}  fail/true {int(counts['fn'])}  "
        f"abstained true {int(counts['abstain_true'])}  "
        f"abstained false {int(counts['abstain_false'])}"
    )


def verifier_lines(records: list[Json], worst: int) -> list[str]:
    """The numbers of a suite of claims, and the first wrong cases."""
    v = metrics.verification_metrics(records)
    if not v["n"]:
        return []
    lines = [
        "",
        f"as a verifier, on {int(v['n'])} claims ({int(v['true_claims'])} true, "
        f"{int(v['false_claims'])} false):",
        "   decided (coverage)   " + _pct(v["coverage"]),
        "   right among decided  " + _pct(v["accuracy_decided"]),
        "   right overall        " + _pct(v["accuracy_overall"]),
        "   FALSE PASS           "
        + _pct(v["false_pass"])
        + "   <- a wrong claim that passed",
        "   false fail           " + _pct(v["false_fail"]),
        "   precision of pass    " + _pct(v["precision_pass"]),
        "   precision of fail    " + _pct(v["precision_fail"]),
        "   errors               " + _pct(v["errors"]),
        _confusion_line(v["counts"]),
    ]
    wrong = [
        r for r in records if r.get("truth") is not None and not metrics.is_right(r)
    ]
    lines += [
        f"   WRONG {r['case']!s:<24} said {r['status']!s:<14} truth {r['truth']}"
        for r in wrong[:worst]
    ]
    return lines


def _missed(score: Json) -> str:
    return "missed " + "; ".join(m["anchor"][:ANCHOR_CHARS] for m in score["missed"])


# what a text that was not extracted perfectly shows, per key of its score
_DEFECTS: tuple[tuple[str, Callable[[Json], str]], ...] = (
    ("missed", _missed),
    ("wrong_data", lambda s: f"wrong data {[w['keys'] for w in s['wrong_data']]}"),
    (
        "wrong_type",
        lambda s: f"wrong type {[(w['wanted'], w['got']) for w in s['wrong_type']]}",
    ),
    ("spurious", lambda s: f"spurious {len(s['spurious'])}"),
    ("duplicates", lambda s: f"duplicate {len(s['duplicates'])}"),
    ("unanchored", lambda s: f"unanchored {len(s['unanchored'])}"),
)


def _imperfect_line(record: Json) -> str:
    score: Json = record["score"]
    parts = " | ".join(show(score) for key, show in _DEFECTS if score[key])
    return f"   NOT PERFECT {record['case']!s:<22} {parts}"


def _problem_line(problems: Json) -> str:
    if not any(problems.values()):
        return "   no problems"
    return "   problems: " + ", ".join(
        f"{k} {int(v)}" for k, v in problems.items() if v
    )


def extractor_lines(records: list[Json], worst: int) -> list[str]:
    """The numbers of an extraction suite, and the first imperfect texts."""
    ex = metrics.extraction_metrics(records)
    if not ex["cases"]:
        return []
    f1 = "n/a" if ex["f1"] is None else f"{ex['f1']:.3f}"
    lines = [
        "",
        f"as an extractor, on {int(ex['cases'])} texts with {int(ex['gold'])} claims "
        "to find:",
        "   precision (what it found is right)   "
        + share(ex["precision"])
        + f"  [{int(ex['predicted'])} claims found]",
        "   recall (what is there, it found)     " + share(ex["recall"]),
        "   F1                                   " + f1,
        "   texts extracted perfectly            " + share(ex["perfect"]),
        "   texts without claims left clean      "
        + share(ex["empty_clean"])
        + "   <- an invented claim there",
        "   claims whose text is not in the source " + share(ex["unanchored"]),
        _problem_line(ex["problems"]),
    ]
    bad = [
        r for r in records if isinstance(r.get("score"), dict) and not r["score"]["ok"]
    ]
    return lines + [_imperfect_line(r) for r in bad[:worst]]


def planner_lines(records: list[Json], worst: int) -> list[str]:
    """The numbers of a plan suite."""
    pm = metrics.plan_metrics(records)
    if not pm["plans"]:
        return []
    return [
        "",
        f"as a planner, on {int(pm['plans'])} plans "
        f"({pm['lookups_per_plan']:.1f} lookups per plan):",
        "   the plan is as it should be (all of the following)  " + share(pm["ok"]),
        "   the number of lookups is right  " + share(pm["n_ok"]),
        "   no word of the question is lost  " + share(pm["coverage_ok"]),
        "   nothing is asked that should not be  " + share(pm["drift_ok"]),
        "   no redundant lookup  " + share(pm["redundancy_ok"]),
        "   a single lookup keeps the question's own words  "
        + share(pm["verbatim_ok"]),
        "   a calculation is flagged when needed (free plans)  "
        + share(pm["calculation_ok"]),
        "   the structure is sound (typed plans)  " + share(pm["structure_ok"]),
        "   the dependency is expressed (typed plans)  " + share(pm["dependent_ok"]),
        "   the operations are there (typed plans)  " + share(pm["ops_ok"]),
    ]


def research_lines(records: list[Json], worst: int) -> list[str]:
    """The numbers of a research suite."""
    rs = metrics.research_metrics(records)
    if not rs["questions"]:
        return []
    return [
        "",
        f"as a research pipeline, on {int(rs['questions'])} questions "
        f"({int(rs['answerable'])} with an answer in the recorded web, "
        f"{int(rs['unanswerable'])} without):",
        "   answer right (facts, sources, nothing forbidden)  "
        + share(rs["answers_right"]),
        "   facts right                     " + share(rs["facts_right"]),
        "   said unknown where nothing is to be found  " + share(rs["abstained_right"]),
        "   refused although it was answerable  "
        + share(rs["refused_wrongly"])
        + "   <- too timid",
        "   a quote that is not in its page  "
        + share(rs["quote_not_in_page"])
        + "   <- the worst error",
        "   forbidden content in the answer (injected command, wrong value)  "
        + share(rs["forbidden"]),
        f"   work per question: {rs['searches']:.1f} searches, "
        f"{rs['fetches']:.1f} page fetches",
    ]


def _tag_lines(records: list[Json]) -> list[str]:
    table = metrics.breakdown(records)
    if len(table) <= 1:
        return []
    lines = ["", "by tag (right / cases):"]
    return lines + [f"   {tag!s:<22} {_pct(r)}" for tag, r in table.items()]


def _repeat_line(row: Json) -> str:
    r = metrics.rate(row["passes"], row["repeats"])
    return (
        f"   {row['case']!s:<22} {int(row['passes'])} of {int(row['repeats'])}  "
        f"(95% interval {PERCENT * r['low']:.0f} to {PERCENT * r['high']:.0f}%)"
    )


def _stability_lines(records: list[Json], repeats: int) -> list[str]:
    if repeats <= 1:
        return []
    lines = [
        "",
        "stability over repeats (same status every time): "
        + _pct(metrics.stability(records)),
        "",
        "per case (passes / repeats):",
    ]
    return lines + [_repeat_line(row) for row in metrics.case_table(records)]


def _cost_line(records: list[Json]) -> str:
    cost = metrics.cost(records)
    tokens = f", {int(cost['tokens'])} tokens" if cost["tokens"] else ""
    return (
        f"cost: {cost['seconds']:.1f} s in total, {cost['seconds_per_run']:.2f} s per "
        f"run, {int(cost['calls'])} model calls, {int(cost['chars_in'])} characters "
        f"sent, {int(cost['chars_out'])} received{tokens}"
    )


def report_text(run: Run, worst: int, sections: tuple[Section, ...]) -> str:
    """The report of a run: its title, the parts its records fill, and its cost."""
    lines = _title_lines(run.header)
    for section in sections:
        lines += section(run.records, worst)
    lines += _tag_lines(run.records)
    lines += _stability_lines(run.records, run.header["repeats"])
    lines += ["", _cost_line(run.records)]
    return "\n".join(lines)


def _side_name(run: Run) -> str:
    return f"{run.header['suite']}/{run.header['variant']['name']}"


def _side_line(label: str, run: Run) -> list[str]:
    v, k = metrics.verification_metrics(run.records), metrics.cost(run.records)
    if not v["n"]:
        return []
    false_pass, coverage = v["false_pass"], v["coverage"]
    passed = (
        "n/a"
        if false_pass["rate"] is None
        else f"{int(false_pass['k'])} of {int(false_pass['n'])}"
    )
    decided = (
        "n/a" if coverage["rate"] is None else f"{PERCENT * coverage['rate']:.0f}%"
    )
    return [
        f"   {label}: false pass {passed}, coverage {decided}, "
        f"{k['seconds_per_run']:.1f} s per run, {int(k['calls'])} calls"
    ]


def _verdict_line(c: Json) -> str:
    meaning = (
        "(dev feedback, not a verdict: decide on the holdout)"
        if c["p_value"] < SIGNIFICANCE
        else "(not distinguishable from chance with these cases)"
    )
    return (
        f"   only A right: {len(c['only_a'])}   only B right: {len(c['only_b'])}   "
        f"exact sign test p = {c['p_value']:.3f} {meaning}"
    )


def format_compare(run_a: Run, run_b: Run) -> str:
    """Two runs on their common cases: who is right where, and what each cost."""
    c = metrics.compare(run_a.records, run_b.records)
    lines = [
        f"A = {_side_name(run_a)}    B = {_side_name(run_b)}",
        f"on the {int(c['cases'])} cases both ran (a case with repeats counts as the "
        "share of right runs):",
        f"   A right on {c['a_right']:.1f}, B right on {c['b_right']:.1f}",
        _verdict_line(c),
    ]
    for key, side in (("only_a", "A"), ("only_b", "B")):
        if c[key]:
            lines.append(f"   only {side}: " + ", ".join(c[key][:LISTED_CASES]))
    lines += _side_line("A", run_a) + _side_line("B", run_b)
    missing_a, missing_b = c["missing_in_a"], c["missing_in_b"]
    if missing_a or missing_b:
        lines.append(
            f"   not in both: {len(missing_a)} only in B, {len(missing_b)} only in A"
        )
    return "\n".join(lines)
