// The editor's working copy and the entries of its changes (N-5, G-V4.EDIT, page-interface-note.md section 1). Pure: every function takes a
// graph and returns a new one with the entries of IF-104 v2 (`{op, target, before, after, reason}`, without `n`: the backend numbers them);
// the graph handed in is never touched. The editor knows no kind of graph: types, start contents and fields come from the profile of the kinds
// answer (HR-001). Round 05's module (prototype/g-v4 4e9b9777), rewritten test-first.

const copy = (x) => structuredClone(x);
const entry = (op, target, before, after) => ({ op, target, before, after, reason: null });
const link = (e) => ({ from: e.from, to: e.to, data: copy(e.data ?? {}) });
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

/** {editable, reason, profile} of a kind in the kinds answer (route 12); a graph without kind is a workflow graph */
export function profileOf(kindsAnswer, kind) {
  const profile = kindsAnswer?.kinds?.[kind ?? 'workflow'];
  if (!profile) return { editable: false, reason: kindsAnswer?.unknown_reason ?? null, profile: null };
  return profile.editable ? { editable: true, reason: null, profile } : { editable: false, reason: profile.reason ?? null, profile: null };
}

/** the working copy of a read graph: its description, steps and connections, as a copy (REQ-GA-056) */
export const workingCopy = (graph) => ({ description: graph.description ?? null, nodes: copy(graph.nodes), edges: copy(graph.edges) });

/** the first `<prefix><n>` (n from 1) that no step or connection uses */
function freeId(graph, prefix) {
  const used = new Set([...graph.nodes, ...graph.edges].map((x) => x.id));
  let n = 1;
  while (used.has(`${prefix}${n}`)) n += 1;
  return `${prefix}${n}`;
}

/** {graph, entries, id}: a new step of a profile type with the type's start content and a free ID (REQ-GA-057); null for a type not in the profile */
export function addStep(graph, type, profile) {
  const nodeType = profile?.node_types?.find((t) => t.type === type);
  if (!nodeType) return null;
  const id = freeId(graph, `${type}.`);
  const next = copy(graph);
  next.nodes.push({ id, data: copy(nodeType.start ?? { type }) });
  return { graph: next, entries: [entry('add_step', id, null, copy(nodeType.start ?? { type }))], id };
}

/** {graph, entries}: the graph without the step and every connection that ends at it, the connections' entries first (REQ-GA-058) */
export function removeStep(graph, id) {
  const step = graph.nodes.find((n) => n.id === id);
  if (!step) return null;
  const touching = graph.edges.filter((e) => e.from === id || e.to === id);
  const next = copy(graph);
  next.nodes = next.nodes.filter((n) => n.id !== id);
  next.edges = next.edges.filter((e) => e.from !== id && e.to !== id);
  return { graph: next, entries: [...touching.map((e) => entry('remove_connection', e.id, link(e), null)), entry('remove_step', id, copy(step.data ?? {}), null)] };
}

/** {graph, entries}: the graph without the connection; its steps stay (REQ-GA-058) */
export function removeConnection(graph, id) {
  const edge = graph.edges.find((e) => e.id === id);
  if (!edge) return null;
  const next = copy(graph);
  next.edges = next.edges.filter((e) => e.id !== id);
  return { graph: next, entries: [entry('remove_connection', id, link(edge), null)] };
}

/** {graph, entries, id}: a new connection with a free ID; of `fields` only the filled ones go into its data (REQ-GA-059, 060) */
export function addConnection(graph, from, to, fields = {}) {
  const id = freeId(graph, 'e');
  const data = Object.fromEntries(Object.entries(fields).filter(([, v]) => v !== '' && v !== null && v !== undefined));
  const next = copy(graph);
  next.edges.push({ id, from, to, data });
  return { graph: next, entries: [entry('add_connection', id, null, link({ from, to, data }))], id };
}

/** {graph, entries}: new content of a step (`what` 'step') or new data of a connection ('connection'); null when nothing changes */
export function changeData(graph, what, id, data) {
  const list = what === 'step' ? 'nodes' : 'edges';
  const item = graph[list].find((x) => x.id === id);
  if (!item || same(item.data ?? {}, data)) return null;
  const next = copy(graph);
  next[list].find((x) => x.id === id).data = copy(data);
  if (what === 'step') return { graph: next, entries: [entry('change_step', id, copy(item.data ?? {}), copy(data))] };
  return { graph: next, entries: [entry('change_connection', id, link(item), link({ ...item, data }))] };
}

const getPath = (obj, path) => path.split('.').reduce((o, k) => (o === null || typeof o !== 'object' ? undefined : o[k]), obj);
function setPath(obj, path, value) {
  const keys = path.split('.');
  let o = obj;
  for (const k of keys.slice(0, -1)) {
    if (o[k] === null || typeof o[k] !== 'object') o[k] = {};
    o = o[k];
  }
  if (value === undefined) delete o[keys.at(-1)];
  else o[keys.at(-1)] = value;
}

/** the text a field of the profile shows for the content `data` (a field's `name` is a path into it, ASM-10) */
export function fieldText(field, data) {
  const value = getPath(data, field.name);
  if (value === undefined || value === null) return '';
  return field.input === 'json' ? JSON.stringify(value) : String(value);
}

/** {data} with the typed text taken at the field's path (empty text removes the key), or {error} naming why it is refused */
export function fieldValue(field, data, text) {
  let value;
  if (text.trim() === '') value = undefined;
  else if (field.input === 'json') {
    try { value = JSON.parse(text); } catch { return { error: 'This is not JSON.' }; }
  } else if (field.input === 'number') {
    value = Number(text.trim());
    if (!Number.isFinite(value)) return { error: 'This is not a number.' };
  } else value = text;
  const next = copy(data);
  setPath(next, field.name, value);
  return { data: next };
}
