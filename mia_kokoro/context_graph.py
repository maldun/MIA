# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The context graph of a run (ui/REQUIREMENTS_CORE.md 13c, 13d, 4b).

The events of a run replayed into a graph, and views of it that fit a context budget.

  G1  replay() is a pure function from the events of a run to a graph: no clock, no
      network, no model, the same events give the same graph. The graph is never stored
      on its own; it is rebuilt from the log (CG11)
  G2  the shape follows the Co-Simulation Process Graph (4b): data nodes (question,
      plan, subtask, query, source, page, passage, claim, draft sentence, open slot)
      are never connected to each other; every connection passes through a process
      instance (the event that used the inputs and produced the outputs), whose
      identity is (ID, IID) = (actor, seq). Relations such as "supports" are derived
      from process instances (the verification), which carry who judged, in which style
      and how sure
  G3  every item has the seq of the event that made it, so everything can be traced
      back (provenance())
  G4  a view contracts sets of nodes into auxiliary nodes without changing the graph
      (hierarchy graph, PG16): loss-free, recursive, sets of at least two nodes;
      render() shows the graph at the granularity that fits a budget, expanding the
      parts that matter most (open slots, conflicts, unverified claims) first
  G5  a broken log is reported (problems), never turned into a wrong graph silently:
      unknown references create a placeholder node and a problem
