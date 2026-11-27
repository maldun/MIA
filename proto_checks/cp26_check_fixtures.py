"""PROTOTYPE round 06: a context graph with categories, relations and budget in its header, shared by cp26 to cp29 (importing a check would run it)."""
import copy

CATEGORIES = [
    {"id": "claim", "name": "claim", "fields": [{"name": "text", "label": "the claim", "input": "text", "required": True},
                                                {"name": "confidence", "label": "how sure (0 to 1)", "input": "number", "above": 0}]},
    {"id": "source", "name": "source", "fields": [{"name": "ref", "label": "where it is", "input": "text", "required": True},
                                                  {"name": "medium", "label": "medium", "input": "choice", "options": ["book", "web", "note"], "required": True}]},
    {"id": "topic", "name": "topic", "fields": [{"name": "title", "label": "title", "input": "text", "required": True}]},
]
RELATIONS = [{"name": "supports", "from": ["source"], "to": ["claim"]},
             {"name": "about", "from": ["claim"], "to": ["topic"]}]


def lookup(gid="ctx.lookup"):
    """the context graph of the lookup skill in small: two claims, a source, a topic; every item with its source note"""
    return {"id": gid, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "what the lookup skill reads",
            "categories": copy.deepcopy(CATEGORIES), "relations": copy.deepcopy(RELATIONS), "budget": 800,
            "nodes": [{"id": "c.boil", "data": {"type": "claim", "text": "water boils at 100 C at sea level", "confidence": 0.9, "source": "owner, 2026-11-28"}},
                      {"id": "c.freeze", "data": {"type": "claim", "text": "water freezes at 0 C", "source": "owner, 2026-11-28"}},
                      {"id": "s.book", "data": {"type": "source", "ref": "Physics for all, p. 12", "medium": "book", "source": "owner's shelf"}},
                      {"id": "t.water", "data": {"type": "topic", "title": "water", "source": "owner"}}],
            "edges": [{"id": "e1", "from": "s.book", "to": "c.boil", "data": {"relation": "supports", "source": "owner"}},
                      {"id": "e2", "from": "c.boil", "to": "t.water", "data": {"relation": "about", "source": "owner"}},
                      {"id": "e3", "from": "c.freeze", "to": "t.water", "data": {"relation": "about", "source": "owner"}}]}


def other(gid="ctx.other"):
    """a second context graph with its own categories: one shared definition (topic), one of its own (person), one relation"""
    return {"id": gid, "kind": "context", "context_graph_id": "", "testbench_id": "", "description": "a second graph to copy from",
            "categories": [copy.deepcopy(CATEGORIES[2]),
                           {"id": "person", "name": "person", "fields": [{"name": "name", "label": "name", "input": "text", "required": True}]}],
            "relations": [{"name": "knows_about", "from": ["person"], "to": ["topic"]}],
            "nodes": [{"id": "p.ada", "data": {"type": "person", "name": "Ada", "source": "owner"}},
                      {"id": "t.math", "data": {"type": "topic", "title": "mathematics", "source": "owner"}}],
            "edges": [{"id": "e1", "from": "p.ada", "to": "t.math", "data": {"relation": "knows_about", "source": "owner"}}]}
