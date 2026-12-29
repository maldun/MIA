// Mock of IF-104 v3, the editor's routes of the graph API (protected, amendment A-210; the v2 mock stays unchanged beside it). The JavaScript
// twin of if_104_v3_graph_api.py: GraphApiV2Mock plus route 12 `kinds`, route 13 `toolbox`, route 14 `copy-step`, the header fields of a
// context graph in the body of check and save (refused for any other kind), `change_header` entries (an editor's only for a header target of
// the stored kind and from its stored `before`, A-213), and the guard of a kind the editor
// cannot change on save, restore and copy before any other check of the body (on copy the two kinds and the target's guard before the name and
// same_graph, A-270, D-804). Fidelity as the Python twin: v2's three rules for a workflow
// graph, a fixed registry and toolbox, a counter for the time. Test setup (not routes): as v2; `registry`, `profiles` and `toolboxEntries` may be
// changed by a test.
// Since A-230 (G-V4.CONTEXT, D-655, D-656): the `context` entry of REQ-API-067; a context graph is checked with the eight rules of IF-301 v6
// (contextReport below, a port of the Python v6 mock's rule set: the field language, the header, the categories, budget, source notes and
// relations); the record check of routes 8 to 10 knows one refusal, a `transform` or `master` step whose `toolbox_id` is not a non-empty text
// (`schema_break toolbox_id`, IF-301 v6 golden 42), which route 8 names as `refused` only when no rule is broken, as Keep would (golden 17).
import { GraphApiV2Mock, canonical as canonicalV2, derive as deriveV2, ruleReport } from './if_104_v2_graph_api.mjs';

const clone = (x) => structuredClone(x);
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

export const REGISTRY = {
  workflow: { rules: ['step_identity', 'step_kind', 'connection_endpoints', 'duplicate_connection', 'adjacency', 'single_writer', 'stop_limit', 'cycle'], runs: true },
  context: { rules: ['header', 'step_identity', 'connection_endpoints', 'duplicate_connection', 'category', 'budget', 'source_note', 'relation'], runs: false },
};
export const NO_PROFILE = 'The editor has no description of this kind of graph.';
export const UNKNOWN_REASON = 'The program does not know this kind of graph.';
// REQ-API-067 (A-230): the source note of every item and the relation of a connection (labels of prototype round 06, graph_profiles_proto._CONTEXT)
const SOURCE = { name: 'source', label: 'source note (where this comes from)', input: 'text', required: true, message: 'Every item needs a source note.' };
const RELATION = { name: 'relation', label: 'relation', input: 'choice', list: 'relations', required: true, message: 'A connection needs a relation.' };
export const CONTEXT_PROFILE = { editable: true, types_from: 'header', node_types: [], node_fields: [SOURCE], connection_fields: [RELATION, SOURCE] };
const TOOL = { name: 'toolbox_id', label: 'tool (toolbox entry)', input: 'choice', list: 'toolbox', required: true, keep_unknown: true };
export const PROFILES = {
  workflow: {
    editable: true,
    node_types: [
      { type: 'data', name: 'data step', start: { type: 'data' }, closed: true,
        fields: [{ name: 'value', label: 'value (JSON)', input: 'json' }, { name: 'parameters', label: 'parameters (JSON object)', input: 'json', object: true }] },
      { type: 'transform', name: 'processing step', start: { type: 'transform', toolbox_id: '' }, closed: true,
        fields: [{ ...TOOL, filter: { controller: false }, message: 'A processing step needs a tool.' }] },
      { type: 'master', name: 'loop-controlling step', start: { type: 'master', toolbox_id: '', stop: { max_repetitions: 1 } }, closed: true,
        fields: [{ ...TOOL, filter: { controller: true }, message: 'A loop-controlling step needs a tool.' },
          { name: 'stop.max_repetitions', label: 'stop after repetitions', input: 'number', above: 0, whole: true },
          { name: 'stop.max_seconds', label: 'stop after seconds', input: 'number', above: 0 },
          { name: 'task', label: 'task (JSON object)', input: 'json', object: true }],
        need_one_of: [{ fields: ['stop.max_repetitions', 'stop.max_seconds'], message: 'A loop-controlling step needs a limit: repetitions or seconds.' }] },
    ],
    connection_fields: [{ name: 'role', label: 'role', input: 'choice', options: ['', 'settings', 'order', 'code'] }, { name: 'as', label: 'name', input: 'text' }],
  },
  context: CONTEXT_PROFILE,
};
const HEADER_FIELDS = { context: ['categories', 'relations', 'budget'] };
export const TOOLBOX_V3 = { 'check.number': ['trusted', 'tested'], 'control.loop': ['trusted', 'tested'], 'control.wait': ['trusted', 'tested'],
  'tool.a': ['trusted', 'draft'], 'tool.old': ['trusted', 'retired'] };
