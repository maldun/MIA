# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the events of a run: the envelope, the limits, the vocabulary.

The vocabulary is one JSON schema per event type (V1, V2); events.py checks a payload
against it with schema_check.
"""

from types import MappingProxyType
from typing import Any, Final

ENVELOPE_VERSION: Final = 1
REDACTED: Final = "[removed]"
MAX_EXCERPT: Final = 300

# Limits of the code in events.py
MAX_REDACT_DEPTH: Final = 12  # a deeper structure is removed as a whole
DIGEST_LENGTH: Final = 24  # hex characters of a content name
GIT_TIMEOUT_SECONDS: Final = 3
MAX_PROBLEMS_SHOWN: Final = 3  # problems of one event that go into its text
MAX_PROBLEM_CHARS: Final = 7000
MAX_TYPE_CHARS: Final = 120
TIME_DIGITS: Final = 3  # the time of an event is in seconds, to the millisecond

# Limits of the vocabulary
_TEXT_DEFAULT = 2000
_LIST_DEFAULT = 200
_SHORT_LIST = 50
_CLAIM_LIST = 20
_MAX_STR = 400
_MAX_SHORT = 120
_MAX_TEXT = 8000
_MAX_REF = 1000


def _t(kind: str, limit: int | None = None, nullable: bool = False) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": [kind, "null"] if nullable else kind}
    if kind == "string":
        schema["maxLength"] = limit or _TEXT_DEFAULT
    return schema


def _obj(required: list[str], **props: Any) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": props,
        "required": list(required),
        "additionalProperties": False,
    }


def _arr(item: dict[str, Any], limit: int = _LIST_DEFAULT) -> dict[str, Any]:
    return {"type": "array", "items": item, "maxItems": limit}


def _maybe(schema: dict[str, Any]) -> dict[str, Any]:
    return {**schema, "type": [schema["type"], "null"]}


def _enum(*words: str) -> dict[str, Any]:
    return {"enum": list(words), "type": "string"}


def _plain(**fields: Any) -> dict[str, Any]:
    return dict(fields)


STR: Final = _t("string", _MAX_STR)
SHORT: Final = _t("string", _MAX_SHORT)
TEXT: Final = _t("string", _MAX_TEXT)
REF: Final = _t("string", _MAX_REF)
INT: Final = _plain(type="integer", minimum=0)
NUM: Final = _plain(type="number")
BOOL: Final = _plain(type="boolean")

DROP_REASONS: Final = (
    "off_topic",
    "after_cutoff",
    "no_date",
    "retracted",
    "notice",
    "duplicate",
    "low_trust",
    "no_text",
    "fetch_failed",
    "blocked",
    "budget",
    "not_selected",
    "other",
)
VERDICTS: Final = ("supported", "contradicted", "not_found")
STOP_REASONS: Final = ("sufficient", "budget", "user", "error", "no_more_sources")
SUBTASK: Final = _plain(type=["string", "integer", "null"], maxLength=_MAX_SHORT)

_PASS_FAIL = _enum("pass", "fail")

SCHEMAS: Final = MappingProxyType(
    {
        "plan_made": _obj(
            ["origin", "plan"],
            origin=_enum("template", "free", "typed", "single"),
            template=_maybe(SHORT),
            plan={"type": "object"},
            checks=_arr(
                _obj(["name", "result"], name=SHORT, result=_PASS_FAIL, detail=STR)
            ),
            subtasks=INT,
            goals={"type": "object"},
        ),
        "router_decision": _obj(
            ["strategy"], strategy=SHORT, markers=_arr(SHORT, _SHORT_LIST)
        ),
        "query_issued": _obj(
            ["query", "backend"], query=STR, backend=SHORT, purpose=STR, subtask=SUBTASK
        ),
        "source_found": _obj(
            ["ref", "title", "backend"],
            ref=REF,
            title=STR,
            date=_maybe(SHORT),
            source_class=SHORT,
            trust=_maybe(NUM),
            backend=SHORT,
            rank=_maybe(INT),
            query=STR,
            snippet=STR,
            engine=SHORT,
        ),
        "source_dropped": _obj(
            ["ref", "stage", "reason"],
            ref=REF,
            stage=SHORT,
            reason=_enum(*DROP_REASONS),
            detail=STR,
        ),
        "page_fetched": _obj(
            ["ref", "hash", "bytes"],
            ref=REF,
            hash=SHORT,
            bytes=INT,
            truncated=BOOL,
            status=_maybe(INT),
            title=STR,
            url=REF,
            content_type=SHORT,
            signals=_arr(SHORT, _SHORT_LIST),
        ),
        "passage_extracted": _obj(
            ["id", "source", "quote", "anchor_ok"],
            id=SHORT,
            source=REF,
            quote=TEXT,
            start=INT,
            end=INT,
            anchor_ok=BOOL,
            subtask=SUBTASK,
            by=SHORT,
        ),
        "claim_made": _obj(
            ["id", "text"],
            id=SHORT,
            text=TEXT,
            subtask=SUBTASK,
            passages=_arr(SHORT),
            by=SHORT,
        ),
        "claim_verified": _obj(
            ["claim", "verdict", "style", "judge", "confidence"],
            claim=SHORT,
            verdict=_enum(*VERDICTS),
            style=SHORT,
            passage=SHORT,
            judge=_obj(["actor"], actor=SHORT, model=_maybe(SHORT)),
            confidence={"type": ["number", "null"], "minimum": 0, "maximum": 1},
        ),
        "conflict_found": _obj(
            ["claims", "rule", "resolution"],
            claims=_arr(SHORT, _CLAIM_LIST),
            rule=SHORT,
            resolution=_enum("newer_source", "both_shown", "open"),
            winner=SHORT,
        ),
        "slot_opened": _obj(
            ["subtask", "target"], subtask=SUBTASK, target=STR, why=STR
        ),
        "slot_closed": _obj(["subtask"], subtask=SUBTASK, by_claim=SHORT),
        "draft_sentence": _obj(["text", "claims"], text=TEXT, claims=_arr(SHORT)),
        "check_run": _obj(
            ["name", "result"],
            name=SHORT,
            target=STR,
            result=_enum("pass", "fail", "skipped"),
            detail=STR,
        ),
        "template_used": _obj(
            ["template", "version", "problem_class"],
            template=SHORT,
            version=SHORT,
            problem_class=SHORT,
            test_passed={"type": ["boolean", "null"]},
        ),
        "escalation": _obj(
            ["from", "to", "trigger"], **{"from": SHORT, "to": SHORT, "trigger": STR}
        ),
        "budget_spent": _obj(
            ["name", "amount", "used", "limit"],
            name=SHORT,
            amount=NUM,
            used=NUM,
            limit=NUM,
        ),
        "checkpoint": _obj(
            ["sources_checked", "decision"],
            sources_checked=INT,
            report_hash=_maybe(SHORT),
            decision=_enum("continue", "stop", "pending"),
        ),
        "stop_decision": _obj(
            ["reason"], reason=_enum(*STOP_REASONS), limit=SHORT, detail=STR
        ),
        "model_call": _obj(
            ["prompt_hash", "response_hash", "seconds", "valid", "attempt"],
            model=_maybe(SHORT),
            profile=_maybe(SHORT),
            digest=_maybe(SHORT),
            options={"type": ["object", "null"]},
            prompt_hash=SHORT,
            response_hash=SHORT,
            prompt_chars=INT,
            response_chars=INT,
            seconds=NUM,
            tokens_in=_maybe(INT),
            tokens_out=_maybe(INT),
            schema=_maybe(SHORT),
            valid=BOOL,
            attempt=INT,
        ),
        "user_feedback": _obj(["kind"], kind=SHORT, value={}, note=TEXT, claim=SHORT),
        "log_error": _obj(
            ["problem", "original_type"], problem=TEXT, original_type=SHORT
        ),
    }
)

# EventStream(): the options that may be given by position, in their order
STREAM_POSITIONAL: Final = ("clock", "t0", "strict")

# EventStream.emit: the options that may be given by position, in their order
WHERE_POSITIONAL: Final = ("actor", "parent", "node", "item", "plain", "round")
