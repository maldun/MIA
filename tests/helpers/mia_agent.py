"""MIA's tables, functions and evaluation targets, handed to the core explicitly (A-322, D-973). The core holds no agent's parts in a module-level default,
so a test that needs MIA's records, her code functions or her evaluation targets builds them with this module. It is the one place of the protected tests that
knows both sides, as mia_registrations.py is for the product.

    from mia_agent import Storage              # a Storage with MIA's tables (the layer's own default before D-973)
    mia_agent.functions()["apply_rules"]       # the core's functions and MIA's, by name
    mia_agent.Harness(core)                    # a Harness with MIA's evaluation targets (text_rules, digest)
The calls follow IF-407 (TableSet, AgentParts); a change of that contract changes this file by amendment.
Until SEAMS has built them (the layer has no `TableSet`, there is no `agent_registry`) each call does what the code does today, so the tests can be amended first."""
import importlib


def _module(name):
    """the module of the product by its plain name, or inside the package MIA (the modules fall back to plain imports so single tests run as scripts)"""
    try:
        return importlib.import_module(name)
    except ImportError:
        return importlib.import_module("MIA." + name)


def tables(layer=None):
    """MIA's TableSet list for the Storage layer `layer` (a module of it; the default is the imported one, a test that loads the layer by file path hands its own)"""
    layer = layer or _module("storage")
    if not hasattr(layer, "TableSet"):
        return None            # the layer before D-973: it loads MIA's tables itself
    return [_module("record_tables").table_set(layer.TableSet)]


def parts():
    """MIA's AgentParts, or None before the core has them"""
    try:
        registry = _module("agent_registry")
    except ImportError:
        return None
    return _module("mia_registrations").parts(registry.AgentParts)


def Storage(backend, **options):
    """the Storage layer on `backend` with MIA's tables"""
    layer = options.pop("layer", None) or _module("storage")
    sets = tables(layer)
    return layer.Storage(backend, **options) if sets is None else layer.Storage(backend, tables=sets, **options)


def table_definitions():
    """the table definitions the layer serves with MIA's tables"""
    layer = _module("storage")
    sets = tables(layer)
    return layer.table_definitions() if sets is None else layer.table_definitions(sets)


def functions():
    """the functions code nodes name: the core's (common_operations) and MIA's"""
    mine = parts()
    return {**_module("common_operations").FUNCTIONS, **(mine.functions if mine else {})}


def Harness(core=None, **options):
    """a Harness with MIA's evaluation targets; targets the test hands in win over them"""
    own = options.pop("targets", None)
    harness = _module("harness").Harness(core, **options)
    mine = parts()
    if mine is not None and mine.targets is not None:
        harness.targets.update(mine.targets(harness))
    harness.targets.update(own or {})
    return harness