const OPS = ['add_step', 'remove_step', 'change_step', 'add_connection', 'remove_connection', 'change_connection', 'change_header'];

class ApiError extends Error {
  constructor(status, code, fields = {}) { super(`${status} ${code}`); Object.assign(this, { status, code, fields }); }
}

const kindOf = (graph) => graph.kind ?? 'workflow';
export function headerOf(graph) {
  const out = { description: graph.description ?? null };
  for (const f of HEADER_FIELDS[kindOf(graph)] ?? []) out[f] = graph[f] ?? null;
  return out;
}
const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
/** equal as JSON values, whatever the order of an object's keys (the Python twin compares with ==) */
const sortedKeys = (v) => (Array.isArray(v) ? v.map(sortedKeys)
  : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortedKeys(v[k])])) : v);
const sameValue = (a, b) => JSON.stringify(sortedKeys(a ?? null)) === JSON.stringify(sortedKeys(b ?? null));
export function canonical(graph) {
  const { description, ...rest } = headerOf(graph);
  return canonicalV2(graph) + JSON.stringify(Object.keys(rest).sort().map((k) => [k, rest[k]]));
}
export function derive(before, after) {
  const out = deriveV2(before, after);
  const old = headerOf(before);
  const now = headerOf(after);
  for (const f of ['description', ...(HEADER_FIELDS[kindOf(after)] ?? [])]) {
    if (!same(old[f], now[f])) out.push({ op: 'change_header', target: f, before: clone(old[f] ?? null), after: clone(now[f] ?? null), reason: null });
  }
  return out;
}
const link = (e) => ({ from: e.from, to: e.to, data: clone(e.data ?? {}) });
/** play back one entry (v2's ops and change_header); a change_header only for a header target of the graph's kind and only from its stored
 * value (IF-104 v3 interpretation, A-213, D-682): otherwise it throws, which the save answers changes_do_not_match */
