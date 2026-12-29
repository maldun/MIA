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

/** the header fields a profile with `types_from: "header"` edits in the working copy (REQ-GA-049, REQ-API-068) */
const HEADER = ['categories', 'relations', 'budget'];
const fromHeader = (profile) => profile?.types_from === 'header';

/** the working copy of a read graph: its description, steps and connections, as a copy (REQ-GA-056); for a profile whose types come from the
 *  header also the header fields the graph has (REQ-GA-049) */
export function workingCopy(graph, profile) {
  const working = { description: graph.description ?? null, nodes: copy(graph.nodes), edges: copy(graph.edges) };
  if (fromHeader(profile)) for (const k of HEADER) if (k in graph) working[k] = copy(graph[k]);
  return working;
}

const list = (x) => (Array.isArray(x) ? x : []);
const isEntry = (x) => x !== null && typeof x === 'object' && !Array.isArray(x);
/** a text field of a graph whose types come from the header is multi-line (D-659) */
const lines = (fields) => list(fields).map((f) => (f?.input === 'text' ? { ...f, multiline: true } : f));

/** the profile for the working copy: for `types_from: "header"` the step types are the header's categories in header order, each with its
 *  category's fields, then the profile's `node_fields` (REQ-GA-046, 047); any other profile is returned as it is */
export function profileFor(profile, working) {
  if (!fromHeader(profile)) return profile;
  const node_types = list(working?.categories).filter((c) => isEntry(c) && typeof c.id === 'string').map((c) => ({
    type: c.id, name: c.name || c.id, start: { type: c.id }, fields: lines([...list(c.fields), ...list(profile.node_fields)]),
    ...(c.need_one_of ? { need_one_of: c.need_one_of } : {}) }));
  return { ...profile, node_types, connection_fields: lines(profile.connection_fields) };
}

/** the names of the relations whose `from` lists the first step's category and whose `to` the second's (REQ-GA-048) */
export function relationsBetween(working, from, to) {
  const category = (id) => working.nodes.find((n) => n.id === id)?.data?.type;
  const [a, b] = [category(from), category(to)];
  if (a === undefined || b === undefined) return [];
  return list(working.relations).filter((r) => isEntry(r) && list(r.from).includes(a) && list(r.to).includes(b)).map((r) => r.name);
}

/** the connection fields for the ends `from`, `to`: a choice of the list "relations" offers the relations those ends allow (REQ-GA-048) */
export function connectionFields(profile, working, from, to) {
  return list(profile.connection_fields).map((field) => {
    if (field.list !== 'relations') return field;
    const { list: _, ...choice } = field;
    return { ...choice, options: ['', ...relationsBetween(working, from, to)] };
  });
}

const headerOf = (working) => Object.fromEntries(HEADER.filter((k) => k in working).map((k) => [k, working[k]]));

/** the header fields the working copy has, as JSON text (REQ-GA-049) */
export const headerText = (working) => JSON.stringify(headerOf(working), null, 2);

/** {graph, entries}: the working copy with the header fields of `header` (a field left out is removed), one `change_header` per changed field */
function withHeader(working, header) {
  const next = copy(working);
  const entries = [];
  for (const k of HEADER) {
    if (same(working[k] ?? null, header[k] ?? null)) continue;
    entries.push(entry('change_header', k, copy(working[k] ?? null), copy(header[k] ?? null)));
    if (k in header) next[k] = copy(header[k]);
    else delete next[k];
  }
  return { graph: next, entries };
}

/** {graph, entries} for typed header text, null when it changes nothing, or {error} when it is not a JSON object of the header fields
 *  (REQ-GA-049, 050); what the fields hold is judged by the rule `header`, not here */
export function setHeader(working, text) {
  let value;
  try { value = JSON.parse(text); } catch { return { error: 'This is not JSON.' }; }
  if (!isEntry(value)) return { error: `The header must be a JSON object of ${HEADER.join(', ')}.` };
  const other = Object.keys(value).filter((k) => !HEADER.includes(k));
  if (other.length) return { error: `Only ${HEADER.join(', ')} can be set here, not ${other.join(', ')}.` };
  const changed = withHeader(working, value);
  return changed.entries.length ? changed : null;
}

/** {graph, entries, present, missing, brought, clashes}: the categories (asked by ID or name) and relations (by name) of `source` added at
 *  the end of the working copy's header, except one whose ID or name the header already has, named in `present` (REQ-GA-051); one `source`
 *  does not have is named in `missing`; `brought` and `clashes` see bringAlong */
