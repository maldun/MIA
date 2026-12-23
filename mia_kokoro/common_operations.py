# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The common operations of the shipped library nodes.

Part of the converted skills (G-V2.CONVERT, task T-CV-03b, A-123, D-248). The functions
the library nodes name (the FUNCTIONS registries of research, extraction, verification,
number_gate and the offline checks; an agent's own functions come with its AgentParts)
live here once, as the same function objects; the thin entries of the toolbox call them
by name, so no function exists twice. The old registries stay in their modules and keep
working.

- FUNCTIONS: {name: function}, every function a shipped code node names; call(name,
  args) runs FUNCTIONS[name](**args). Some functions are built by the app from its
  wiring (the web checks, the script checks, hard_checks_*): FUNCTIONS holds a
  placeholder for them that raises FunctionUnbound until the app calls
  bind(name, function), so a missing wiring is a clear refusal and never a silent wrong
  value.
- A tool or the model reaches a transform as a JSON descriptor in a data node (D-248):
  {"tool": name, "settings": {...}} or {"model": profile, "options": {...}}. A
  descriptor is resolved only against what the agent registered (D-248 D):
  register_tool(name, function, settings=(declared keys,)),
  register_model(profile, chat), reset() empties both. resolve_tool(descriptor) ->
  function with the settings applied; ToolMissing for an unknown name, DescriptorRefused
  for a setting the tool did not declare; resolve_model(descriptor) ->
  (chat, profile, options); ModelMissing for an unknown profile. Untrusted text never
  becomes a name: only the registry decides.
- model_step(system, template, schema, inputs, retries=1) and tool_step(inputs): what a
  thin entry's `stage(inputs, outputs, node)` calls; the descriptor sits in
  inputs["model"] or inputs["tool"], every other input is an argument of the step.
"""

import contextvars
import functools
import json
import threading
from collections.abc import Callable, Mapping
from typing import Any

from . import (
    checks,
    context_builder,
    control_flow,
    extraction,
    number_gate,
    research,
    verification,
    web_tools,
)
from .common_operations_constants import (
    APP_BUILT,
    FUNCTIONS,
    SHOWN_PROBLEMS,
    TOLD_PROBLEMS,
)
from .json_types import Json, is_dict, is_list
from .pipeline import NOT_COUNTED, BudgetExceeded, NodeError, render
from .pipeline_constants import FENCED_JSON
from .schema_check import check as check_schema


class DescriptorRefusedError(Exception):
    """A descriptor names something not registered or sets what was not declared."""


# the former name, the same class
DescriptorRefused = DescriptorRefusedError


class ToolMissingError(DescriptorRefusedError):
    """The descriptor names a tool the agent did not register."""


# the former name, the same class
ToolMissing = ToolMissingError


class ModelMissingError(DescriptorRefusedError):
    """The descriptor names a model profile the agent did not register."""


# the former name, the same class
ModelMissing = ModelMissingError


class FunctionUnboundError(Exception):
    """A function the app builds from its wiring was called before the app bound it."""


# the former name, the same class
FunctionUnbound = FunctionUnboundError


class _State:
    """What one converted run needs besides its arguments (F-01).

    The registries, the tool budgets with the door and the events (T-CV-06a), the stop
    rules of the controllers (D-258). One object per run, kept in a context variable: a
    run in another thread has its own, and the threads of a parallel map copy the
    context of their run, so they share it.
    """

    def __init__(self) -> None:
        """Start with empty registries."""
        self.bound: dict[str, Callable[..., Any]] = {}
        # the agent's and the run's own functions: they win over FUNCTIONS
        self.functions: dict[str, Callable[..., Any]] = {}
        # name -> (function, declared setting keys)
        self.tools: dict[str, tuple[Callable[..., Any], tuple[str, ...]]] = {}
        self.models: dict[str | None, Any] = {}  # profile -> chat object
        # the tool budgets, the door and the events; empty outside run_converted:
        # then nothing is counted
        self.run: dict[str, Any] = {}
        # "call" (use, args) -> value of a library node, "limits": the stop rules of
        # this run (control_flow.Limits)
        self.control: dict[str, Any] = {}


_STATE: contextvars.ContextVar[_State] = contextvars.ContextVar(
    "common_operations_state"
)


def _state() -> _State:
    try:
        return _STATE.get()
    except LookupError:
        state = _State()
        _STATE.set(state)
        return state


def _late(name: str) -> Callable[..., Any]:
    def unbound(**args: Any) -> Any:
        bound = _state().bound
        if name not in bound:
            raise FunctionUnboundError(
                f"{name} is built by the app and has not been bound here"
            )
        out = bound[name](**args)
        # REQ-CGB-037: the read stage's own event is one of the run's events (a
        # step's output is cut in the run log)
        if name == "read_context":
            _event(dict(out["event"], kind="context_read"))
        return out

    return unbound


def _quote_checked(collect: Callable[..., Any]) -> Callable[..., Any]:
    """REQ-CGB-049: the builder's collect node ends the check step.

    Its record gives the run one `quote_check` event.
    """

    def collected(**args: Any) -> Any:
        record = collect(**args)
        _event(context_builder.quote_check_event(record))
        return record

    return collected


def _part(value: Any, part: str) -> Any:
    return value[int(part)] if is_list(value) else value[part]


def pick_field(value: Any, path: object = "") -> Any:
    """The part of `value` at a dot-separated path.

    Dict keys, list indexes as numbers; the pick transform of a field reference like
    `$raw.claims`.
    """
    here = value
    for part in [p for p in str(path).split(".") if p]:
        try:
            here = _part(here, part)
        except (KeyError, IndexError, ValueError, TypeError):
            raise KeyError(f"pick_field: no {part!r} at path {path!r}") from None
    return here


# The old registries are merged without copying a function; the rest are plain functions
# of web_tools or built by the app (core.py, web_app.py). An agent's own functions are
# not here: they live in its Registry (agent_registry), one per set-up (D-973).
FUNCTIONS.update(
    {
        **checks.OFFLINE_FUNCTIONS,
        **extraction.FUNCTIONS,
        **verification.FUNCTIONS,
        **number_gate.FUNCTIONS,
        **research.FUNCTIONS,
        **context_builder.FUNCTIONS,
        "pick_field": pick_field,
        "chunk_text": web_tools.chunk_text,
        "untrusted": web_tools.untrusted,
        "injection_signals": web_tools.injection_signals,
    }
)
for _name in APP_BUILT:
    FUNCTIONS[_name] = _late(_name)
FUNCTIONS["builder_collect"] = _quote_checked(context_builder.node_collect)


# names an agent declares as built by its app; the core's own list is APP_BUILT
_APP_DECLARED: set[str] = set()


def app_built(name: str) -> Callable[..., Any]:
    """An agent says that its app builds the function `name`.

    It is not in the core's APP_BUILT: a run may then bind it, and the returned
    placeholder raises FunctionUnbound until a run did; the agent puts it into
    FUNCTIONS and its registry itself.
    """
    _APP_DECLARED.add(name)
    return _late(name)


def bind(name: str, function: Callable[..., Any]) -> None:
    """Give a function the app builds its implementation.

    The name is one of APP_BUILT or one an agent declared.
    """
    if name not in APP_BUILT and name not in _APP_DECLARED:
        raise ValueError(f"{name} is not a function that waits for the app")
    _state().bound[name] = function


def register_function(name: str, function: Callable[..., Any]) -> None:
    """Give this run a function of its agent.

    One the app builds is bound as such; any other is the run's own and wins over
    FUNCTIONS. It is kept with the run, so no other agent or run sees it (D-973).
    """
    if name in APP_BUILT:
        bind(name, function)
    else:
        _state().functions[name] = function


def call(name: str, args: Mapping[str, Any]) -> Any:
    """Run the function of that name with `args`."""
    return (_state().functions.get(name) or FUNCTIONS[name])(**args)


def register_tool(
    name: str, function: Callable[..., Any], settings: tuple[str, ...] | list[str] = ()
) -> None:
    """Register a tool with the settings a descriptor may set."""
    _state().tools[name] = (function, tuple(settings))


def register_model(profile: str | None, chat: Any) -> None:
    """Register the chat object of a model profile (None: of a skill naming none)."""
    _state().models[profile] = chat


def register_run(
    budget: Mapping[str, Any] | None = None,
    tool_keys: Mapping[str, str] | None = None,
    door: Any = None,
    door_tools: Mapping[str, str] | None = None,
    run_id: str = "converted",
) -> None:
    """Register what counts and records the run.

    The budget of the run (skill budget keys), the budget key of each tool, and the
    IF-402 door (`call(run, tool, args)`) with the tools that go through it.
    """
    run = _state().run
    run.clear()
    run.update(
        budget=dict(budget or {}),
        tool_keys=dict(tool_keys or {}),
        door=door,
        door_tools=dict(door_tools or {}),
        run_id=run_id,
        calls={},
        events=[],
        lock=threading.Lock(),
        budget_end=None,
    )


def run_events() -> list[Any]:
    """A copy of the events of the run."""
    return list(_state().run.get("events", []))


def budget_end() -> Any:
    """The reason of the budget end of the run, else None.

    A budget key, seconds or steps.
    """
    return _state().run.get("budget_end")


def note_budget_end(exc: BaseException) -> None:
    """Keep the reason of the first budget end of the run."""
    run = _state().run
    if run and run["budget_end"] is None:
        run["budget_end"] = str(exc.args[0]) if exc.args else "budget"


def register_control(call: Callable[..., Any] | Any, limits: Any = None) -> None:
    """Register what the controllers need of the run (D-258).

    The call of a library node by its ID and the stop rules.
    """
    _state().control.update(call=call, limits=limits)


def control_step(inputs: Mapping[str, Any], outputs: list[str], node: Json) -> Json:
    """What the thin entries control.branch, control.map and control.loop run.

    `node` is the settings {"construct": kind, "node": the JSON of the construct}.
    """
    control = _state().control
    if "call" not in control:
        raise RuntimeError(
            "no node call is registered: the controllers run only inside run_converted"
        )
    try:
        return control_flow.run_construct(
            node["node"], inputs, outputs, control["call"], control.get("limits")
        )
    except BudgetExceeded as exc:
        note_budget_end(exc)
        raise


def reset() -> None:
    """A fresh state for the run that starts in this context.

    F-01: never clears what another run uses.
    """
    _STATE.set(_State())


def resolve_tool(descriptor: object) -> Callable[..., Any]:
    """The registered tool a descriptor names, with its settings applied."""
    name = descriptor.get("tool") if is_dict(descriptor) else None
    tools = _state().tools
    if not is_dict(descriptor) or not isinstance(name, str) or name not in tools:
        raise ToolMissingError(f"the tool {name!r} is not registered")
    function, declared = tools[name]
    settings: Json = descriptor.get("settings") or {}
    undeclared = sorted(set(settings) - set(declared))
    if undeclared:
        named = ", ".join(undeclared)
        raise DescriptorRefusedError(
            f"the tool {name} does not declare the settings {named}"
        )
    return functools.partial(function, **settings)


def resolve_model(descriptor: object) -> tuple[Any, str | None, Any]:
    """(chat, profile, options) of the registered profile a descriptor names.

    A descriptor whose "model" is None names no profile: the chat object chooses, as
    on the old runner.
    """
    named: Json = descriptor if is_dict(descriptor) else {}
    profile = named.get("model")
    models = _state().models
    if (
        "model" not in named
        or not isinstance(profile, str | None)
        or profile not in models
    ):
        raise ModelMissingError(f"the model {profile!r} is not registered")
    return models[profile], profile, named.get("options") or None


def _opening(system: str | None, template: str, variables: Json) -> list[Json]:
    messages: list[Json] = []
    if system:
        messages.append(
            {"role": "system", "content": render(system, variables, strict=False)}
        )
    messages.append({"role": "user", "content": render(template, variables)})
    return messages


def _judged(reply: str, schema: Json) -> tuple[Any, list[str]]:
    """The value of a reply and its problems against the schema."""
    fenced = FENCED_JSON.match(reply)
    try:
        value = json.loads(fenced.group(1) if fenced else reply)
        return value, check_schema(value, schema)
    except ValueError as error:
        return None, [f"the reply is not valid JSON ({error})"]


def _repair(reply: str, problems: list[str]) -> list[Json]:
    told = "; ".join(problems[:TOLD_PROBLEMS])
    text = (
        f"Your reply was not valid: {told}. "
        "Answer again with only valid JSON that fits the schema."
    )
    return [{"role": "assistant", "content": reply}, {"role": "user", "content": text}]


def model_step(
    system: str | None,
    template: str,
    schema: Json | None,
    inputs: Mapping[str, Any],
    retries: float | str = 1,
) -> Any:
    """The call the old runner makes for a library node of kind model.

    As pipeline.Runner._do_model, without budgets and events, which belong to the
    runner.
    """
    descriptor = inputs.get("model")
    chat, profile, options = resolve_model(descriptor)
    name = descriptor.get("name") if is_dict(descriptor) else None
    variables = {key: value for key, value in inputs.items() if key != "model"}
    messages = _opening(system, template, variables)
    for attempt in range(int(retries) + 1):
        reply = chat.chat(
            messages, schema=schema, model=name, profile=profile, options=options
        )
        if schema is None:
            return reply
        value, problems = _judged(reply, schema)
        if not problems:
            return value
        if attempt >= int(retries):
            shown = "; ".join(problems[:SHOWN_PROBLEMS])
            raise NodeError(f"the model's answer does not fit the schema: {shown}")
        messages = [*messages, *_repair(reply, problems)]
    return None


def _reserve(run: Json, key: str) -> None:
    """Count the call before it runs; BudgetExceeded over the limit."""
    with run["lock"]:  # reserved before the call: map items run in parallel
        run["calls"][key] = run["calls"].get(key, 0) + 1
        count = run["calls"][key]
    limit = run["budget"].get(key)
    if limit is None:
        return
    _event(
        {
            "kind": "budget_spent",
            "name": key,
            "amount": 1,
            "used": count,
            "limit": limit,
        }
    )
    if count > limit:
        exc = BudgetExceeded(key)
        note_budget_end(exc)
        raise exc


def _uncount(run: Json, key: str | None, exc: Exception) -> None:
    """IF-402: a call the door refuses counts nothing."""
    refusal = exc.__cause__ if isinstance(exc, BudgetExceeded) else exc
    if key and getattr(refusal, "code", None) in NOT_COUNTED:
        with run["lock"]:
            run["calls"][key] -= 1


def _through_door(run: Json, name: Any, args: Json) -> tuple[Any, Any]:
    """(output, trust) of a call of the IF-402 door."""
    limits = {
        tool: run["budget"][k]
        for tool, k in run["door_tools"].items()
        if k in run["budget"]
    }
    try:
        found = run["door"].call({"id": run["run_id"], "limits": limits}, name, args)
    except Exception as exc:
        if getattr(exc, "code", None) == "budget":
            ended = BudgetExceeded(run["door_tools"].get(name) or name)
            note_budget_end(ended)
            raise ended from exc
        raise
    return found["output"], found["trust"]


def tool_step(inputs: Mapping[str, Any]) -> Any:
    """A tool node (T-CV-06a).

    Counted against the budget key of the tool before it runs (one counter per run, also
    for parallel map items), through the IF-402 door when the app gave one for this
    tool, with tool_call and budget_spent events; outside run_converted (no run
    registered) it only calls the tool.
    """
    descriptor = inputs.get("tool")
    name: Any = descriptor.get("tool") if is_dict(descriptor) else None
    args = {key: value for key, value in inputs.items() if key != "tool"}
    run = _state().run
    door = run.get("door") is not None and name in run.get("door_tools", {})
    function = None if door else resolve_tool(descriptor)
    key: str | None = run.get("tool_keys", {}).get(name)
    if key:
        _reserve(run, key)
    try:
        if function is None:
            output, trust = _through_door(run, name, args)
        else:
            output, trust = function(**args), None
    except Exception as exc:
        _uncount(run, key, exc)
        raise
    _event({"kind": "tool_call", "tool": name, "trust": trust})
    return output


def _event(event: Json) -> None:
    run = _state().run
    if run:
        with run["lock"]:
            run["events"].append(event)