export function replay(graph, c) {
  const g = clone(graph);
  if (c.op === 'change_header') {
    const stored = headerOf(graph);
    if (!Object.hasOwn(stored, c.target) || !sameValue(c.before, stored[c.target])) throw new Error(`change_header ${c.target} does not fit`);
    if (c.after === null || c.after === undefined) delete g[c.target]; else g[c.target] = clone(c.after);
    return g;
  }
  const nodes = new Map(g.nodes.map((n) => [n.id, n]));
  const edges = new Map(g.edges.map((e) => [e.id, e]));
  const t = c.target;
  if (c.op === 'add_step' && !nodes.has(t)) g.nodes.push({ id: t, data: clone(c.after) });
  else if (c.op === 'remove_step' && nodes.has(t)) { g.nodes = g.nodes.filter((n) => n.id !== t); g.edges = g.edges.filter((e) => e.from !== t && e.to !== t); }
  else if (c.op === 'change_step' && nodes.has(t)) nodes.get(t).data = clone(c.after);
  else if (c.op === 'add_connection' && !edges.has(t)) g.edges.push({ id: t, ...link(c.after) });
  else if (c.op === 'remove_connection' && edges.has(t)) g.edges = g.edges.filter((e) => e.id !== t);
  else if (c.op === 'change_connection' && edges.has(t)) Object.assign(edges.get(t), link(c.after));
  else throw new Error(`${c.op} ${t} does not fit`);
  return g;
}
// ---- the eight rules of a context graph (IF-301 v6), ported from tests/helpers/mocks/if_301_graph_tables_v6.py (RuleSetV6Mock)
export const CONTEXT_TEXT = {
  header: "the graph's categories or relations are not well formed",
  step_identity: 'a step has an empty name or a name used twice',
  connection_endpoints: 'a connection leads to or from a step that does not exist',
  duplicate_connection: 'the same connection is there twice',
  category: "a step's category is not one of the graph's categories, or its fields do not match the category",
  budget: "the graph's budget is not a positive number",
  source_note: 'a step or connection has no source note',
  relation: "a connection's relation is not one of the graph's relations, or it joins categories the relation does not allow",
};
const INPUTS = ['text', 'json', 'number', 'choice'];
const finite = (v) => typeof v === 'number' && Number.isFinite(v);
const dataOf = (item) => (isObject(item) && isObject(item.data) ? item.data : {});
const textOf = (v) => (typeof v === 'string' ? v : String(v));
const pathGet = (obj, parts) => parts.reduce((o, k) => (isObject(o) && Object.hasOwn(o, k) ? o[k] : undefined), obj);

/** the field list as checks per path, or null when it is not in the field language (IF-301 v6, A-228) */
function fieldChecks(fields, needOneOf) {
  if (!Array.isArray(fields) || !(needOneOf === undefined || needOneOf === null || Array.isArray(needOneOf))) return null;
  const names = new Set(['type']);
  const checks = [];
  for (const f of fields) {
    if (!isObject(f) || typeof f.name !== 'string' || !f.name || !INPUTS.includes(f.input)) return null;
    const parts = f.name.split('.');
    if (parts.some((p) => !p)) return null;
    if ((Object.hasOwn(f, 'options') && !Array.isArray(f.options)) || (Object.hasOwn(f, 'above') && !finite(f.above))) return null;
    for (let i = 1; i < parts.length; i += 1) if (names.has(parts.slice(0, i).join('.'))) return null;    // a path through another field
    if (names.has(f.name) || [...names].some((n) => n.startsWith(`${f.name}.`))) return null;
    names.add(f.name);
    checks.push({ parts, field: f });
  }
  const groups = [];
  for (const g of needOneOf ?? []) {
    if (!isObject(g) || !Array.isArray(g.fields) || !g.fields.length || !g.fields.every((n) => typeof n === 'string' && n)) return null;
    const paths = g.fields.map((n) => n.split('.'));
    if (paths.some((p) => p.slice(0, -1).join('.') !== paths[0].slice(0, -1).join('.'))) return null;
    groups.push(paths);
  }
  return { checks, groups };
}

/** whether `value` fits one field of the field language */
function fits(field, value) {
  if (field.input === 'text') return typeof value === 'string' && (!field.required || value.length > 0);
  if (field.input === 'json') return !field.object || isObject(value);
  if (field.input === 'number') {
    if (!finite(value) || (field.whole && !Number.isInteger(value))) return false;
    return !Object.hasOwn(field, 'above') || value > field.above;
  }
  if (Object.hasOwn(field, 'options') && !field.keep_unknown) return field.options.some((o) => JSON.stringify(o) === JSON.stringify(value));
  return typeof value === 'string' && (!field.required || value.length > 0);
}

