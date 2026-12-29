// The page's client of the editor's routes of IF-104 v3 (graph_app/api.js, G-V4.EDIT T-04, page-interface-note.md section 1): kinds, check,
// save and restore. Run: node --test tests/js/graph-api-edit.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { httpApi } from '../../graph_app/api.js';

/** a fetch that records each call and answers `status` with `body` */
function recording(status = 200, body = {}) {
  const calls = [];
  const fetchFn = async (url, init) => {
    calls.push({ url, init });
    return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  };
  return { calls, fetchFn };
}

test('REQ-GA-061, REQ-GA-065: check, save and restore send JSON bodies with the session, to the routes of IF-104', async () => {
  // Example: check('a b', g) -> POST /api/v2/graphs/a%20b/check {graph}; save -> PUT /graphs/a%20b {graph, expected_version, changes};
  // restore -> POST /graphs/a%20b/restore {version, reason}; each with credentials same-origin and Content-Type application/json.
  // Given the client over a recording fetch
  const { calls, fetchFn } = recording(200, { rules: [] });
  const api = httpApi(fetchFn);
  const graph = { description: null, nodes: [], edges: [] };
  // When the three writes are sent
  assert.deepEqual(await api.check('a b', graph), { rules: [] });
  await api.save('a b', { graph, expected_version: 4, changes: [] });
  await api.restore('a b', 2, null);
  // Then each went to its route with its method and body, the session and the JSON type
  assert.deepEqual(calls.map((c) => [c.init.method, c.url, JSON.parse(c.init.body)]), [
    ['POST', '/api/v2/graphs/a%20b/check', { graph }],
    ['PUT', '/api/v2/graphs/a%20b', { graph, expected_version: 4, changes: [] }],
    ['POST', '/api/v2/graphs/a%20b/restore', { version: 2, reason: null }],
  ]);
  for (const c of calls) {
    assert.equal(c.init.credentials, 'same-origin');
    assert.equal(c.init.headers['Content-Type'], 'application/json');
  }
});

test('REQ-GA-066: a refused write rejects with status, code and the rest of the answer', async () => {
  // Example: 409 {error: conflict, current: 5} -> rejects {status: 409, code: conflict, detail: {current: 5}}.
  // Given the client over a fetch answering 409 conflict
  const api = httpApi(recording(409, { error: 'conflict', current: 5 }).fetchFn);
  // When a save is sent
  // Then it rejects with the refusal
  await assert.rejects(api.save('g', { graph: {}, expected_version: 4, changes: [] }), (err) => {
    assert.deepEqual(err, { status: 409, code: 'conflict', detail: { current: 5 } });
    return true;
  });
});

test('REQ-GA-056: kinds reads route 12', async () => {
  // Example: kinds() -> GET /api/v2/kinds.
  // Given the client over a recording fetch
  const { calls, fetchFn } = recording(200, { kinds: {}, unknown_reason: 'x' });
  // When the kinds are asked
  const answer = await httpApi(fetchFn).kinds();
  // Then route 12 was read with a GET
  assert.deepEqual(answer, { kinds: {}, unknown_reason: 'x' });
  assert.equal(calls[0].url, '/api/v2/kinds');
  assert.equal(calls[0].init?.method ?? 'GET', 'GET');
});

test('REQ-GA-075: toolbox reads route 13', async () => {
  // Example: toolbox() -> GET /api/v2/toolbox, the list of entries as answered.
  // Given the client over a recording fetch answering one entry
  const entry = { id: 'a.one', trust: 'trusted', lifecycle: 'tested', controller: false };
  const { calls, fetchFn } = recording(200, [entry]);
  // When the toolbox is asked
  const answer = await httpApi(fetchFn).toolbox();
  // Then route 13 was read with a GET and its answer handed back
  assert.deepEqual(answer, [entry]);
  assert.equal(calls[0].url, '/api/v2/toolbox');
  assert.equal(calls[0].init?.method ?? 'GET', 'GET');
});
