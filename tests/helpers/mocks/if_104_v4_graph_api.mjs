// Mock of IF-104 v4, create a graph and the limits for the page (protected, amendment A-400; the v3 mock stays unchanged beside it).
// Twin of if_104_v4_graph_api.py: GraphApiV3Mock plus route 15 `create` (POST /api/v2/graphs: the guards of a write route, then the ID, the kind,
// the ID in use, the rules and the record check, as the contract orders them) and the key `limits` of route 1 (`label_chars`, 50 unless a test sets
// `limits`). The ID is refused when it is not a text, empty, longer than `limits.id_chars` (64), has a character outside `A-Z a-z 0-9 . - _ :` (A-408), or is `.` or `..`.
// A test may add a kind to `registry` and `profiles` to see the rules refusal. The record of changes of the new graph holds one `editor` item with
// no entries and `from_version` `null`.
import { GraphApiV3Mock, recordRefusal, reportOf } from './if_104_v3_graph_api.mjs';

const clone = (x) => structuredClone(x);

class ApiError extends Error {
  constructor(status, code, fields = {}) { super(code); this.status = status; this.code = code; this.fields = fields; }
}

export const DEFAULT_LIMITS = { label_chars: 50, id_chars: 64 };

export class GraphApiV4Mock extends GraphApiV3Mock {
  constructor(options = {}) {
    super(options);
    this.limits = { ...DEFAULT_LIMITS };
  }

  _route(method, url, body, session, origin) {
    const parts = url.pathname.split('/').slice(1).map(decodeURIComponent);
    if (parts[0] === 'api' && parts[1] === 'v2' && parts[2] === 'me' && parts.length === 3 && method === 'GET') {
      const answer = super._route(method, url, body, session, origin);
      return { ...answer, limits: { label_chars: this.limits.label_chars } };
    }
    if (parts[0] === 'api' && parts[1] === 'v2' && parts[2] === 'graphs' && parts.length === 3 && method === 'POST') {
      if (!this._sessions.has(session)) throw new ApiError(401, 'unauthenticated');
      if (origin && origin !== this.origin) throw new ApiError(403, 'bad_origin');
      if (this._sessions.get(session) !== this.owner) throw new ApiError(403, 'not_owner');
      if (this.unreachable) throw new ApiError(503, 'store_unreachable');
      return this._create(this._sessions.get(session), body);
    }
    return super._route(method, url, body, session, origin);
  }

  _idRefused(id) {
    return typeof id !== 'string' || id === '' || id.length > this.limits.id_chars || !/^[A-Za-z0-9._:-]+$/.test(id) || id === '.' || id === '..';
  }

  _create(user, body) {
    const { id, kind, description } = body ?? {};
    if (this._idRefused(id)) throw new ApiError(422, 'invalid', { detail: 'id' });
    if (typeof kind !== 'string') throw new ApiError(422, 'invalid', { detail: 'kind' });
    const entry = this._kinds()[kind];
    if (!entry) throw new ApiError(422, 'unknown_kind', { kind });
    if (!entry.editable) throw new ApiError(422, 'not_editable', { kind, reason: entry.reason });
    if (this._graphs.has(id)) throw new ApiError(409, 'graph_exists');
    const graph = { id, context_graph_id: '', testbench_id: '', description: typeof description === 'string' ? description : '', nodes: [], edges: [] };
    if (kind !== 'workflow') graph.kind = kind;
    if (kind === 'context') Object.assign(graph, { categories: [], relations: [] });
    const rules = reportOf(graph);
    if (rules.length) throw new ApiError(422, 'rules_broken', { rules });
    const refused = recordRefusal(graph);
    if (refused) throw new ApiError(422, 'refused', { rule: refused.rule, detail: refused.detail });
    const version = this._put(id, graph, user);
    this._changes.set(`${id}\u0000${version}`, { from_version: null, kind: 'editor', author: user, time: this._entry(id, version).time, entries: [] });
    return { graph: id, kind, version };
  }
}