/** whether the data of a step fits its category (the schema IF-301 v6 derives from the field list; a category is open) */
function fitsCategory(data, id, checked) {
  if (data.type !== id) return false;
  for (const { parts, field } of checked.checks) {
    for (let i = 1; i < parts.length; i += 1) {
      const parent = pathGet(data, parts.slice(0, i));
      if (parent !== undefined && !isObject(parent)) return false;
      if (parent === undefined && field.required) return false;
    }
    const value = pathGet(data, parts);
    if (value === undefined) { if (field.required) return false; } else if (!fits(field, value)) return false;
  }
  for (const paths of checked.groups) {
    const parent = paths[0].length > 1 ? pathGet(data, paths[0].slice(0, -1)) : data;
    if (!isObject(parent) || !paths.some((p) => Object.hasOwn(parent, p.at(-1)))) return false;
  }
  return true;
}

/** {category ID: field checks} of every category whose field list is in the field language */
export function categorySchemas(graph) {
  const out = {};
  for (const c of Array.isArray(graph?.categories) ? graph.categories : []) {
    if (!isObject(c) || typeof c.id !== 'string' || !c.id) continue;
    const checked = fieldChecks(c.fields ?? [], c.need_one_of);
    if (checked) out[c.id] = checked;
  }
  return out;
}

/** the parts rule C0 (`header`) names, each once: categories, categories.<id>, relations */
function headerParts(graph) {
  const parts = [];
  const ids = [];
  let cats = Object.hasOwn(graph, 'categories') ? graph.categories : [];
  if (!Array.isArray(cats)) { parts.push('categories'); cats = []; }
  for (const c of cats) {
    const good = isObject(c) && typeof c.id === 'string' && c.id && Array.isArray(c.fields ?? []) && !ids.includes(c.id);
    if (!good && !parts.includes('categories')) parts.push('categories');
    if (isObject(c) && typeof c.id === 'string' && c.id) ids.push(c.id);
  }
  for (const c of cats) {
    if (isObject(c) && typeof c.id === 'string' && c.id && Array.isArray(c.fields ?? []) && !fieldChecks(c.fields ?? [], c.need_one_of)
        && !parts.includes(`categories.${c.id}`)) parts.push(`categories.${c.id}`);
  }
  let rels = Object.hasOwn(graph, 'relations') ? graph.relations : [];
  let bad = false;
  if (!Array.isArray(rels)) { bad = true; rels = []; }
  const names = [];
  for (const r of rels) {
    if (!isObject(r) || typeof r.name !== 'string' || !r.name || names.includes(r.name)
        || !['from', 'to'].every((end) => Array.isArray(r[end]) && r[end].every((c) => ids.includes(c)))) bad = true;
    if (isObject(r) && typeof r.name === 'string') names.push(r.name);
  }
  if (bad) parts.push('relations');
  return parts;
}

const budgetOk = (b) => finite(b) && b > 0;
const sourceOk = (item) => typeof dataOf(item).source === 'string' && dataOf(item).source.trim() !== '';

