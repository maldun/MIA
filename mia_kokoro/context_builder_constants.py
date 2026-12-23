# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the context-graph builder: limits, pins, prompts, schemas, kinds.

The prompts and the schemas are option 1's of spike C, ported unchanged (D-525 (1),
D-872): the stored view nodes of the workflow context.build hold the same text.
"""

from collections.abc import Callable
from types import MappingProxyType
from typing import Any, Final

from .json_types import OpenTable

# the limits per document (REQ-CGB-022)
DEFAULTS: Final = MappingProxyType({"proposal_limit": 300, "seconds_limit": 600})
# the measured pairs (REQ-CGB-030, D-882): the n6 sample met NFR-23 for items and
# relations on MP-light; sample A was not reproduced
MEASURED: Final = (("MP-light", "items and relations"),)
KIND_NAMES: Final = ("items and relations", "definitions and facts")
WORKFLOW: Final = "context.build"
WORKFLOW_VERSION: Final = (
    1  # the stored version of the pipeline (T-04 stores version 1)
)

FORMATS: Final = ("txt", "md", "pdf")
# about 750 tokens of text, leaves room for prompt and answer in 8192 (option 1)
MAX_CHARS: Final = 3000
OPTIONS: Final = MappingProxyType(
    {"num_ctx": 8192, "temperature": 0, "think": False}
)  # REQ-CGB-012
PINS: Final = MappingProxyType({"light": "MP-light", "full": "MP-full"})  # REQ-CGB-013
# the pins of the builder are the profiles of the app's model (communicator.py)
PROFILES: Final = MappingProxyType({"MP-light": "light", "MP-full": "full"})
# one skill per profile, one pipeline (the profile is the skill's)
SKILLS: Final = MappingProxyType(
    {"light": "context_build", "full": "context_build_full"}
)
DEFAULT_PIN: Final = "MP-light"

PLURAL_MIN_CHARS: Final = 4  # a name this long or shorter gets no singular variant
MAX_DETAIL_CHARS: Final = 200  # of the error text a failed chunk keeps
CHUNK_LABEL_CHARS: Final = 80  # of a chunk the judgement and the refusal name
CHARS_PER_TOKEN: Final = 4  # the budget of a context graph is in tokens (REQ-CGB-036)

ITEMS_SCHEMA: Final = MappingProxyType(
    {
        "type": "object",
        "required": ["entities", "relations"],
        "properties": {
            "entities": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["name", "quote"],
                    "properties": {
                        "name": {"type": "string"},
                        "quote": {"type": "string"},
                    },
                },
            },
            "relations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["source", "relation", "target", "quote"],
                    "properties": {
                        "source": {"type": "string"},
                        "relation": {"type": "string"},
                        "target": {"type": "string"},
                        "quote": {"type": "string"},
                    },
                },
            },
        },
    }
)

ITEMS_PROMPT: Final = (
    "Extract the important entities and the relations between them from the text.\n"
    "Rules: use the names exactly as written in the text. "
    "Only state what the text says; do not infer.\n"
    "Every entity and every relation needs a quote: one sentence copied word for "
    "word from the text that states it.\n"
    "A relation's quote must contain both ends. "
    "Skip generic nouns and example details.\n"
    "\n"
    "TEXT:\n"
    "{text}"
)

DEFINITIONS_SCHEMA: Final = MappingProxyType(
    {
        "type": "object",
        "required": ["definitions", "facts"],
        "properties": {
            "definitions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["term", "definition", "quote"],
                    "properties": {
                        "term": {"type": "string"},
                        "definition": {"type": "string"},
                        "quote": {"type": "string"},
                    },
                },
            },
            "facts": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["statement", "quote"],
                    "properties": {
                        "statement": {"type": "string"},
                        "quote": {"type": "string"},
                    },
                },
            },
        },
    }
)

DEFINITIONS_PROMPT: Final = (
    "Extract the definitions and the stated facts from the text.\n"
    "A definition says what a term means. "
    "A stated fact is something the text states as true: a number, a date, a cause,\n"
    "a result or a property of a named thing.\n"
    "Rules: use terms exactly as written in the text. "
    "Only state what the text says; do not infer and do not add knowledge.\n"
    "Write each definition and each fact as one short sentence "
    "that restates its quote.\n"
    "Every definition and every fact needs a quote: one sentence copied word for "
    "word from the text that states it.\n"
    "A definition's quote must contain its term. "
    "Skip examples, questions and opinions.\n"
    "\n"
    "TEXT:\n"
    "{text}"
)

# The first request after a model load gives other wording than every later one
# (D-884, cache experiment of 2026-12-01); the later ones are repeatable. One fixed
# request before the first chunk puts every run into the repeatable state (D-885,
# proved on the 13 sample documents).
WARMUP_TEXT: Final = "A sample is a set of documents that the owner marks."

# the kinds of each step, as (kind of a proposal, key of the reply that holds them)
ITEM_KINDS: Final = (("entity", "entities"), ("relation", "relations"))
DEFINITION_KINDS: Final = (("definition", "definitions"), ("fact", "facts"))
# the model step, its schema, its kinds and the name of the function that keys them
STEPS: Final = MappingProxyType(
    {
        "items": (ITEMS_SCHEMA, ITEM_KINDS, "item"),
        "definitions": (DEFINITIONS_SCHEMA, DEFINITION_KINDS, "definition"),
    }
)
# the fields that name a proposal of each kind (REQ-CGB-018)
KIND_FIELDS: Final = MappingProxyType(
    {
        "item": ("name",),
        "relation": ("source", "target", "relation"),
        "definition": ("term", "definition"),
        "fact": ("statement",),
    }
)

# the saved form (REQ-API-092, 093; IF-106 v0)
CATEGORY_FIELDS: Final = MappingProxyType(
    {
        "item": ("name",),
        "definition": ("term", "definition"),
        "fact": ("statement",),
    }
)

# fields of an item that are no text for a step: `type` is a label, `source` and
# `proposed` are provenance (REQ-CGB-036, REQ-CGB-038)
NOT_TEXT: Final = ("type", "name", "source", "proposed")
# graph_model.CONTEXT_HEADER, not imported: the builder needs no storage layer
CONTEXT_HEADER: Final = ("categories", "relations", "budget")

# the builder's steps; context_builder.py adds them
FUNCTIONS: Final = OpenTable[Callable[..., Any]]()

# checked: the options that may be given by position, in their order
CHECKED_POSITIONAL: Final = ("kinds",)

# judge: the options that may be given by position, in their order
JUDGE_POSITIONAL: Final = ("detail",)

# build: the options that may be given by position, in their order
BUILD_POSITIONAL: Final = ("settings", "clock")

# record_of: the options that may be given by position, in their order
RECORD_POSITIONAL: Final = ("pin", "settings", "measured")

# node_collect: the options that may be given by position, in their order
COLLECT_POSITIONAL: Final = ("merged", "settings")
