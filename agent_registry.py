"""
What an agent adds to the core from outside (G-V4.KOKORO prototype, finding 6): functions for the pipelines' library nodes (the `FUNCTIONS` of a module, by name) and
evaluation targets for the harness (a kind of suite and the function that scores a case of it). The core names none of them; it asks this registry.

An agent registers one AgentParts with register(). MIA's parts live in mia_registrations.py. While nothing is registered the registry loads the module named in
DEFAULT_AGENT (MIA's), so every existing caller and test keeps its behaviour; an agent that is not MIA sets DEFAULT_AGENT to None (kokoro_setup does) or registers
its own parts first, and no MIA module is imported.
"""
import importlib

DEFAULT_AGENT = "mia_registrations"      # the module with `parts(AgentParts)`; to go in stage 1, once MIA's wiring registers her parts itself


class AgentParts:
    """`functions` {name: callable} for the library nodes; `targets` a callable(harness) -> {suite kind: function(case, variant, suite) -> (status, output)}"""

    def __init__(self, name, functions=None, targets=None):
        self.name, self.functions, self.targets = name, dict(functions or {}), targets


_registered = []


def register(parts):
    """adds an agent's parts; the same name again is ignored"""
    if all(known.name != parts.name for known in _registered):
        _registered.append(parts)


def _all():
    if DEFAULT_AGENT and not _registered:
        module = importlib.import_module(DEFAULT_AGENT if not __package__ else "." + DEFAULT_AGENT, __package__ or None)
        register(module.parts(AgentParts))
    return list(_registered)


def functions():
    out = {}
    for parts in _all():
        out.update(parts.functions)
    return out


def targets(harness):
    """the evaluation targets of every registered agent, bound to `harness`"""
    out = {}
    for parts in _all():
        if parts.targets is not None:
            out.update(parts.targets(harness))
    return out
