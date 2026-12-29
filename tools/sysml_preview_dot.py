#!/usr/bin/env python3
"""Draw one package of a SysML v2 text model as a Graphviz graph: part usages as nested clusters, every
`interface <name> : <Link> connect a.p to b.q;` as an edge between the leaf parts the two ports resolve to
(following `bind port = child.port;` down the tree), labelled IF-nnn when the name is if<nnn>[a-z]. Comments
starting HIDDEN or GAP inside a part def become notes (red for HIDDEN). The root part def's boundary
ports (`bind port = child.port;`) are drawn as grey dashed boxes "outside: <port>" with a dashed edge to their part. Made for the KOKORO architecture preview
(D-970); the parser is regex and brace matching, not a SysML parser: the model must parse with tools/check_sysml.sh first.

  python3 -I tools/sysml_preview_dot.py MODEL.sysml PACKAGE ROOT_PART_DEF OUT.dot
  dot -Tsvg OUT.dot -o OUT.svg

Example (regenerates the diagrams of specs/mia/goals/G-V4.KOKORO/diagrams/):
  d=specs/mia/goals/G-V4.KOKORO
  python3 -I tools/sysml_preview_dot.py $d/architecture-preview.sysml KOKORO_Preview_Today N0_MIA $d/diagrams/today.dot
  python3 -I tools/sysml_preview_dot.py $d/architecture-preview.sysml KOKORO_Preview_Cut N0_MIA_Cut $d/diagrams/cut.dot
  for n in today cut; do dot -Tsvg $d/diagrams/$n.dot -o $d/diagrams/$n.svg; dot -Tpng -Gdpi=110 $d/diagrams/$n.dot -o $d/diagrams/$n.png; done
"""
import re, sys
src, pkg, root_def, out = sys.argv[1:5]
text = open(src).read()
start = text.index("package %s" % pkg); nxt = text.find("\npackage ", start + 1)
body = text[start: nxt if nxt > 0 else len(text)]
defs = {}
for m in re.finditer(r"part def (\w+)\s*\{", body):
    i, depth = m.end(), 1
    while depth:
        depth += {"{": 1, "}": -1}.get(body[i], 0); i += 1
    defs[m.group(1)] = body[m.end(): i - 1]
def children(d): return re.findall(r"part (\w+) : (\w+);", defs.get(d, ""))
def binds(d): return dict(re.findall(r"bind (\w+) = (\w+\.\w+);", defs.get(d, "")))
def conns(d): return re.findall(r"interface (\w+) : (\w+) connect (\w+)\.(\w+) to (\w+)\.(\w+);", defs.get(d, ""))
def notes(d): return re.findall(r"//\s*((?:HIDDEN|GAP)[^\n]*)", defs.get(d, ""))
def resolve(path, d, port):
    b = binds(d)
    if port in b:
        child, cport = b[port].split(".")
        cdef = dict(children(d))[child]
        return resolve(path + "." + child, cdef, cport)
    return path
label = lambda name: re.sub(r"^N(\d)_(\d)_(\d)_", r"N-\1.\2.\3 ", re.sub(r"^N(\d)_(\d)_", r"N-\1.\2 ", re.sub(r"^N(\d)_", r"N-\1 ", name))).replace("_", " ")
lines = ['digraph G { rankdir=LR; compound=true; fontname="Helvetica"; node [shape=box style="rounded,filled" fillcolor="#eef3fb" fontname="Helvetica" fontsize=11]; edge [fontname="Helvetica" fontsize=9];']
edges = []
def walk(path, d, depth):
    kids = children(d)
    nid = path.replace(".", "__")
    n = notes(d)
    if not kids:
        extra = ("\\n" + "\\n".join(x[:70] for x in n)) if n else ""
        color = "#fde8e8" if any(x.startswith("HIDDEN") for x in n) else ("#fff4d6" if n else "#eef3fb")
        lines.append('%s [label="%s%s" fillcolor="%s"];' % (nid, label(d), extra, color))
    else:
        lines.append('subgraph cluster_%s { label="%s"; style="rounded"; color="#8899aa"; fontsize=12;' % (nid, label(d)))
        for c, cd in kids: walk(path + "." + c, cd, depth + 1)
        if n:
            lines.append('%s_note [shape=note fillcolor="#fde8e8" label="%s"];' % (nid, "\\n".join(x[:80] for x in n)))
        lines.append("}")
    for name, link, a, ap, b, bp in conns(d):
        kd = dict(kids)
        src_ = resolve(path + "." + a, kd[a], ap); dst = resolve(path + "." + b, kd[b], bp)
        edges.append('%s -> %s [label="%s"];' % (src_.replace(".", "__"), dst.replace(".", "__"), re.sub(r"^if(\d+)[a-z]?$", r"IF-\1", name)))
walk("root", root_def, 0)
# the root's boundary ports are the providers outside the system: one box each, an edge to the part the port resolves to
for port, target in binds(root_def).items():
    child, cport = target.split(".")
    leaf = resolve("root." + child, dict(children(root_def))[child], cport)
    lines.append('ext_%s [label="outside: %s" shape=box style="filled,dashed" fillcolor="#f2f2f2"];' % (port, port))
    edges.append('ext_%s -> %s [style=dashed];' % (port, leaf.replace(".", "__")))
lines += edges + ["}"]
open(out, "w").write("\n".join(lines))
