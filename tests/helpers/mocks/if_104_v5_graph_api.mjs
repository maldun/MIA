// Mock of IF-104 v5, trusted code steps of the graph API (protected, amendments A-260, A-269, G-V4.GRAPHAPI.CODE; the v3 and v2 mocks stay unchanged beside it).
// The JavaScript twin of if_104_v5_graph_api.py: GraphApiV3Mock plus route 16 `trust-step` and route 17 `untrust-step` (owner only, Origin guard),
// `step_trust` for a code step in `steps` of route 4, a real `changed_since_trusted` and the reason of the toolbox entry as stored.
// A-422: route 18 `trust` and route 19 `untrust` of the code tool's entry (owner only, `not_code_tool` for another ID, a missing entry is made).
// Fidelity as the Python twin: the fingerprint is the mock's own SHA-256-like digest over the five parts of REQ-CODE-003 (a contract case compares
// answers, never a value: TC-CODE-003 pins the real formula); step trust lives in a map of the mock, apart from the graph (no graph version); the
// toolbox is TOOLBOX_V5 (the v3 entries plus `tool.imp`, untrusted with the reason "imported, not reviewed"; a trusted entry has an empty reason as
// IF-203 `look_up` answers it); a counter for the time. Test setup (not routes): as v3.
import { createHash } from 'node:crypto';
import { GraphApiV3Mock, TOOLBOX_V3 } from './if_104_v3_graph_api.mjs';

class ApiError extends Error {
  constructor(status, code, fields = {}) { super(`${status} ${code}`); Object.assign(this, { status, code, fields }); }
}

export const TOOLBOX_V5 = { ...TOOLBOX_V3, 'tool.imp': ['untrusted', 'draft'] };
export const REASONS_V5 = { 'tool.imp': 'imported, not reviewed' };
const NOT_IN_TOOLBOX = 'it is not in the toolbox';

const sortedKeys = (v) => (Array.isArray(v) ? v.map(sortedKeys)
  : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortedKeys(v[k])])) : v);

/** the five parts of REQ-CODE-003 of one step of `graph`, hashed */
export function fingerprint(graph, stepId) {
  const nodes = new Map(graph.nodes.map((n) => [n.id, n]));
  const data = nodes.get(stepId).data ?? {};
  let codeText = null;
  const inputs = [];
  const outputs = [];
  for (const e of graph.edges) {
    const edata = e.data ?? {};
    if (e.to === stepId) {
      if (edata.role === 'code') codeText = nodes.get(e.from)?.data?.value ?? null;
      else inputs.push(edata.as ?? '');
    }
    if (e.from === stepId) outputs.push(edata.as ?? '');
  }
  const settings = Object.fromEntries(Object.entries(data).filter(([k]) => k !== 'type' && k !== 'toolbox_id'));
  const parts = [codeText, data.toolbox_id ?? null, sortedKeys(settings), inputs.sort(), outputs.sort()];
  return createHash('sha256').update(JSON.stringify(parts)).digest('hex');
}

export class GraphApiV5Mock extends GraphApiV3Mock {
  constructor(options = {}) {
    super(options);
    this.toolboxEntries = structuredClone(TOOLBOX_V5);
    this.reasons = { ...REASONS_V5 };
    this._trust = new Map();               // `${graph}\u0000${step}` -> records, oldest first: { fingerprint, by, time } or { taken_back: true, by, time }
  }

  _currentTrust(graphId, stepId) {
    const records = this._trust.get(`${graphId}\u0000${stepId}`) ?? [];
    const last = records.at(-1);
    return last && 'fingerprint' in last ? last : null;
  }

  _steps(graph) {
    const code = new Set(graph.edges.filter((e) => e.data?.role === 'code').map((e) => e.to));
    const out = {};
    for (const n of graph.nodes) {
      const data = n.data ?? {};
      const info = { kind: data.type ?? 'unknown' };
      if ((graph.kind ?? 'workflow') === 'workflow' && ['transform', 'master'].includes(info.kind)) {
        const entry = this.toolboxEntries[data.toolbox_id ?? ''];
        const [trust, lifecycle] = entry ?? ['untrusted', null];
        const reason = entry === undefined ? NOT_IN_TOOLBOX : (trust === 'untrusted' ? (this.reasons[data.toolbox_id] ?? '') : '');
        const isCode = code.has(n.id);
        Object.assign(info, { trust, lifecycle, reason, code: isCode, changed_since_trusted: false });
        if (isCode) {
          const record = this._currentTrust(graph.id, n.id);
          info.step_trust = record === null ? null : { fingerprint: record.fingerprint, by: record.by, time: record.time };
          if (record !== null) info.changed_since_trusted = fingerprint(graph, n.id) !== record.fingerprint;
        }
      }
      out[n.id] = info;
    }
    return out;
  }

