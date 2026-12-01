"""The import of a skill's converted pipeline as its stored graph (N-2.3, G-V4.GRAPHSTORE.MIGRATION; REQ-WFM-216 to 219, REQ-WFM-221).

The pipeline is converted and bound as RUN's checks convert it (pipeline_graph.convert, bind_skill, the latest library nodes) and saved through
CORE's save path as the stored graph `<pipeline name>@<pipeline version>`. No skill record is written (D-571).

- import_skill(core, skill_name, store, agree=False, author="import") -> {"status", "graph", "version", "differences", "reason"}
  status `saved` (first import, or a changed one with agree=True), `unchanged`, `differs` (nothing saved; the differences listed), `refused`
- UI_SKILLS: the nine user-interface skills, which stay on the old runner until G-V4.GRAPHAPI.SWITCH (skill_converter.UI_REASON)
"""
import os

try:
    from . import pipeline_graph, skill_converter
    from .graph_model import GraphModel
    from .storage import StorageError
except ImportError:  # used as plain script / in tests
    import pipeline_graph
    import skill_converter
    from graph_model import GraphModel
    from storage import StorageError

# the 15 skills without the six that have an equivalence requirement (skill_converter.SUITE_OF)
UI_SKILLS = ("chat", "check_speech", "memory_write", "review_abstract", "review_full", "review_keywords", "review_section", "review_summary", "summarize")
SWITCH = "G-V4.GRAPHAPI.SWITCH"


def _answer(status, graph=None, version=None, differences=None, reason=None):
    return {"status": status, "graph": graph, "version": version, "differences": differences or [], "reason": reason}


def converted_graph(core, skill_name):
    """(graph ID, the converted and bound graph) of a skill, or (None, the reason it cannot be converted); as tools/eval.py store_skill_graph builds it"""
    skill = core.skills.get(skill_name)
    if skill is None:
        return None, "there is no skill %s" % skill_name
    pipeline = core.library.resolve(skill["pipeline"], "pipeline")
    nodes = skill_converter._latest_nodes(os.path.join(core.library.shipped_dir, "nodes"))
    found = pipeline_graph.convert({k: v for k, v in pipeline.items() if not k.startswith("_")}, nodes, (skill.get("budget") or {}).get("seconds", 300))
    if found["graph"] is None:
        return None, "%s cannot be converted: %s" % (skill_name, "; ".join("%s: %s" % (r["node"], r["reason"]) for r in found["refused"]))
    graph_id = skill_converter.pipeline_ref(pipeline)
    return graph_id, dict(pipeline_graph.bind_skill(found["graph"], nodes, skill, None), id=graph_id)


def _changed_fields(old, new):
    """the names of the fields that differ; the fields of `data` by their own names"""
    fields = [f for f in sorted(set(old) | set(new)) if f not in ("id", "data") and old.get(f) != new.get(f)]
    old_data, new_data = old.get("data") or {}, new.get("data") or {}
    return fields + [f for f in sorted(set(old_data) | set(new_data)) if old_data.get(f) != new_data.get(f)]


def differences(stored, converted):
    """REQ-WFM-218: the steps and connections added, removed and changed from the stored version to the converted pipeline"""
    found = []
    for what, key in (("step", "nodes"), ("connection", "edges")):
        old = {part["id"]: part for part in stored[key]}
        new = {part["id"]: part for part in converted[key]}
        for part_id in list(old) + [i for i in new if i not in old]:
            if part_id not in new:
                found.append({"what": what, "id": part_id, "change": "removed", "fields": []})
            elif part_id not in old:
                found.append({"what": what, "id": part_id, "change": "added", "fields": []})
            elif old[part_id] != new[part_id]:
                found.append({"what": what, "id": part_id, "change": "changed", "fields": _changed_fields(old[part_id], new[part_id])})
    return found


def import_skill(core, skill_name, store, agree=False, author="import"):
    """Imports one skill (REQ-WFM-216 to 219, 221); `store` is a GraphModel on the live store, saving as `author`."""
    if skill_name in UI_SKILLS:
        return _answer("refused", reason="%s stays on the old runner until %s" % (skill_name, SWITCH))
    graph_id, graph = converted_graph(core, skill_name)
    if graph_id is None:
        return _answer("refused", reason=graph)
    try:
        newest = store.read_graph(graph_id)
    except StorageError as err:
        if err.code != "not_found":
            raise
        newest = None
    content = lambda g: {k: v for k, v in g.items() if k != "id"}      # noqa: E731
    if newest is not None and content(newest) == content(graph):
        return _answer("unchanged", graph_id, len(store.graph_versions(graph_id)))
    listed = differences(newest, graph) if newest is not None else []
    if newest is not None and not agree:
        return _answer("differs", graph_id, len(store.graph_versions(graph_id)), listed or [{"what": "graph", "id": graph_id, "change": "changed",
                                                                                              "fields": _changed_fields(newest, graph)}])
    saved = GraphModel(store.tables, author).save_graph(graph)
    if not saved.saved:
        return _answer("refused", graph_id, reason="the graph %s was not saved: %s" % (graph_id, saved.rules or "%s %s" % (saved.rule, saved.detail)))
    return _answer("saved", graph_id, saved.version, listed)