/** the rule report of a context graph: the eight rules of IF-301 v6 in their order, each item once with its parts */
export function contextReport(graph) {
  const nodes = Array.isArray(graph.nodes) ? graph.nodes : [];
  const edges = Array.isArray(graph.edges) ? graph.edges : [];
  const found = Object.fromEntries(REGISTRY.context.rules.map((r) => [r, []]));
  if (!Array.isArray(graph.nodes)) found.step_identity.push('nodes');
  if (!Array.isArray(graph.edges)) found.connection_endpoints.push('edges');
  const seen = new Set();
  const steps = new Set();
  for (const n of nodes) {
    const id = isObject(n) ? n.id : n;
    if (!isObject(n) || typeof id !== 'string' || !id || seen.has(id)) found.step_identity.push(textOf(id));
    if (typeof id === 'string') { if (id) steps.add(id); seen.add(id); }
  }
  const keys = new Set();
  const ids = new Set();
  for (const e of edges) {
    if (!isObject(e) || typeof e.from !== 'string' || typeof e.to !== 'string' || !steps.has(e.from) || !steps.has(e.to)) {
      found.connection_endpoints.push(textOf(isObject(e) ? e.id : e));
      if (!isObject(e)) continue;
    }
    const key = JSON.stringify([e.from, e.to, dataOf(e).role, dataOf(e).as]);
    if (keys.has(key) || ids.has(e.id)) found.duplicate_connection.push(textOf(e.id));
    keys.add(key);
    ids.add(e.id);
  }
  const header = headerParts(graph);
  found.header = header;
  const schemas = categorySchemas(graph);
  const named = new Set(header.filter((p) => p.startsWith('categories.')).map((p) => p.slice('categories.'.length)));
  for (const n of nodes) {
    const data = dataOf(n);
    if (typeof data.type === 'string' && named.has(data.type)) continue;             // one cause, one item: C0 names the category (ASM-14)
    if (typeof data.type !== 'string' || !schemas[data.type] || !fitsCategory(data, data.type, schemas[data.type])) found.category.push(textOf(isObject(n) ? n.id : n));
  }
  if (Object.hasOwn(graph, 'budget') && !budgetOk(graph.budget)) found.budget.push('budget');
  for (const item of [...nodes, ...edges]) if (!sourceOk(item)) found.source_note.push(textOf(isObject(item) ? item.id : item));
  const relations = new Map((Array.isArray(graph.relations) ? graph.relations : []).filter((r) => isObject(r) && typeof r.name === 'string').map((r) => [r.name, r]));
  const categoryOf = new Map(nodes.filter((n) => isObject(n) && typeof n.id === 'string').map((n) => [n.id, dataOf(n).type]));
  for (const e of edges) {
    const name = dataOf(e).relation;
    const rel = typeof name === 'string' ? relations.get(name) : undefined;
    if (!rel) { found.relation.push(textOf(isObject(e) ? e.id : e)); continue; }
    if (header.includes('relations') || !isObject(e)) continue;                       // C0 names the relations: their ends are not judged again
    const start = categoryOf.get(e.from);
    const end = categoryOf.get(e.to);
    if (schemas[start] && schemas[end] && (!(rel.from ?? []).includes(start) || !(rel.to ?? []).includes(end))) found.relation.push(textOf(e.id));
  }
  return REGISTRY.context.rules.filter((r) => found[r].length).map((r) => ({ rule: r, parts: [...new Set(found[r])], text: CONTEXT_TEXT[r] }));
}

/** the rule report of the graph's kind: v2's three rules for a workflow graph, IF-301 v6's eight for a context graph */
export const reportOf = (graph) => (kindOf(graph) === 'context' ? contextReport(graph) : ruleReport(graph));

/** the first refusal of the record check ({rule, detail}) or null: a workflow step of type transform or master whose tool is not a non-empty text */
export function recordRefusal(graph) {
  if (kindOf(graph) !== 'workflow') return null;
  for (const n of graph.nodes ?? []) {
    const data = dataOf(n);
    if ((data.type === 'transform' || data.type === 'master') && !(typeof data.toolbox_id === 'string' && data.toolbox_id)) return { rule: 'schema_break', detail: 'toolbox_id' };
  }
  return null;
}

/** refuses a graph as Keep does: the rules first (rules_broken), then the record check (refused) */
function keepable(graph) {
  const broken = reportOf(graph);
  if (broken.length) throw new ApiError(422, 'rules_broken', { rules: broken });
  const refused = recordRefusal(graph);
  if (refused) throw new ApiError(422, 'refused', refused);
}

const trimmed = (r) => (typeof r === 'string' && r.trim() ? r.trim() : null);
const CHANGES = new Set(['POST', 'PUT']);