  _codeStep(graphId, step) {
    const graph = this._entry(graphId).graph;
    if (typeof step !== 'string') throw new ApiError(422, 'invalid', { detail: 'step' });
    if (!graph.nodes.some((n) => n.id === step)) throw new ApiError(404, 'not_found', { detail: 'step' });
    const codeEdges = graph.edges.filter((e) => e.to === step && e.data?.role === 'code');
    const dataSteps = new Set(graph.nodes.filter((n) => n.data?.type === 'data').map((n) => n.id));
    if (codeEdges.length !== 1 || !dataSteps.has(codeEdges[0].from)) throw new ApiError(422, 'not_code_step', { step });
    return graph;
  }

  _route(method, url, body, session, origin) {
    const parts = url.pathname.split('/').slice(1).map(decodeURIComponent);
    if (parts[0] === 'api' && parts[1] === 'v2' && parts[2] === 'graphs' && parts.length === 5 && ['trust-step', 'untrust-step'].includes(parts[4])) {
      if (method !== 'POST') throw new ApiError(404, 'not_found');
      if (!this._sessions.has(session)) throw new ApiError(401, 'unauthenticated');
      if (origin && origin !== this.origin) throw new ApiError(403, 'bad_origin');
      const user = this._sessions.get(session);
      if (user !== this.owner) throw new ApiError(403, 'not_owner');
      if (this.unreachable) throw new ApiError(503, 'store_unreachable');
      const graphId = parts[3];
      const key = `${graphId}\u0000${body.step}`;
      if (parts[4] === 'trust-step') {
        const graph = this._codeStep(graphId, body.step);
        const record = { fingerprint: fingerprint(graph, body.step), by: user, time: this._now() };
        this._trust.set(key, [...(this._trust.get(key) ?? []), record]);
        return { graph: graphId, step: body.step, trusted: true, fingerprint: record.fingerprint, by: user, time: record.time };
      }
      const graph = this._entry(graphId).graph;
      if (typeof body.step !== 'string') throw new ApiError(422, 'invalid', { detail: 'step' });
      if (!graph.nodes.some((n) => n.id === body.step)) throw new ApiError(404, 'not_found', { detail: 'step' });
      if (this._currentTrust(graphId, body.step) === null) throw new ApiError(409, 'not_trusted', { step: body.step });
      const record = { taken_back: true, by: user, time: this._now() };
      this._trust.get(key).push(record);
      return { graph: graphId, step: body.step, trusted: false, by: user, time: record.time };
    }
    if (parts[0] === 'api' && parts[1] === 'v2' && parts[2] === 'toolbox' && parts.length === 5 && ['trust', 'untrust'].includes(parts[4])) {
      if (method !== 'POST') throw new ApiError(404, 'not_found');
      if (!this._sessions.has(session)) throw new ApiError(401, 'unauthenticated');
      if (origin && origin !== this.origin) throw new ApiError(403, 'bad_origin');
      const user = this._sessions.get(session);
      if (user !== this.owner) throw new ApiError(403, 'not_owner');
      if (this.unreachable) throw new ApiError(503, 'store_unreachable');
      const id = parts[3];
      if (id !== 'code.python') throw new ApiError(422, 'not_code_tool', { id });
      if (parts[4] === 'untrust' && this.toolboxEntries[id]?.[0] !== 'trusted') throw new ApiError(409, 'not_trusted', { id });
      const trust = parts[4] === 'trust' ? 'trusted' : 'untrusted';
      this.toolboxEntries[id] = [trust, 'tested'];
      return { id, trust, by: user };
    }
    return super._route(method, url, body, session, origin);
  }
}