export function copyDefinitions(working, source, categoryIds, relationNames) {
  const header = headerOf(working);
  const categories = [...list(working.categories)];
  const relations = [...list(working.relations)];
  const present = [];
  const missing = [];
  const brought = [];
  const clashes = [];
  for (const asked of categoryIds) {
    const found = list(source.categories).find((c) => isEntry(c) && (c.id === asked || c.name === asked));
    if (!found) missing.push(asked);
    else if (categories.some((c) => isEntry(c) && (c.id === found.id || (found.name && c.name === found.name)))) present.push(asked);
    else categories.push(found);
  }
  for (const asked of relationNames) {
    const found = list(source.relations).find((r) => isEntry(r) && r.name === asked);
    if (!found) missing.push(asked);
    else if (relations.some((r) => isEntry(r) && r.name === asked)) present.push(asked);
    else {
      relations.push(found);
      bringAlong(found, source, categories, brought, clashes);
    }
  }
  if (categories.length !== list(working.categories).length) header.categories = categories;
  if (relations.length !== list(working.relations).length) header.relations = relations;
  return { ...withHeader(working, header), present, missing, brought, clashes };
}

/** D-856: a copied relation brings the categories of its ends that the header lacks (by ID, as the relation names them), so the copy
 *  breaks nothing; an end the other graph does not define either is left to the rules. D-858: one whose name the header already has under
 *  another ID is not added (two categories of one name) but named in `clashes` as {id, name, as}; the relation then waits for the owner */
function bringAlong(relation, source, categories, brought, clashes) {
  for (const id of [...list(relation.from), ...list(relation.to)]) {
    if (categories.some((c) => isEntry(c) && c.id === id)) continue;
    const found = list(source.categories).find((c) => isEntry(c) && c.id === id);
    if (!found) continue;
    const same = found.name && categories.find((c) => isEntry(c) && c.name === found.name);
    if (same) {
      if (!clashes.some((c) => c.id === id)) clashes.push({ id, name: found.name, as: same.id });
    } else {
      categories.push(found);
      brought.push(id);
    }
  }
}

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

// ---- the proposals of a build (G-V4.BUILDER REQ-GA-200 to 207): items carry `data.proposed`, the owner removes it by confirming

/** how many items of a working copy still carry the proposed mark */
export const proposedCount = (graph) => graph.nodes.filter((n) => n.data?.proposed).length;

/** {graph, entries} with the proposed mark removed from the steps `ids` (all marked steps when `ids` is null), one change_step entry each,
 *  so Keep sends them as the editor's record (REQ-GA-201, 207), and from every marked connection whose ends are then both confirmed
 *  (REQ-GA-209); null when nothing changes */
export function confirmProposed(graph, ids = null) {
  const wanted = ids === null ? null : new Set(ids);
  const marked = graph.nodes.filter((n) => n.data?.proposed && (wanted === null || wanted.has(n.id)));
  if (!marked.length && !graph.edges.some((e) => e.data?.proposed)) return null;
  const next = copy(graph);
  const entries = [];
  for (const { id } of marked) {
    const node = next.nodes.find((n) => n.id === id);
    const before = copy(node.data);
    delete node.data.proposed;
    entries.push(entry('change_step', id, before, copy(node.data)));
  }
  // REQ-GA-209: a build's connection is confirmed with its items, once both ends are; one change_connection entry each, so Keep replays it
  const confirmed = new Set(next.nodes.filter((n) => !n.data?.proposed).map((n) => n.id));
  for (const edge of next.edges) {
    if (!edge.data?.proposed || !confirmed.has(edge.from) || !confirmed.has(edge.to)) continue;
    const before = link(edge);
    edge.data = copy(edge.data);
    delete edge.data.proposed;
    entries.push(entry('change_connection', edge.id, before, link(edge)));
  }
  return entries.length ? { graph: next, entries } : null;
}

/** what the mark of an item or connection says about its source (REQ-GA-205, 210, 211): the document, the passages (the mark's list, A-303),
 *  `passageMatch` (the mark's `passage_match`, IF-107 v1: {match, changes} per passage; [] for a mark written before A-312) and the
 *  fields whose value differs from the original proposal, as {name, original}; only fields the item itself has are compared */
export function sourceOf(data) {
  const mark = data?.proposed;
  if (!mark) return null;
  const passages = Array.isArray(mark.passages) ? mark.passages : [];
  const original = isObject(mark.original) ? mark.original : {};
  const changed = Object.keys(original).filter((k) => !['type', 'source', 'proposed', 'passages'].includes(k) && k in data && !same(original[k], data[k]))
    .map((name) => ({ name, original: original[name] }));
  return { document: mark.document, passages, passageMatch: Array.isArray(mark.passage_match) ? mark.passage_match : [], changed };
}

/** {by, at} of the newest change in `records` (route 5 of IF-104 v2, oldest first) that removed the proposed mark of step `id`, else null (REQ-GA-206) */
export function confirmedIn(records, id) {
  const found = [...(Array.isArray(records) ? records : [])].reverse().find((r) => (r.entries ?? [])
    .some((e) => e.op === 'change_step' && e.target === id && e.before?.proposed && !e.after?.proposed));
  return found ? { by: found.author, at: found.time } : null;
}