export class GraphApiV3Mock extends GraphApiV2Mock {
  constructor(options = {}) {
    super(options);
    this.registry = clone(REGISTRY);
    this.profiles = clone(PROFILES);
    this.toolboxEntries = clone(TOOLBOX_V3);
    // v2's fetch answers only its own (not exported) error class; this one answers every refusal that carries a status and a code
    this.fetch = async (input, init = {}) => {
      const url = new URL(String(input), this.origin);
      const method = (init.method ?? 'GET').toUpperCase();
      let body;
      try { body = init.body === undefined ? undefined : JSON.parse(init.body); } catch { body = undefined; }
      this.requests.push({ method, path: url.pathname, query: Object.fromEntries(url.searchParams), body });
      const headers = new Headers(init.headers ?? {});
      try {
        const answer = this._route(method, url, body ?? {}, init.credentials === 'omit' ? null : this.cookie, headers.get('Origin'));
        return new Response(JSON.stringify(answer), { status: 200, headers: { 'Content-Type': 'application/json' } });
      } catch (error) {
        if (typeof error?.status !== 'number' || typeof error?.code !== 'string') throw error;
        return new Response(JSON.stringify({ error: error.code, ...(error.fields ?? {}) }), { status: error.status, headers: { 'Content-Type': 'application/json' } });
      }
    };
  }

  _kinds() {
    const out = {};
    for (const [kind, entry] of Object.entries(this.registry)) {
      const profile = this.profiles[kind] ?? { editable: false, reason: NO_PROFILE, node_types: [], connection_fields: [] };
      out[kind] = { rules: [...entry.rules], runs: entry.runs, ...clone(profile) };
    }
    return out;
  }

  _guard(id) {
    const kind = kindOf(this._entry(id).graph);
    const entry = this._kinds()[kind];
    if (!entry) throw new ApiError(422, 'unknown_kind', { kind });
    if (!entry.editable) throw new ApiError(422, 'not_editable', { kind, reason: entry.reason });
  }

  _sent(id, g) {
    const stored = this._entry(id).graph;
    const sent = super._sent(id, g);
    const allowed = HEADER_FIELDS[kindOf(stored)] ?? [];
    for (const f of ['categories', 'relations', 'budget']) {
      if (Object.hasOwn(g, f) && !allowed.includes(f)) throw new ApiError(400, 'bad_request', { field: f });
      if (allowed.includes(f) && Object.hasOwn(g, f)) sent[f] = clone(g[f]);
    }
    return sent;
  }

  _route(method, url, body, session, origin) {
    const parts = url.pathname.split('/').slice(1).map(decodeURIComponent);
    const what = parts[2];
    if (parts[0] === 'api' && parts[1] === 'v2' && ((what === 'kinds' || what === 'toolbox') && parts.length === 3 && method === 'GET' || parts[4] === 'copy-step')) {
      if (!this._sessions.has(session)) throw new ApiError(401, 'unauthenticated');
      const user = this._sessions.get(session);
      if (what === 'kinds') return { kinds: this._kinds(), unknown_reason: UNKNOWN_REASON };
      if (this.unreachable) throw new ApiError(503, 'store_unreachable');
      if (what === 'toolbox') {
        return Object.keys(this.toolboxEntries).sort().filter((id) => this.toolboxEntries[id][1] !== 'retired')
          .map((id) => ({ id, trust: this.toolboxEntries[id][0], lifecycle: this.toolboxEntries[id][1], controller: id.startsWith('control.') }));
      }
      if (method !== 'POST') throw new ApiError(404, 'not_found');
      if (origin && origin !== this.origin) throw new ApiError(403, 'bad_origin');
      if (user !== this.owner) throw new ApiError(403, 'not_owner');
      return this._copyStep(user, parts[3], body);
    }
    if (parts[0] === 'api' && parts[1] === 'v2' && parts[2] === 'graphs' && parts.length === 5 && parts[4] === 'check' && method === 'POST') {
      // route 8 with v2's guards, the kind's rules and, with no rule broken, the record check's refusal (golden 17, D-656)
      if (!this._sessions.has(session)) throw new ApiError(401, 'unauthenticated');
      if (origin && origin !== this.origin) throw new ApiError(403, 'bad_origin');
      if (this._sessions.get(session) !== this.owner) throw new ApiError(403, 'not_owner');
      if (this.unreachable) throw new ApiError(503, 'store_unreachable');
      const sent = this._sent(parts[3], body.graph);
      const rules = reportOf(sent);
      const refused = rules.length ? null : recordRefusal(sent);
      return refused ? { rules, refused } : { rules };
    }
    return super._route(method, url, body, session, origin);
  }

