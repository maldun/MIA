// Playing a record back (part playback, G-V4.REPLAY, page-interface-note.md section 1). Pure: the page and the contract runner call the same
// functions. An entry plays as `apply_change` of graph_api_v2.py plays it, `change_header` as A-213 (REQ-GA-108, 128); the graph given is
// never changed. T-02 plays the entries of a span; the jumps of a span (before the record, restore, mismatch, differs) come with T-03.

/** the header fields a `change_header` may name, per kind of graph (graph_api_v2.py KIND_HEADER_FIELDS) */
const HEADER_FIELDS = { context: ['categories', 'relations', 'budget'] };

const clone = (x) => structuredClone(x);
/** a JSON value with the keys of every object sorted: two values are equal as Python's == finds them when these strings are equal */
const sortedKeys = (v) => (Array.isArray(v) ? v.map(sortedKeys)
  : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortedKeys(v[k])])) : v);
const sameValue = (a, b) => JSON.stringify(sortedKeys(a ?? null)) === JSON.stringify(sortedKeys(b ?? null));
const dataOf = (item) => (item.data && Object.keys(item.data).length ? item.data : {});
const linkOf = (e) => ({ from: e.from, to: e.to, data: dataOf(e) });

/** the description and the header fields of the graph's kind (`header_of`) */
export function headerOf(graph) {
  const out = { description: graph.description ?? null };
  for (const f of HEADER_FIELDS[graph.kind ?? 'workflow'] ?? []) out[f] = graph[f] ?? null;
  return out;
}

/** what a save compares (`content`): header, steps and connections, in any order */
export function contentOf(graph) {
  const byId = (a, b) => (String(a.id) < String(b.id) ? -1 : 1);
  return JSON.stringify(sortedKeys({ ...headerOf(graph), nodes: graph.nodes.map((n) => ({ id: n.id, data: dataOf(n) })).sort(byId),
    edges: graph.edges.map((e) => ({ id: e.id, ...linkOf(e) })).sort(byId) }));
}

/** what an entry's `before` must be: the step's data or the connection's ends and data, none for an addition */
function valueBefore(op, target, graph) {
  const node = graph.nodes.find((n) => n.id === target);
  const edge = graph.edges.find((e) => e.id === target);
  if ((op === 'remove_step' || op === 'change_step') && node) return dataOf(node);
  if ((op === 'remove_connection' || op === 'change_connection') && edge) return linkOf(edge);
  return null;
}

/** the graph after one entry; throws an Error naming the entry when it does not fit, its `before` included (REQ-GA-108) */
export function applyEntry(graph, entry) {
  const { op, target } = entry;
  const g = clone(graph);
  if (op === 'change_header') {
    const stored = headerOf(graph);
    if (!Object.hasOwn(stored, target) || !sameValue(entry.before, stored[target])) throw new Error(`change_header ${target} does not fit`);
    g[target] = clone(entry.after ?? null);
    return g;
  }
  if (!sameValue(entry.before, valueBefore(op, target, graph))) throw new Error(`${op} ${target}: before is not the stored value`);
  const hasNode = g.nodes.some((n) => n.id === target);
  const hasEdge = g.edges.some((e) => e.id === target);
  const link = () => ({ id: target, ...linkOf(entry.after ?? {}) });
  if (op === 'add_step' && !hasNode) g.nodes.push({ id: target, data: clone(entry.after) });
  else if (op === 'remove_step' && hasNode) {
    g.nodes = g.nodes.filter((n) => n.id !== target);
    g.edges = g.edges.filter((e) => e.from !== target && e.to !== target);
  } else if (op === 'change_step' && hasNode) g.nodes = g.nodes.map((n) => (n.id === target ? { id: target, data: clone(entry.after) } : n));
  else if (op === 'add_connection' && !hasEdge) g.edges.push(clone(link()));
  else if (op === 'remove_connection' && hasEdge) g.edges = g.edges.filter((e) => e.id !== target);
  else if (op === 'change_connection' && hasEdge) g.edges = g.edges.map((e) => (e.id === target ? clone(link()) : e));
  else throw new Error(`${op} ${target} does not fit`);
  return g;
}

/** the steps of a span: `records` route 7's items, `contents[v]` route 4's graph of version v. Each step `{kind, version, n, op, target, jump,
 *  graph}` with the played graph after it; each boundary `{version, identical}` for a version of the span with a record (REQ-GA-097, 098) */
export function playSpan({ records, contents, from, to }) {
  const steps = [];
  const boundaries = [];
  let graph = clone(contents[from]);
  for (const record of records.filter((r) => r.version > from && r.version <= to).sort((a, b) => a.version - b.version)) {
    for (const e of [...record.entries].sort((a, b) => a.n - b.n)) {
      try {
        graph = applyEntry(graph, e);
      } catch {
        return { steps, boundaries };      // the named jump of an entry that does not fit is T-03's (REQ-GA-106, 109)
      }
      steps.push({ kind: 'entry', version: record.version, n: e.n, op: e.op, target: e.target, jump: null, entry: e, graph });
    }
    if (contents[record.version]) boundaries.push({ version: record.version, identical: contentOf(graph) === contentOf(contents[record.version]) });
  }
  return { steps, boundaries };
}