"""

import hashlib
from collections.abc import Callable, Mapping, Sequence
from types import MappingProxyType
from typing import Any

from . import events as ev
from .context_graph_constants import (
    CHARS_PER_TOKEN,
    CLAIM_STATUSES,
    CLAIM_WEIGHTS,
    COMPARED_FIELDS,
    CREATORS,
    CUT_MARGIN_CHARS,
    DATA,
    DEFAULT_BUDGET_TOKENS,
    GROUP_GOAL_CHARS,
    LABEL_CHARS,
    LINE_WHAT_CHARS,
    MAX_SUBTASK_PASSES,
    MIN_GROUP_MEMBERS,
    NAME_PREFIX_CHARS,
    NOT_SUBTASK_BOUND,
    OTHER_TEXT_CHARS,
    PAGE_REF_CHARS,
    PROCESS,
    QUERY_ID_CHARS,
    QUERY_TEXT_CHARS,
    RELATION_VERDICTS,
    SECONDS_DIGITS,
    SLOT_OPEN_WEIGHT,
    SLOT_TARGET_CHARS,
    SOURCE_NAME_CHARS,
    SOURCE_TITLE_CHARS,
    UNANCHORED_WEIGHT,
)
from .json_types import Json

__all__ = [
    "CREATORS",
    "DATA",
    "PROCESS",
    "Graph",
    "View",
    "default_view",
    "diff",
    "render",
    "replay",
    "replay_run",
    "to_dot",
    "to_mermaid",
]


class Graph:
    """The nodes, edges and problems of one run, and what can be read from them."""

    def __init__(self, run: str | None = None) -> None:
        """An empty graph of the run `run`; `replay` fills it."""
        self.run = run
        self.nodes: dict[str, Json] = {}
        self.edges: list[Json] = []
        self.problems: list[str] = []
        self.meta: Json = {
            "strategy": None,
            "templates": [],
            "stop": None,
            "checkpoints": [],
            "budget": [],
            "escalations": [],
            "feedback": [],
            "conflicts": [],
            "question": None,
        }
        self._claim_verdicts: dict[str, list[Json]] = {}

    # --- building (used by replay) ---
    def add(self, id_: str, cls: str, type_: str, seq: Any, **attrs: Any) -> Json:
        """The node `id_`, made now or found; attributes that are not None are set."""
        node: Json | None = self.nodes.get(id_)
        if node is None:
            node = {
                "id": id_,
                "cls": cls,
                "type": type_,
                "ID": attrs.pop("ID", None),
                "IID": attrs.pop("IID", None),
                "seq": seq,
                "attrs": {},
                "status": attrs.pop("status", None),
            }
            self.nodes[id_] = node
        node["attrs"].update({k: v for k, v in attrs.items() if v is not None})
        return node

    def link(self, src: str, dst: str, kind: str, seq: Any) -> None:
        """The edge from `src` to `dst`, once."""
        edge = {"src": src, "dst": dst, "kind": kind, "seq": seq}
        if edge not in self.edges:
            self.edges.append(edge)

    def add_verdict(self, claim_id: str, verdict: Json) -> None:
        """A verdict of a verification process on a claim."""
        self._claim_verdicts.setdefault(claim_id, []).append(verdict)

    # --- reading ---
    def data(self, type_: str | None = None) -> list[Json]:
        """The data nodes, of one type or of all."""
        return [
            n
            for n in self.nodes.values()
            if n["cls"] == DATA and (type_ is None or n["type"] == type_)
        ]

    def processes(self, type_: str | None = None) -> list[Json]:
        """The process instances, of one type or of all."""
        return [
            n
            for n in self.nodes.values()
            if n["cls"] == PROCESS and (type_ is None or n["type"] == type_)
        ]

    def neighbours(
        self, id_: str, kind: str | None = None, direction: str | None = None
    ) -> list[str]:
        """The ids at the other end of the edges of a node (kind, direction)."""
        out: list[str] = []
        for e in self.edges:
            if kind and e["kind"] != kind:
                continue
            if e["src"] == id_ and direction in (None, "out"):
                out.append(e["dst"])
            elif e["dst"] == id_ and direction in (None, "in"):
                out.append(e["src"])
        return out

    def claim_status(self, claim_id: str) -> str | None:
        """The status of a claim, None for a node that is not there.

        unverified | supported | contradicted | conflicting | not_found | superseded,
        from the verification processes and the conflicts.
        """
        node = self.nodes.get(claim_id)
        if node is None:
            return None
        verdicts = {v["verdict"] for v in self._claim_verdicts.get(claim_id, [])}
        return _early_status(node["attrs"]) or _verdict_status(verdicts)

    def relations(self, kind: str) -> list[tuple[Any, ...]]:
        """The derived relations 'supports' | 'contradicts'.

        As (passage, claim, process seq, judge, confidence); G2: they come from the
        verification processes.
        """
        wanted = RELATION_VERDICTS[kind]
        out = [
            (v.get("passage"), claim_id, v["seq"], v["judge"], v["confidence"])
            for claim_id, verdicts in self._claim_verdicts.items()
            for v in verdicts
            if v["verdict"] == wanted
        ]
        return sorted(out, key=lambda r: r[2])

    def open_slots(self) -> list[Json]:
        """The slots no claim has closed."""
        return [n for n in self.data("slot") if n["status"] == "open"]

    def cost_by_actor(self) -> dict[str, Json]:
        """Calls, seconds and tokens per actor from the model_call events."""
        table: dict[str, Json] = {}
        for p in self.processes("model_call"):
            attrs = p["attrs"]
            row = table.setdefault(
                attrs.get("actor") or "?",
                {
                    "calls": 0,
                    "seconds": 0.0,
                    "tokens_in": 0,
                    "tokens_out": 0,
                    "invalid": 0,
                },
            )
            row["calls"] += 1
            row["seconds"] = round(
                row["seconds"] + (attrs.get("seconds") or 0.0), SECONDS_DIGITS
            )
            row["tokens_in"] += attrs.get("tokens_in") or 0
            row["tokens_out"] += attrs.get("tokens_out") or 0
            row["invalid"] += 0 if attrs.get("valid", True) else 1
        return table

    def _sources(self, dst: str, kind: str) -> list[str]:
        """The ids that have an edge of that kind to `dst`."""
        return [e["src"] for e in self.edges if e["dst"] == dst and e["kind"] == kind]

    def provenance(self, node_id: str) -> list[tuple[str, str, list[str]]]:
        """How a node came about (G3).

        [(node id, the process that produced it, [the ids it used])], from the node
        back to the question, nearest first.
        """
        steps: list[tuple[str, str, list[str]]] = []
        seen: set[str] = set()
        queue = [node_id]
        while queue:
            current = queue.pop(0)
            if current in seen:
                continue
            seen.add(current)
            for proc in self._sources(current, "produced"):
                used = self._sources(proc, "used")
                steps.append((current, proc, used))
                queue.extend(used)
        return steps

    def explain(self, node_id: str) -> list[str]:
        """The provenance as lines of text: what the node is, then each step back."""
        node = self.nodes.get(node_id)
        if node is None:
            return [f"unknown node {node_id}"]
        lines = [_describe(self, node)]
        for current, proc, used in self.provenance(node_id):
            lines.append(_explained_step(current, self.nodes[proc], used))
        return lines

    def _edge_problems(self) -> list[str]:
        out: list[str] = []
        for e in self.edges:
            out += [
                f"edge {e['src']} -> {e['dst']}: node {end} does not exist"
                for end in (e["src"], e["dst"])
                if end not in self.nodes
            ]
            a, b = self.nodes.get(e["src"]), self.nodes.get(e["dst"])
            if a and b and a["cls"] == DATA and b["cls"] == DATA:
                out.append(
                    f"data node {e['src']} is connected to data node {e['dst']} "
                    "without a process between"
                )
        return out

    def _identity_problems(self) -> list[str]:
        out: list[str] = []
        identities: dict[tuple[Any, ...], str] = {}
        for n in self.nodes.values():
            if n["cls"] == DATA and n["IID"] is not None:
                out.append(f"data node {n['id']} has an instance id")
            key = (n["ID"], n["IID"], n["cls"])
            if n["cls"] == PROCESS and key in identities:
                out.append(f"process {n['id']} repeats the identity {key[:2]}")
            identities[key] = n["id"]
        return out

    def validate(self) -> list[str]:
        """The rules of the model (PG19): problems of the graph itself."""
        return [*self.problems, *self._edge_problems(), *self._identity_problems()]

    def summary(self) -> Json:
        """The counts of nodes, edges, types, claims by status, open slots, problems."""
        counts: dict[str, int] = {}
        for n in self.nodes.values():
            counts[n["type"]] = counts.get(n["type"], 0) + 1
        return {
            "nodes": len(self.nodes),
            "edges": len(self.edges),
            "by_type": counts,
            "claims": {
                s: sum(1 for c in self.data("claim") if self.claim_status(c["id"]) == s)
                for s in CLAIM_STATUSES
            },
            "open_slots": len(self.open_slots()),
            "problems": len(self.validate()),
        }


def _early_status(attrs: Json) -> str | None:
    """The status a claim has whatever its verdicts say, else None."""
    if attrs.get("placeholder"):
        return "unknown"  # G5: something an event refers to that no event made
    if attrs.get("superseded_by"):
        return "superseded"
    if attrs.get("in_conflict") and not attrs.get("conflict_resolved"):
        return "conflicting"
    return None


def _verdict_status(verdicts: set[str]) -> str:
    """The status of a claim from the verdicts of its verifications."""
    if {"supported", "contradicted"} <= verdicts:
        return "conflicting"
    for verdict in ("contradicted", "supported"):
        if verdict in verdicts:
            return verdict
    return "not_found" if verdicts == {"not_found"} else "unverified"


def _judge_text(proc: Json) -> str:
    judge: Json = proc["attrs"].get("judge") or {}
    conf = proc["attrs"].get("confidence")
    sure = "" if conf is None else f", confidence {conf:.2f}"
    return f"judge {judge.get('actor', '?')}{sure}"


def _explained_step(current: str, proc: Json, used: Sequence[str]) -> str:
    """One line of `explain`: the node, the process that made it, what that used."""
    attrs = proc["attrs"]
    who = attrs.get("actor") or proc["ID"] or "?"
    extra = ""
    if proc["type"] == "claim_verified":
        verdict, style = attrs.get("verdict"), attrs.get("style")
        extra = f" [{verdict}, {style}, {_judge_text(proc)}]"
    return (
        f"  {current} <- {proc['type']} by {who} (event {proc['IID']}, "
        f"round {attrs.get('round')}){extra} from {', '.join(used) or 'nothing'}"
    )


def _describe_page(kind: str, name: str, tag: str, attrs: Json) -> str:
    ref = ev.excerpt(attrs.get("ref", name), PAGE_REF_CHARS)
    return f"page of {ref}{tag}: {attrs.get('bytes', '?')} bytes"


def _describe_plan(kind: str, name: str, tag: str, attrs: Json) -> str:
    template = ", " + attrs["template"] if attrs.get("template") else ""
    origin, steps = attrs.get("origin", "?"), attrs.get("steps", "?")
    return f"plan ({origin}{template}): {steps} sub-questions"


def _describe_source(kind: str, name: str, tag: str, attrs: Json) -> str:
    title = ev.excerpt(attrs.get("title", ""), SOURCE_TITLE_CHARS)
    source_class = f" ({attrs['source_class']})" if attrs.get("source_class") else ""
    return f"source {ev.excerpt(name, SOURCE_NAME_CHARS)}{tag}: {title}{source_class}"


def _describe_query(kind: str, name: str, tag: str, attrs: Json) -> str:
    return f"query{tag}: {ev.excerpt(attrs.get('text', name), QUERY_TEXT_CHARS)}"


def _describe_slot(kind: str, name: str, tag: str, attrs: Json) -> str:
    target = ev.excerpt(attrs.get("target", ""), SLOT_TARGET_CHARS)
    return f"open slot {name}{tag}: {target}"


def _describe_other(kind: str, name: str, tag: str, attrs: Json) -> str:
    text = (
        attrs.get("text")
        or attrs.get("quote")
        or attrs.get("title")
        or attrs.get("goal")
        or attrs.get("target")
        or name
    )
    shown = ev.excerpt(text, OTHER_TEXT_CHARS)
    return f"{kind} {name[:NAME_PREFIX_CHARS]}{tag}: {shown}"


_DESCRIBERS: Mapping[str, Callable[[str, str, str, Json], str]] = MappingProxyType(
    {
        "page": _describe_page,
        "plan": _describe_plan,
        "source": _describe_source,
        "query": _describe_query,
        "slot": _describe_slot,
    }
)


def _describe(graph: Graph, node: Json) -> str:
    kind = node["type"]
    name = node["id"].split(":", 1)[-1]
    status = graph.claim_status(node["id"]) if kind == "claim" else node["status"]
    tag = f" [{status}]" if status else ""
    return _DESCRIBERS.get(kind, _describe_other)(kind, name, tag, node["attrs"])


# --- replay ---------------------------------------------------------------------------


def _qid(text: Any) -> str:
    digest = hashlib.sha256(str(text).encode("utf-8", "replace")).hexdigest()
    return "query:" + digest[:QUERY_ID_CHARS]


def _replay_question(graph: Graph, event: Json) -> None:
    """The run_start event: the question of the run."""
    payload: Json = event.get("payload") or {}
    question = payload.get("question")
    if question:
        graph.meta["question"] = question
        graph.add("question", DATA, "question", event.get("seq"), text=question)


def _replay_event(graph: Graph, event: Json, procs: dict[Any, str]) -> None:
    """One event: its process instance, its link to its parent, its handler."""
    seq = event.get("seq")
    if event.get("kind") == "run_start":
        _replay_question(graph, event)
        return
    if event.get("kind") != "event":
        return
    type_: Any = event.get("type")
    payload: Json = event.get("payload") or {}
    proc_id = f"proc:{seq}"
    actor = event.get("actor") or event.get("node")
    graph.add(
        proc_id,
        PROCESS,
        type_,
        seq,
        ID=actor or type_,
        IID=seq,
        actor=actor,
        round=event.get("round"),
        item=event.get("item"),
        subtask=payload.get("subtask"),
    )
    procs[seq] = proc_id
    parent = event.get("parent")
    if parent in procs:
        graph.link(procs[parent], proc_id, "follows", seq)
    handler = _HANDLERS.get(type_)
    if handler is None:
        graph.problems.append(f"event {seq}: no handler for type {type_!r}")
        return
    handler(graph, proc_id, seq, payload)


def replay(events: Sequence[Json], run: str | None = None) -> Graph:
    """The context graph of one run (G1).

    Events are read in the order of their seq; lifecycle events are ignored except
    run_start (the question).
    """
    graph = Graph(run)
    for problem in ev.check_log(events):
        graph.problems.append("log: " + problem)
    procs: dict[Any, str] = {}
    for event in sorted(events, key=lambda e: e.get("seq", 0)):
        _replay_event(graph, event, procs)
    _finish(graph)
    return graph


def _used(
    graph: Graph, proc: str, node_id: str, cls_type: str, seq: Any, **attrs: Any
) -> None:
    """The process uses a node.

    A reference to something that was never made creates a placeholder and a problem
    (G5).
    """
    if node_id not in graph.nodes:
        graph.problems.append(
            f"event {seq} refers to {node_id}, which no earlier event made"
        )
        graph.add(
            node_id, DATA, cls_type, seq, status="unknown", placeholder=True, **attrs
        )
    graph.link(node_id, proc, "used", seq)


def _made(
    graph: Graph, proc: str, node_id: str, type_: str, seq: Any, **attrs: Any
) -> Json:
    graph.add(node_id, DATA, type_, seq, **attrs)
    graph.link(proc, node_id, "produced", seq)
    return graph.nodes[node_id]


def _subtask(graph: Graph, proc: str, subtask: Any, seq: Any) -> None:
    if subtask is None:
        return
    sid = f"subtask:{subtask}"
    if sid not in graph.nodes:
        graph.add(sid, DATA, "subtask", seq, status="implied")
    graph.link(sid, proc, "used", seq)


def _h_plan(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    if "question" in graph.nodes:
        graph.link("question", proc, "used", seq)
    _made(
        graph,
        proc,
        f"plan:{seq}",
        "plan",
        seq,
        origin=p.get("origin"),
        template=p.get("template"),
        checks=p.get("checks"),
        steps=p.get("subtasks"),
    )
    goals: Json = p.get("goals") or {}
    for key, goal in goals.items():
        node = _made(graph, proc, f"subtask:{key}", "subtask", seq, goal=goal)
        node["status"] = "planned"


def _h_router(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["strategy"] = p.get("strategy")
    graph.nodes[proc]["attrs"].update(
        strategy=p.get("strategy"), markers=p.get("markers")
    )


def _h_query(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    _subtask(graph, proc, p.get("subtask"), seq)
    _made(
        graph,
        proc,
        _qid(p["query"]),
        "query",
        seq,
        text=p["query"],
        backend=p.get("backend"),
        purpose=p.get("purpose"),
        subtask=p.get("subtask"),
    )


def _h_source_found(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    if p.get("query"):
        qid = _qid(p["query"])
        if qid in graph.nodes:
            graph.link(qid, proc, "used", seq)
    node = _made(
        graph,
        proc,
        f"source:{p['ref']}",
        "source",
        seq,
        title=p.get("title"),
        date=p.get("date"),
        source_class=p.get("source_class"),
        trust=p.get("trust"),
        backend=p.get("backend"),
        rank=p.get("rank"),
    )
    node["status"] = node["status"] or "found"


def _h_source_dropped(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    sid = f"source:{p['ref']}"
    _used(graph, proc, sid, "source", seq)
    graph.nodes[sid]["status"] = "dropped"
    graph.nodes[sid]["attrs"].update(
        drop_reason=p.get("reason"),
        drop_stage=p.get("stage"),
        drop_detail=p.get("detail"),
    )
    graph.nodes[proc]["attrs"].update(reason=p.get("reason"), stage=p.get("stage"))


def _h_page(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    sid = f"source:{p['ref']}"
    _used(graph, proc, sid, "source", seq)
    _made(
        graph,
        proc,
        f"page:{p['hash']}",
        "page",
        seq,
        bytes=p.get("bytes"),
        truncated=p.get("truncated"),
        status_code=p.get("status"),
        ref=p["ref"],
        title=p.get("title"),
    )
    if graph.nodes[sid]["status"] in (None, "found"):
        graph.nodes[sid]["status"] = "fetched"


def _h_passage(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    sid = f"source:{p['source']}"
    _used(graph, proc, sid, "source", seq)
    _subtask(graph, proc, p.get("subtask"), seq)
    node = _made(
        graph,
        proc,
        f"passage:{p['id']}",
        "passage",
        seq,
        quote=p["quote"],
        start=p.get("start"),
        end=p.get("end"),
        subtask=p.get("subtask"),
        source=p["source"],
    )
    node["status"] = "anchored" if p["anchor_ok"] else "unanchored"


def _h_claim(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    passages: list[Any] = p.get("passages") or []
    for pid in passages:
        _used(graph, proc, f"passage:{pid}", "passage", seq)
    _subtask(graph, proc, p.get("subtask"), seq)
    _made(
        graph,
        proc,
        f"claim:{p['id']}",
        "claim",
        seq,
        text=p["text"],
        subtask=p.get("subtask"),
        by=p.get("by"),
    )


def _h_verified(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    cid = f"claim:{p['claim']}"
    _used(graph, proc, cid, "claim", seq)
    passage = None
    if p.get("passage"):
        passage = f"passage:{p['passage']}"
        _used(graph, proc, passage, "passage", seq)
    graph.nodes[proc]["attrs"].update(
        verdict=p["verdict"],
        style=p.get("style"),
        judge=p.get("judge"),
        confidence=p.get("confidence"),
    )
    graph.add_verdict(
        cid,
        {
            "verdict": p["verdict"],
            "passage": passage,
            "seq": seq,
            "judge": p.get("judge"),
            "confidence": p.get("confidence"),
            "style": p.get("style"),
        },
    )


def _h_conflict(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    ids = [f"claim:{c}" for c in p["claims"]]
    for cid in ids:
        _used(graph, proc, cid, "claim", seq)
    winner = f"claim:{p['winner']}" if p.get("winner") else None
    for cid in ids:
        attrs = graph.nodes[cid]["attrs"]
        attrs["in_conflict"] = True
        if p["resolution"] == "newer_source" and winner:
            if cid == winner:
                attrs["conflict_resolved"] = True
            else:
                attrs["superseded_by"] = winner
                attrs["conflict_resolved"] = True
    graph.nodes[proc]["attrs"].update(
        rule=p.get("rule"), resolution=p["resolution"], winner=winner
    )
    graph.meta["conflicts"].append(
        {
            "seq": seq,
            "claims": ids,
            "rule": p.get("rule"),
            "resolution": p["resolution"],
            "winner": winner,
        }
    )


def _h_slot_opened(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    _subtask(graph, proc, p.get("subtask"), seq)
    node = _made(
        graph,
        proc,
        f"slot:{p['subtask']}",
        "slot",
        seq,
        target=p["target"],
        why=p.get("why"),
        subtask=p["subtask"],
    )
    node["status"] = "open"


def _h_slot_closed(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    sid = f"slot:{p['subtask']}"
    _used(graph, proc, sid, "slot", seq)
    graph.nodes[sid]["status"] = "closed"
    if p.get("by_claim"):
        _used(graph, proc, f"claim:{p['by_claim']}", "claim", seq)
        graph.nodes[sid]["attrs"]["closed_by"] = f"claim:{p['by_claim']}"


def _h_draft(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    claims: list[Any] = p.get("claims") or []
    for cid in claims:
        _used(graph, proc, f"claim:{cid}", "claim", seq)
    _made(
        graph, proc, "draft:" + ev.digest(p["text"])[2:], "draft", seq, text=p["text"]
    )


def _h_check(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    target = p.get("target")
    for prefix in ("passage", "claim", "source", "slot"):
        if target and f"{prefix}:{target}" in graph.nodes:
            graph.link(f"{prefix}:{target}", proc, "used", seq)
            if p["result"] == "fail":
                failed = graph.nodes[f"{prefix}:{target}"]["attrs"]
                failed.setdefault("checks_failed", []).append(p["name"])
            break
    graph.nodes[proc]["attrs"].update(name=p["name"], result=p["result"], target=target)


def _h_template(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["templates"].append(
        {
            "template": p["template"],
            "version": p["version"],
            "class": p["problem_class"],
            "test_passed": p.get("test_passed"),
            "seq": seq,
        }
    )
    graph.nodes[proc]["attrs"].update(template=p["template"], version=p["version"])


def _h_escalation(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["escalations"].append(
        {"from": p["from"], "to": p["to"], "trigger": p["trigger"], "seq": seq}
    )
    graph.nodes[proc]["attrs"].update(
        **{"from": p["from"], "to": p["to"], "trigger": p["trigger"]}
    )


def _h_budget(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["budget"].append(
        {"name": p["name"], "used": p["used"], "limit": p["limit"], "seq": seq}
    )
    graph.nodes[proc]["attrs"].update(name=p["name"], used=p["used"], limit=p["limit"])


def _h_checkpoint(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["checkpoints"].append(
        {
            "sources_checked": p["sources_checked"],
            "decision": p["decision"],
            "seq": seq,
        }
    )
    graph.nodes[proc]["attrs"].update(
        sources_checked=p["sources_checked"], decision=p["decision"]
    )


def _h_stop(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["stop"] = {
        "reason": p["reason"],
        "limit": p.get("limit"),
        "detail": p.get("detail"),
        "seq": seq,
    }
    graph.nodes[proc]["attrs"].update(reason=p["reason"], limit=p.get("limit"))


def _h_model_call(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.nodes[proc]["attrs"].update(
        model=p.get("model"),
        digest=p.get("digest"),
        seconds=p.get("seconds"),
        tokens_in=p.get("tokens_in"),
        tokens_out=p.get("tokens_out"),
        valid=p.get("valid"),
        attempt=p.get("attempt"),
        prompt_hash=p.get("prompt_hash"),
        response_hash=p.get("response_hash"),
        schema=p.get("schema"),
    )


def _h_feedback(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.meta["feedback"].append(
        {
            "kind": p["kind"],
            "value": p.get("value"),
            "claim": p.get("claim"),
            "seq": seq,
        }
    )
    if p.get("claim"):
        _used(graph, proc, f"claim:{p['claim']}", "claim", seq)
    graph.nodes[proc]["attrs"].update(kind=p["kind"], value=p.get("value"))


def _h_log_error(graph: Graph, proc: str, seq: Any, p: Json) -> None:
    graph.problems.append(
        f"event {seq} was refused when it was written: "
        f"{p.get('problem')} ({p.get('original_type')})"
    )


_HANDLERS: Mapping[str, Callable[[Graph, str, Any, Json], None]] = MappingProxyType(
    {
        "plan_made": _h_plan,
        "router_decision": _h_router,
        "query_issued": _h_query,
        "source_found": _h_source_found,
        "source_dropped": _h_source_dropped,
        "page_fetched": _h_page,
        "passage_extracted": _h_passage,
        "claim_made": _h_claim,
        "claim_verified": _h_verified,
        "conflict_found": _h_conflict,
        "slot_opened": _h_slot_opened,
        "slot_closed": _h_slot_closed,
        "draft_sentence": _h_draft,
        "check_run": _h_check,
        "template_used": _h_template,
        "escalation": _h_escalation,
        "budget_spent": _h_budget,
        "checkpoint": _h_checkpoint,
        "stop_decision": _h_stop,
        "model_call": _h_model_call,
        "user_feedback": _h_feedback,
        "log_error": _h_log_error,
    }
)


def _finish(graph: Graph) -> None:
    for cid in [n["id"] for n in graph.data("claim")]:
        graph.nodes[cid]["status"] = graph.claim_status(cid)


def replay_run(record: Json) -> Graph:
    """The graph of a run record of run_log.RunLog.read()."""
    return replay(record.get("events") or [], run=record.get("id"))


# --- views: levels of granularity (G4, PG16) ---


class View:
    """An overlay on a graph: groups of nodes contracted into auxiliary nodes.

    The graph is not changed; a group has at least two members; groups can be inside
    groups; expand() undoes a contraction; only the last state of the view needs to be
    kept.
    """

    def __init__(self, graph: Graph) -> None:
        """A view of the graph with no group."""
        self.graph = graph
        self.groups: dict[str, Json] = {}  # id -> {"name", "members": [ids]}
        self.parent: dict[str, str] = {}  # member id -> group id
        self._counter = 0

    def contract(self, name: str, members: Sequence[str]) -> str:
        """The members as one group; ValueError for fewer than two or one in a group."""
        known = [
            m
            for m in dict.fromkeys(members)
            if m in self.graph.nodes or m in self.groups
        ]
        if len(known) < MIN_GROUP_MEMBERS:
            raise ValueError("a group needs at least two members")
        for m in known:
            if m in self.parent:
                raise ValueError(
                    f"{m} is already inside {self.parent[m]}; "
                    "contract that group instead"
                )
        self._counter += 1
        gid = f"group:{self._counter}"
        self.groups[gid] = {"name": name, "members": known}
        for m in known:
            self.parent[m] = gid
        return gid

    def expand(self, gid: str) -> None:
        """Undo the contraction of a group; its members go to the group around it."""
        group = self.groups.pop(gid)
        outer = self.parent.pop(gid, None)
        for m in group["members"]:
            if outer:
                self.parent[m] = outer
            else:
                self.parent.pop(m, None)
        if outer:
            members = self.groups[outer]["members"]
            self.groups[outer]["members"] = [x for x in members if x != gid] + group[
                "members"
            ]

    def top(self) -> list[str]:
        """The visible nodes and groups: those inside no group.

        Groups first: they are the overview.
        """
        return [i for i in [*self.groups, *self.graph.nodes] if i not in self.parent]

    def leaves(self, gid: str) -> list[str]:
        """The nodes inside a group, groups inside it opened."""
        out: list[str] = []
        for m in self.groups[gid]["members"]:
            out.extend(self.leaves(m) if m in self.groups else [m])
        return out

    def _visible(self, i: str) -> str:
        while i in self.parent:
            i = self.parent[i]
        return i

    def quotient_edges(self) -> list[tuple[str, str, str]]:
        """The edges between the visible nodes and groups.

        Loss-free: the members are in groups.
        """
        edges: list[tuple[str, str, str]] = []
        for e in self.graph.edges:
            a, b = self._visible(e["src"]), self._visible(e["dst"])
            if a != b and (a, b, e["kind"]) not in edges:
                edges.append((a, b, e["kind"]))
        return edges


def _spread(graph: Graph, sub: dict[str, str]) -> bool:
    """One pass: a node whose neighbours all name one sub-question joins it."""
    changed = False
    for node in graph.nodes.values():
        if node["id"] in sub or node["type"] in NOT_SUBTASK_BOUND:
            continue
        around = [sub[m] for m in graph.neighbours(node["id"]) if m in sub]
        if around and len(set(around)) == 1:
            sub[node["id"]] = around[0]
            changed = True
    return changed


def _subtask_of_nodes(graph: Graph) -> dict[str, str]:
    """The sub-question every node belongs to.

    Given by the node (a query, passage, claim, slot), else taken from its neighbours
    through the processes, repeated a few times.
    """
    sub = {
        n["id"]: str(n["attrs"]["subtask"])
        for n in graph.nodes.values()
        if n["attrs"].get("subtask") is not None and n["type"] != "subtask"
    }
    for _ in range(MAX_SUBTASK_PASSES):
        if not _spread(graph, sub):
            break
    return sub


def _contract_many(view: View, name: str, ids: Sequence[str]) -> None:
    """A group of the nodes, when there are at least two of them."""
    if len(ids) >= MIN_GROUP_MEMBERS:
        view.contract(name, ids)


def _contract_subtask(view: View, sub: str, ids: Sequence[str]) -> None:
    """The group of one sub-question: its goal and its nodes, not dropped sources."""
    graph = view.graph
    sid = f"subtask:{sub}"
    kept = [
        i
        for i in ids
        if graph.nodes[i]["type"] != "source" or graph.nodes[i]["status"] != "dropped"
    ]
    members = [*([sid] if sid in graph.nodes and sid not in ids else []), *kept]
    goal = graph.nodes.get(sid, {}).get("attrs", {}).get("goal")
    named = ": " + ev.excerpt(goal, GROUP_GOAL_CHARS) if goal else ""
    _contract_many(view, f"subtask {sub}{named}", members)


def default_view(graph: Graph) -> View:
    """One group per sub-question, and the groups of what belongs to none.

    A sub-question's group holds its goal, queries, sources, passages, claims, slots
    and the processes between them. The dropped sources are in one group, the sources
    and pages that several sub-questions share in one, the model calls in one, and the
    verdicts, checks and bookkeeping that belong to no sub-question in one; groups of at
    least two nodes.
    """
    view = View(graph)
    by_subtask: dict[str, list[str]] = {}
    for node_id, sub in _subtask_of_nodes(graph).items():
        by_subtask.setdefault(sub, []).append(node_id)
    for sub, ids in sorted(by_subtask.items()):
        _contract_subtask(view, sub, ids)
    free = view.parent
    _contract_many(
        view,
        "dropped sources",
        [
            n["id"]
            for n in graph.data("source")
            if n["status"] == "dropped" and n["id"] not in free
        ],
    )
    _contract_many(
        view,
        "sources and pages (used by several sub-questions)",
        [
            n["id"]
            for n in graph.data()
            if n["type"] in ("source", "page") and n["id"] not in free
        ],
    )
    _contract_many(
        view,
        "model calls",
        [n["id"] for n in graph.processes("model_call") if n["id"] not in free],
    )
    _contract_many(
        view,
        "verdicts, checks and bookkeeping",
        [
            n["id"]
            for n in graph.processes()
            if n["type"] not in CREATORS
            and n["type"] != "model_call"
            and n["id"] not in free
        ],
    )
    return view


_PROCESS_SAYINGS: Mapping[str, Callable[[Json, Json], str]] = MappingProxyType(
    {
        "claim_verified": lambda node, a: f" {a.get('verdict')} ({_judge_text(node)})",
        "model_call": lambda node, a: (
            f" {a.get('seconds') or 0.0:.1f}s"
            + ("" if a.get("valid", True) else " (invalid)")
        ),
        "budget_spent": lambda node, a: (
            f" {a.get('name')} {a.get('used')}/{a.get('limit')}"
        ),
        "check_run": lambda node, a: f" {a.get('name')}: {a.get('result')}",
        "router_decision": lambda node, a: f" {a.get('strategy')}",
    }
)


def _process_saying(graph: Graph, node: Json) -> str:
    """What a process line says: its verdict, its cost, or what it made or used."""
    saying = _PROCESS_SAYINGS.get(node["type"])
    if saying:
        return saying(node, node["attrs"])
    made = [
        e["dst"]
        for e in graph.edges
        if e["src"] == node["id"] and e["kind"] == "produced"
    ]
    if made:
        return " -> " + _describe(graph, graph.nodes[made[0]])
    used = [
        e["src"] for e in graph.edges if e["dst"] == node["id"] and e["kind"] == "used"
    ]
    if used:
        return " <- " + _describe(graph, graph.nodes[used[0]])
    return ""


def _line(graph: Graph, node: Json) -> str:
    if node["cls"] == PROCESS:
        what = _process_saying(graph, node)
        return f"- {node['type']} by {node['ID']}{ev.excerpt(what, LINE_WHAT_CHARS)}"
    return "- " + _describe(graph, node)


def _node_weight(graph: Graph, i: str) -> int:
    node = graph.nodes.get(i)
    if not node:
        return 0
    if node["type"] == "slot":
        return SLOT_OPEN_WEIGHT if node["status"] == "open" else 0
    if node["type"] == "claim":
        return CLAIM_WEIGHTS.get(graph.claim_status(i) or "", 0)
    unanchored = node["type"] == "passage" and node["status"] == "unanchored"
    return UNANCHORED_WEIGHT if unanchored else 0


def _weight(graph: Graph, ids: Sequence[str]) -> int:
    """How much a group needs attention.

    Open slots and conflicts count most, then unverified claims.
    """
    return sum(_node_weight(graph, i) for i in ids)


class _Render:
    """The state of `render`: which groups are expanded, and which only partly."""

    def __init__(self, view: View, limit: int) -> None:
        self.view = view
        self.graph = view.graph
        self.limit = limit
        self.expanded: list[str] = []
        self.partial: set[str] = set()

    def attention(self, i: str) -> bool:
        """Whether the node or group needs attention."""
        ids = self.view.leaves(i) if i in self.view.groups else [i]
        return _weight(self.graph, ids) > 0

    def _head(self, gid: str, pad: str) -> str:
        """The line of a group: its mark, its name, what is in it."""
        leaves = self.view.leaves(gid)
        kinds: dict[str, int] = {}
        for leaf in leaves:
            n = self.graph.nodes[leaf]
            if n["cls"] == DATA:
                kinds[n["type"]] = kinds.get(n["type"], 0) + 1
        counts = ", ".join(f"{c} {t}" for t, c in sorted(kinds.items()))
        mark = ("~" if gid in self.partial else "-") if gid in self.expanded else "+"
        name = self.view.groups[gid]["name"]
        head = f"{pad}[{mark}] {name}: {counts or f'{len(leaves)} nodes'}"
        open_n = sum(
            1
            for leaf in leaves
            if self.graph.nodes[leaf]["type"] == "slot"
            and self.graph.nodes[leaf]["status"] == "open"
        )
        return head + (f" ({open_n} open)" if open_n else "")

    def _hidden(self, member: str) -> int:
        """1 for each line the member would show, 0 for a creator process."""
        node = self.graph.nodes.get(member)
        shown = node is not None and not (
            node["cls"] == PROCESS and node["type"] in CREATORS
        )
        return int(shown) + int(member in self.view.groups)

    def _group_lines(self, gid: str, depth: int) -> list[str]:
        pad = "  " * depth
        head = self._head(gid, pad)
        if gid not in self.expanded:
            return [head]
        body: list[str] = []
        hidden = 0
        for m in self.view.groups[gid]["members"]:
            if gid in self.partial and not self.attention(m):
                hidden += self._hidden(m)
                continue
            body.extend(self.lines_of(m, depth + 1))
        if hidden:
            body.append(f"{pad}  … {hidden} more")
        return [head, *body]

    def lines_of(self, i: str, depth: int) -> list[str]:
        """The lines of a group (and what it shows) or of a node."""
        if i in self.view.groups:
            return self._group_lines(i, depth)
        node = self.graph.nodes[i]
        if node["cls"] == PROCESS and node["type"] in CREATORS:
            return []
        return ["  " * depth + _line(self.graph, node)]

    def text(self) -> str:
        """The view as it stands."""
        out: list[str] = []
        if self.graph.meta.get("question"):
            out.append("Question: " + self.graph.meta["question"])
        for i in self.view.top():
            if i != "question":
                out.extend(self.lines_of(i, 0))
        return "\n".join(out)

    def _collapsed(self) -> list[str]:
        return [
            g
            for g in self.view.groups
            if g not in self.expanded and _visible_group(self.view, g, self.expanded)
        ]

    def expand_focus(self, focus: str | None) -> None:
        """The group of the focus first: its id, or its name."""
        if not focus:
            return
        groups = self.view.groups
        target = (
            focus
            if focus in groups
            else next(
                (
                    g
                    for g, v in groups.items()
                    if v["name"] == focus or v["name"].startswith(focus + ":")
                ),
                None,
            )
        )
        if target:
            self.expanded.append(target)

    def expand_by_need(self) -> None:
        """The group that needs attention most, again and again, while the text fits."""
        while True:
            candidates = sorted(
                self._collapsed(),
                key=lambda g: (-_weight(self.graph, self.view.leaves(g)), g),
            )
            if not candidates:
                return
            best = candidates[0]
            # strictly best first: a less important group never takes the room of the
            # most important one
            self.expanded.append(best)
            if len(self.text()) > self.limit:
                # it does not fit as a whole: show only what needs attention in it,
                # and how many more there are
                self.partial.add(best)
                if len(self.text()) > self.limit or not any(
                    self.attention(m) for m in self.view.groups[best]["members"]
                ):
                    self.expanded.pop()
                    self.partial.discard(best)
                    return

    def finish(self) -> str:
        """The text within the limit: shrunk from the last expanded group, then cut."""
        result = self.text()
        # the focus alone may be too big: shrink from the last expanded
        while len(result) > self.limit and self.expanded:
            self.partial.discard(self.expanded.pop())
            result = self.text()
        if (
            len(result) > self.limit
        ):  # even the collapsed view is too big: cut it and say so
            result = self._cut(result)
        return result

    def _cut(self, result: str) -> str:
        kept: list[str] = []
        total = 0
        lines = result.split("\n")
        for line in lines:
            if total + len(line) + 1 > max(self.limit - CUT_MARGIN_CHARS, 0):
                break
            kept.append(line)
            total += len(line) + 1
        cut = "\n".join([*kept, f"… ({len(lines) - len(kept)} more lines)"])
        return cut[: self.limit]


def render(
    view: View, budget_tokens: int = DEFAULT_BUDGET_TOKENS, focus: str | None = None
) -> tuple[str, list[str]]:
    """The view as text within about budget_tokens (4 characters a token).

    The groups that need attention most are expanded first (PG16, CG3); focus: a group
    id, or the name of a group, that is expanded first. A group that does not fit as a
    whole is shown partly ([~]: only the members that need attention and the number of
    the others). Returns (text, expanded group ids, partly expanded ones included).
    """
    state = _Render(view, budget_tokens * CHARS_PER_TOKEN)
    state.expand_focus(focus)
    state.expand_by_need()
    result = state.finish()
    return result, list(state.expanded)


def _visible_group(view: View, gid: str, expanded: Sequence[str]) -> bool:
    """A group can be expanded on the top level or inside an expanded group."""
    parent = view.parent.get(gid)
    return parent is None or parent in expanded


# --- comparing two runs, and text exports (13d step 5) ---


def _comparable(graph: Graph) -> dict[str, Json]:
    """What two runs of the same task should have in common.

    The data nodes by id (plan nodes by their content, their ids hold an event number),
    without clock and event numbers.
    """
    out: dict[str, Json] = {}
    for node in graph.data():
        attrs = node["attrs"]
        if node["type"] == "plan":
            key = f"plan:{attrs.get('origin')}:{attrs.get('steps')}"
        else:
            key = node["id"]
        status = (
            graph.claim_status(node["id"])
            if node["type"] == "claim"
            else node["status"]
        )
        out[key] = {
            "type": node["type"],
            "status": status,
            **{k: attrs.get(k) for k in COMPARED_FIELDS if attrs.get(k) is not None},
        }
    return out


def _process_counts(graph: Graph) -> dict[str, int]:
    counts: dict[str, int] = {}
    for p in graph.processes():
        counts[p["type"]] = counts.get(p["type"], 0) + 1
    return counts


def _field_differences(key: str, left: Json, right: Json) -> list[str]:
    return [
        f"{left['type']} {key}: {field} was {left.get(field)!r}, "
        f"is {right.get(field)!r}"
        for field in sorted(set(left) | set(right))
        if left.get(field) != right.get(field)
    ]


def _node_differences(left: Mapping[str, Json], right: Mapping[str, Json]) -> list[str]:
    out = [
        f"only in the first run: {left[key]['type']} {key}"
        for key in sorted(set(left) - set(right))
    ]
    out += [
        f"only in the second run: {right[key]['type']} {key}"
        for key in sorted(set(right) - set(left))
    ]
    for key in sorted(set(left) & set(right)):
        out += _field_differences(key, left[key], right[key])
    return out


def _judged_by(graph: Graph, kind: str) -> set[tuple[Any, Any, Any]]:
    return {
        (p, c, j.get("actor") if j else None) for p, c, _, j, _ in graph.relations(kind)
    }


def _relation_differences(a: Graph, b: Graph) -> list[str]:
    out: list[str] = []
    for kind in RELATION_VERDICTS:
        ra, rb = _judged_by(a, kind), _judged_by(b, kind)
        out += [
            f"{kind} only in the first run: {i[0]} -> {i[1]} (judge {i[2]})"
            for i in sorted(ra - rb, key=str)
        ]
        out += [
            f"{kind} only in the second run: {i[0]} -> {i[1]} (judge {i[2]})"
            for i in sorted(rb - ra, key=str)
        ]
    return out


def _process_differences(a: Graph, b: Graph) -> list[str]:
    pa, pb = _process_counts(a), _process_counts(b)
    return [
        f"process kinds: {pa.get(kind, 0)} x {kind} in the first run, "
        f"{pb.get(kind, 0)} in the second"
        for kind in sorted(set(pa) | set(pb))
        if pa.get(kind, 0) != pb.get(kind, 0)
    ]


def diff(a: Graph, b: Graph) -> list[str]:
    """The differences between the graphs of two runs, as readable lines.

    Empty: the same. Compared: the data nodes with their status and main fields, the
    relations (who supports what, judged by whom), the number of processes by kind, how
    the run ended. Not compared: seconds, event numbers, run ids.
    """
    out = _node_differences(_comparable(a), _comparable(b))
    out += _relation_differences(a, b)
    out += _process_differences(a, b)
    stop_a: Json = a.meta.get("stop") or {}
    stop_b: Json = b.meta.get("stop") or {}
    ended_a, ended_b = stop_a.get("reason"), stop_b.get("reason")
    if ended_a != ended_b:
        out.append(f"the run ended differently: {ended_a} against {ended_b}")
    return out


def _label(view: View, i: str) -> str:
    if i in view.groups:
        name = ev.excerpt(view.groups[i]["name"], LABEL_CHARS)
        return ("[+] " + name).replace('"', "'")
    node = view.graph.nodes.get(i)
    if not node:
        return str(i)
    if node["cls"] == DATA:
        shown = _describe(view.graph, node)
    else:
        shown = f"{node['type']} by {node['ID']}"
    return ev.excerpt(shown, LABEL_CHARS).replace('"', "'")


def _is_process(view: View, i: str) -> bool:
    return view.graph.nodes.get(i, {}).get("cls") == PROCESS


def _export_ids(view: View) -> tuple[list[str], list[tuple[str, str, str]]]:
    ids: list[str] = []
    edges = view.quotient_edges()
    for edge in edges:
        ids += [end for end in edge[:2] if end not in ids]
    ids += [i for i in view.top() if i not in ids]
    return ids, edges


def to_dot(view: View) -> str:
    """Graphviz source of the view.

    Groups are boxes, data nodes ellipses, process instances diamonds.
    """
    ids, edges = _export_ids(view)
    lines = ["digraph run {", "  rankdir=LR;", "  node [fontsize=10];"]
    for n, i in enumerate(ids):
        if i in view.groups:
            shape = "box"
        else:
            shape = "diamond" if _is_process(view, i) else "ellipse"
        lines.append(f'  n{n} [label="{_label(view, i)}", shape={shape}];')
    index = {i: n for n, i in enumerate(ids)}
    for a, b, kind in edges:
        lines.append(f'  n{index[a]} -> n{index[b]} [label="{kind}"];')
    return "\n".join([*lines, "}"])


def to_mermaid(view: View) -> str:
    """Mermaid flowchart source of the view."""
    ids, edges = _export_ids(view)
    lines = ["flowchart LR"]
    for n, i in enumerate(ids):
        label = _label(view, i).replace("(", "[").replace(")", "]")
        if i in view.groups:
            lines.append(f'  n{n}["{label}"]')
        elif _is_process(view, i):
            lines.append(f'  n{n}{{"{label}"}}')
        else:
            lines.append(f'  n{n}(["{label}"])')
    index = {i: n for n, i in enumerate(ids)}
    for a, b, kind in edges:
        lines.append(f"  n{index[a]} -->|{kind}| n{index[b]}")
    return "\n".join(lines)