  _save(user, id, body) {
    this._guard(id);
    const current = this._entry(id);
    const sent = this._sent(id, body.graph);
    if (body.expected_version !== undefined && body.expected_version !== null && body.expected_version !== current.version) {
      throw new ApiError(409, 'conflict', { current: current.version });
    }
    keepable(sent);
    let entries;
    let kind;
    if (body.changes !== undefined && body.changes !== null) {
      let replayed;
      try {
        if (!Array.isArray(body.changes) || body.changes.some((c) => !isObject(c) || !OPS.includes(c.op))) throw new Error('not entries');
        replayed = body.changes.reduce(replay, current.graph);
      } catch {
        throw new ApiError(422, 'changes_do_not_match');
      }
      if (canonical(replayed) !== canonical(sent)) throw new ApiError(422, 'changes_do_not_match');
      entries = body.changes.map((c) => ({ op: c.op, target: c.target, before: c.before ?? null, after: c.after ?? null, reason: trimmed(c.reason) }));
      kind = 'editor';
    } else {
      entries = derive(current.graph, sent);
      kind = 'derived';
    }
    if (canonical(sent) === canonical(current.graph)) return { version: current.version, changed: false, logged: null, entries: entries.length };
    const version = this._put(id, sent, user);
    this._record(id, current.version, version, kind, entries, user);
    return { version, changed: true, logged: true, entries: entries.length };
  }

  _restore(user, id, body) {
    this._guard(id);
    keepable(this._entry(id, body.version).graph);
    return super._restore(user, id, body);
  }

  /** route 14, the refusals in one fixed order (D-611 (6)): the texts step and target, the two graphs, the kinds (differing, unknown, not
   *  editable) before any other check of the body, then the name, the same graph, the step, the name taken, the rules (IF-104 v3 "Kinds the
   *  editor cannot change", REQ-API-098; the order of A-270, D-804) */
  _copyStep(user, id, body) {
    const { step, target, name, version } = body ?? {};
    if (typeof step !== 'string' || typeof target !== 'string') throw new ApiError(422, 'invalid', { detail: 'step and target' });
    const source = this._entry(id, version ?? undefined).graph;
    const goal = this._entry(target);
    const fromKind = kindOf(source);
    const toKind = kindOf(goal.graph);
    if (fromKind !== toKind) throw new ApiError(422, 'kinds_differ', { from_kind: fromKind, to_kind: toKind });
    this._guard(target);
    if (name !== undefined && name !== null && (typeof name !== 'string' || !name || name.includes('/'))) throw new ApiError(422, 'invalid', { detail: 'name' });
    if (target === id) throw new ApiError(422, 'same_graph');
    const node = source.nodes.find((n) => n.id === step);
    if (!node) throw new ApiError(404, 'not_found', { detail: 'step' });
    const newId = name ?? step;
    if (goal.graph.nodes.some((n) => n.id === newId)) throw new ApiError(409, 'name_taken', { name: newId });
    const after = clone(goal.graph);
    after.nodes.push({ id: newId, data: clone(node.data ?? {}) });
    const broken = reportOf(after);
    if (broken.length) throw new ApiError(422, 'rules_broken', { rules: broken });
    const v = this._put(target, after, user);
    this._record(target, goal.version, v, 'editor', [{ op: 'add_step', target: newId, before: null, after: clone(node.data ?? {}), reason: null }], user);
    return { graph: target, step: newId, version: v, changed: true };
  }
}
