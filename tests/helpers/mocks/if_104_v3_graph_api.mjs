// Mock of IF-104 v3, the editor's routes of the graph API (protected, amendment A-210; the v2 mock stays unchanged beside it). The JavaScript
// twin of if_104_v3_graph_api.py: GraphApiV2Mock plus route 12 `kinds`, route 13 `toolbox`, route 14 `copy-step`, the header fields of a
// context graph in the body of check and save (refused for any other kind), `change_header` entries (an editor's only for a header target of
// the stored kind and from its stored `before`, A-213), and the guard of a kind the editor
// cannot change on save, restore and copy before any other check of the body (on copy the two kinds and the target's guard before the name and
// same_graph, A-270, D-804). Fidelity as the Python twin: three rules, a fixed registry and
// toolbox, a counter for the time. Test setup (not routes): as v2; `registry`, `profiles` and `toolboxEntries` may be changed by a test.
import { GraphApiV2Mock, canonical as canonicalV2, derive as deriveV2, ruleReport } from './if_104_v2_graph_api.mjs';

const clone = (x) => structuredClone(x);
const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

export const REGISTRY = {
  workflow: { rules: ['step_identity', 'step_kind', 'connection_endpoints', 'duplicate_connection', 'adjacency', 'single_writer', 'stop_limit', 'cycle'], runs: true },
  context: { rules: ['step_identity', 'connection_endpoints', 'duplicate_connection'], runs: false },
};
export const NO_PROFILE = 'The editor has no description of this kind of graph.';
export const UNKNOWN_REASON = 'The program does not know this kind of graph.';
export const CONTEXT_LATER = 'Editing context graphs comes with G-V4.CONTEXT.';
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
  context: { editable: false, reason: CONTEXT_LATER, node_types: [], connection_fields: [] },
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
    return super._route(method, url, body, session, origin);
  }

  _save(user, id, body) {
    this._guard(id);
    const current = this._entry(id);
    const sent = this._sent(id, body.graph);
    if (body.expected_version !== undefined && body.expected_version !== null && body.expected_version !== current.version) {
      throw new ApiError(409, 'conflict', { current: current.version });
    }
    const broken = ruleReport(sent);
    if (broken.length) throw new ApiError(422, 'rules_broken', { rules: broken });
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
    const broken = ruleReport(this._entry(id, body.version).graph);
    if (broken.length) throw new ApiError(422, 'rules_broken', { rules: broken });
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
    const broken = ruleReport(after);
    if (broken.length) throw new ApiError(422, 'rules_broken', { rules: broken });
    const v = this._put(target, after, user);
    this._record(target, goal.version, v, 'editor', [{ op: 'add_step', target: newId, before: null, after: clone(node.data ?? {}), reason: null }], user);
    return { graph: target, step: newId, version: v, changed: true };
  }
}
