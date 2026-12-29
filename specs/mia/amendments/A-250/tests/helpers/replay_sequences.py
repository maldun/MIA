"""The sequences of TR-REPLAY-002 for the Python and browser checks of G-V4.REPLAY (protected): kept on a graph after its seeded versions through
routes 9 and 10 of whatever speaks them, from `replay_sequences.json` (the same file the page checks read).

    keep(routes, "B")       # routes: read(version=None) -> route 4 answer, save(body) -> route 9 answer, restore(version, reason) -> route 10 answer

An editor version sends its entries as `changes` and the graph they give (played with the backend's own `apply_change`, so a wrong `before`
in the file fails here, at the setup, naming the sequence); a derived version sends the graph only; a restore sends the version and reason.
A refused write fails the setup with the refusal (TR-REPLAY-006: a broken workflow rule is named).
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "replay_sequences.json"), encoding="utf-8") as _f:
    SEQUENCES = json.load(_f)


class SetupRefused(AssertionError):
    pass


def steps(name):
    return copy.deepcopy(SEQUENCES[name])


def played(graph, entries):
    """the graph after `entries`, as the backend plays them (graph_api_v2.apply_change)"""
    import graph_api_v2
    for entry in entries:
        graph = graph_api_v2.apply_change(graph, entry)
    return graph


def body(graph):
    return {"description": graph.get("description"), "nodes": copy.deepcopy(graph["nodes"]), "edges": copy.deepcopy(graph["edges"])}


def keep(routes, name):
    """keeps sequence `name` through `routes`; returns the versions written"""
    written = []
    for i, step in enumerate(steps(name), 1):
        current = routes.read()
        try:
            if step["kind"] == "restore":
                answer = routes.restore(step["version"], step.get("reason"))
            elif step["kind"] == "editor":
                graph = played(current["graph"], step["entries"])
                answer = routes.save({"graph": body(graph), "expected_version": current["version"], "changes": step["entries"]})
            else:
                graph = played(routes.read(step["base"])["graph"], step["entries"])
                answer = routes.save({"graph": body(graph), "expected_version": current["version"]})
        except Exception as err:
            raise SetupRefused("setup: sequence %s, version %d of the sequence refused: %s" % (name, i, err))
        if not answer.get("changed"):
            raise SetupRefused("setup: sequence %s, version %d of the sequence changed nothing: %s" % (name, i, answer))
        written.append(answer["version"])
    return written
