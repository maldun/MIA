"""Shared set-up of the builder's acceptance tests (G-V4.BUILDER, A-292, protected after the plan gate): the paths, the module under test and
a recording IF-103 model on a reply function.

The module `context_builder` (repository root) is what these tests fix; its interface, named here once:
  Refused(code, detail)                                   a refused document; `.code` one of unknown_format, no_text, not_utf8
  read_document(name, data) -> {"text", "format"}         REQ-CGB-005 to 008
  chunk(text) -> [str]                                     REQ-CGB-009
  ask_items(chunk, chat, model="MP-light") -> dict         REQ-CGB-010, 012 (chat: an IF-103 model, `chat(messages, schema, model, options)`)
  ask_definitions(chunk, chat, model="MP-light") -> dict   REQ-CGB-011, 012
  warm_up(chat, model="MP-light")                          REQ-CGB-044 (A-298): one fixed definitions request, answer dropped, errors ignored
  check(proposal, text) -> None or a reason of IF-107      REQ-CGB-014 to 017 (proposal: the model's dict plus "kind")
  flag(text) -> {"found", "passages"}                      REQ-CGB-027
  checked(text, chat, model="MP-light", settings=None, clock=None)
      -> {"items": {"accepted", "refused"}, "definitions": {"accepted", "refused"}, "chunks"}    in the shapes of option1.build
         (accepted: dict(proposal, kind); refused: {"item", "reason"}); the list before the merge (REQ-CGB-028, 021)
  build(name, data, chat, model="light", graph_items=None, settings=None, clock=None) -> IF-107 record      REQ-CGB-003 to 032
      graph_items: [(item id, name)] of the chosen context graph; settings: {"proposal_limit", "seconds_limit", "measured"}
  MEASURED                                                 the measured pairs of today (REQ-CGB-030; D-535)
  DEFAULTS                                                 {"proposal_limit": 300, "seconds_limit": 600} (REQ-CGB-022)
  clock: a function giving seconds; build() calls it once when the run starts and once before each chunk (the time gate, REQ-CGB-023)
  the text of an item for a step is its `name`, then its other text fields, joined by " - " (not `source`, not `proposed`); its tokens are
      len(text) // 4, as MIA counts elsewhere (REQ-CGB-036)
  the skill of the builder is skills/context_build.md (pipeline context.build) with budget.seconds (REQ-CGB-026)
  saved_version(version, record, run) -> the new version   REQ-API-092, 093 (the saved form of IF-106 v0)
  read_context(store, descriptor, question) -> {"event": {"graph", "version", "items", "tokens"}, "text", "items": the data of the items given, in order}
      the event first (the run log keeps the first 200 characters of a step's output); "text" is one line "[n] <text of the item>" per item given,
      numbered from 1, "" for none; a model step names {{context.text}} (A-301)
  StoredContexts(graph_model) -> a store for read_context over GraphModel.read_graph / graph_versions
  build_read_context(graph_store) -> {"read_context": f(descriptor, question)}   the code function of `code.read_context` (an APP_BUILT name)
      REQ-CGB-033 to 038 (store: read(graph, version=None); descriptor: {"graph", "version"?, "budget"})
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
for p in (REPO, os.path.join(REPO, "tests", "helpers"), os.path.join(REPO, "tests", "helpers", "mocks")):
    if p not in sys.path:
        sys.path.insert(0, p)

PYTHON = "/home/maldun/prog/Python/venvs/mia312/bin/python"


class RecordingModel:
    """an IF-103 model that answers with reply(messages) and records every call"""

    def __init__(self, reply):
        self.reply, self.calls = reply, []

    def chat(self, messages, schema=None, model="MP-light", options=None):
        self.calls.append({"messages": messages, "schema": schema, "model": model, "options": options})
        return {"message": self.reply(messages), "model": model, "tokens_in": 0, "tokens_out": 0}


def builder():
    import context_builder
    return context_builder
