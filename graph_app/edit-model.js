// The editor's working copy and the entries of its changes (N-5, G-V4.EDIT, page-interface-note.md section 1). Pure: every function takes a
// graph and returns a new one with the entries of IF-104 v2 (`{op, target, before, after, reason}`, without `n`: the backend numbers them);
// the graph handed in is never touched. The editor knows no kind of graph: types, start contents and fields come from the profile of the kinds
// answer (HR-001). Round 05's module (prototype/g-v4 4e9b9777), rewritten test-first.

const copy = (x) => structuredClone(x);
const entry = (op, target, before, after) => ({ op, target, before, after, reason: null });
const link = (e) => ({ from: e.from, to: e.to, data: copy(e.data ?? {}) });
/** JSON text with the keys of every object sorted, so that the same content in another key order compares equal */
const canonical = (x) => JSON.stringify(x, (_, v) => (v && typeof v === 'object' && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, v[k]])) : v));
const same = (a, b) => canonical(a) === canonical(b);

/** the kind of a read graph: IF-104 v2 leaves `kind` out for a workflow graph */
export const kindOf = (graph) => graph?.kind ?? 'workflow';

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

const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);
const empty = (v) => v === undefined || v === null || v === '';
const labelOf = (field) => field.label ?? field.name;

/** the reason a value does not fit its field's checks of the profile (REQ-GA-074), or null; the field's `message` when it gives one */
function misfit(field, value) {
  const reason = (text) => field.message ?? text;
  if (empty(value)) return field.required ? reason(`${labelOf(field)} is needed.`) : null;
  if (field.object && !isObject(value)) return `${labelOf(field)} must be a JSON object.`;
  if (field.above !== undefined && !(value > field.above)) return `${labelOf(field)} must be above ${field.above}.`;
  if (field.whole && !Number.isInteger(value)) return `${labelOf(field)} must be a whole number.`;
  return null;
}

/** {data} with the typed text taken at the field's path (empty text removes the key), or {error} naming why it is refused (REQ-GA-074) */
export function fieldValue(field, data, text) {
  let value;
  if (text.trim() === '') value = undefined;
  else if (field.input === 'json') {
    try { value = JSON.parse(text); } catch { return { error: 'This is not JSON.' }; }
  } else if (field.input === 'number') {
    value = Number(text.trim());
    if (!Number.isFinite(value)) return { error: 'This is not a number.' };
  } else value = text;
  const error = misfit(field, field.input === 'text' && typeof value === 'string' && value.trim() === '' ? undefined : value);
  if (error) return { error };
  const next = copy(data);
  setPath(next, field.name, value);
  return { data: next };
}

/** the message of a `need_one_of` group of the step type that holds `typed` and of which `data` has no field, or null (REQ-GA-074) */
export function groupProblem(nodeType, data, typed) {
  const group = (nodeType?.need_one_of ?? []).find((g) => g.fields.includes(typed) && g.fields.every((name) => empty(getPath(data, name))));
  if (!group) return null;
  return group.message ?? `One of ${group.fields.join(', ')} is needed.`;
}

/** the content without the paths its fields name; an object left empty by that goes too (REQ-GA-073) */
export function otherFields(fields, data) {
  const rest = copy(data ?? {});
  for (const { name } of fields) {
    const keys = name.split('.');
    const parents = [rest];
    for (const k of keys.slice(0, -1)) parents.push(isObject(parents.at(-1)?.[k]) ? parents.at(-1)[k] : undefined);
    if (!parents.at(-1) || !(keys.at(-1) in parents.at(-1))) continue;
    delete parents.at(-1)[keys.at(-1)];
    for (let i = keys.length - 1; i > 0; i -= 1) if (Object.keys(parents[i]).length === 0) delete parents[i - 1][keys[i - 1]];
  }
  return rest;
}

/** {data}: the typed other-fields text with the values of the form's fields kept at their paths, or {error} (REQ-GA-073, 074) */
export function withOtherFields(fields, data, text) {
  let typed;
  try { typed = JSON.parse(text); } catch { return { error: 'This is not JSON.' }; }
  if (!isObject(typed)) return { error: 'The other fields must be a JSON object.' };
  for (const { name } of fields) {
    const value = getPath(data ?? {}, name);
    if (value !== undefined) setPath(typed, name, copy(value));
  }
  return { data: typed };
}

/** the options of a choice as {value, text}: its fixed `options`, or the entries of its `list` answer matching every key of its `filter`
 *  as "<id> (<trust>, <lifecycle>)" after an empty one (REQ-GA-075); a stored value outside them stays choosable */
export function choiceOptions(field, lists, current) {
  const options = field.list
    ? [{ value: '', text: '' }, ...(lists?.[field.list] ?? [])
      .filter((entry) => Object.entries(field.filter ?? {}).every(([k, v]) => entry[k] === v))
      .map((entry) => ({ value: entry.id, text: `${entry.id} (${entry.trust}, ${entry.lifecycle})` }))]
    : (field.options ?? ['']).map((o) => ({ value: o, text: o }));
  if (!options.some((o) => o.value === current)) options.push({ value: current, text: current });
  return options;
}
