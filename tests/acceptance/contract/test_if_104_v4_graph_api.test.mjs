// IF-104 v4, create a graph and the limits for the page, on their HTTP routes (amendment A-400, G-V4.CTXQUALITY S1b): the cases of
// test_if_104_v4_graph_api.py (golden 18, 19, 20; TC-IF-104-36 to 38), spoken over fetch as the page speaks, against the JavaScript mock of v4.
// The real provider is checked over HTTP by the Python suite on the file store and on PostgreSQL, so the [real] cases here skip with that reason.
// Beyond the Python suite: the guard of a foreign Origin (403 bad_origin) and the rules refusal of an added kind (mock only, TR-CTQ-021).
// Protected after the plan gate. Accounts: anna is the owner, ben a second account (the guest).
// Run with: node --test "tests/acceptance/contract/test_if_104_v4_graph_api.test.mjs"
import test from 'node:test';
import assert from 'node:assert/strict';
import { GraphApiV4Mock } from '../../helpers/mocks/if_104_v4_graph_api.mjs';

const REAL = 'real side: tests/acceptance/contract/test_if_104_v4_graph_api.py runs these cases over HTTP on the real provider (files and PostgreSQL)';

function each(name, body) {
  test(`${name} [mock]`, () => body(new GraphApiV4Mock()));
  test(`${name} [real]`, { skip: REAL }, () => {});
}

/** cp2.multi, a workflow graph (the golden store's graph with four versions; version n names the tool t<n>) */
function small(id, tool) {
  return {
    id, context_graph_id: 'ctx', testbench_id: 'tb', description: 'a small workflow',
    nodes: [{ id: 'var.in', data: { type: 'data', value: 'x' } }, { id: 'step.write', data: { type: 'transform', toolbox_id: tool } }, { id: 'var.out', data: { type: 'data' } }],
    edges: [{ id: 'e1', from: 'var.in', to: 'step.write', data: {} }, { id: 'e2', from: 'step.write', to: 'var.out', data: {} }],
  };
}

const enc = encodeURIComponent;
const G = (id, rest = '') => `/api/v2/graphs/${enc(id)}${rest}`;

async function call(api, method, path, sent, extra = {}) {
  const init = { method, credentials: 'same-origin', ...extra };
  if (sent !== undefined) init.headers = { 'Content-Type': 'application/json', ...(extra.headers ?? {}) }, init.body = JSON.stringify(sent);
  const response = await api.fetch(path, init);
  return { status: response.status, body: await response.json() };
}

const login = (api, user) => call(api, 'POST', '/api/login', { user, password: `pw-${user}` });
const create = (api, sent, extra) => call(api, 'POST', '/api/v2/graphs', sent, extra);
const ids = async (api) => (await call(api, 'GET', '/api/v2/graphs')).body.map((g) => g.id);

/** the part of the golden store that these cases need: cp2.multi with four versions (the full golden store is the v3 suite's) */
function goldenStore(api) {
  for (const [n, author] of [[1, 'anna'], [2, 'ben'], [3, 'anna'], [4, 'ben']]) api.seed(small('cp2.multi', `t${n}`), author);
}

// mark.req("IF-104", "REQ-API-105", "REQ-API-106", "REQ-API-110")
each('TC-IF-104-36 golden 18: create an empty graph as version 1; an ID in use is a 409', async (api) => {
  // Given the golden store and anna, the owner
  goldenStore(api);
  await login(api, 'anna');
  // When anna creates tester1 (context), then fresh.wf (workflow, with a description)
  const made = await create(api, { id: 'tester1', kind: 'context' });
  const wf = await create(api, { id: 'fresh.wf', kind: 'workflow', description: 'made for a test' });
  // Then both are version 1 and the answer names graph, kind and version
  assert.deepEqual([made.status, made.body], [200, { graph: 'tester1', kind: 'context', version: 1 }]);
  assert.deepEqual([wf.status, wf.body], [200, { graph: 'fresh.wf', kind: 'workflow', version: 1 }]);
  // And tester1 reads as version 1 (also the newest) of kind context, with no steps and no connections and an empty header
  const shown = (await call(api, 'GET', G('tester1'))).body;
  assert.deepEqual([shown.version, shown.current], [1, 1]);
  assert.deepEqual([shown.graph.kind, shown.graph.nodes, shown.graph.edges, shown.graph.categories, shown.graph.relations], ['context', [], [], [], []]);
  // And fresh.wf has no steps and the description sent
  const flow = (await call(api, 'GET', G('fresh.wf'))).body.graph;
  assert.deepEqual([flow.nodes, flow.edges, flow.description], [[], [], 'made for a test']);
  // And the list names tester1 with its kind and zero counts
  const listed = (await call(api, 'GET', '/api/v2/graphs')).body.find((g) => g.id === 'tester1');
  assert.deepEqual([listed.kind, listed.version, listed.steps, listed.connections], ['context', 1, 0, 0]);
  // And its record has one item: version 1, kind editor, by anna, no entries, from_version null
  const items = (await call(api, 'GET', G('tester1', '/changes'))).body;
  assert.equal(items.length, 1);
  assert.deepEqual([items[0].version, items[0].kind, items[0].author, items[0].entries], [1, 'editor', 'anna', []]);
  assert.strictEqual(items[0].from_version, null);
  // When anna posts tester1 again and cp2.multi (four versions)
  const again = await create(api, { id: 'tester1', kind: 'context' });
  const taken = await create(api, { id: 'cp2.multi', kind: 'workflow' });
  // Then both are 409 graph_exists and the stored graphs keep their versions
  assert.deepEqual([again.status, again.body, taken.status, taken.body], [409, { error: 'graph_exists' }, 409, { error: 'graph_exists' }]);
  assert.equal((await call(api, 'GET', G('cp2.multi'))).body.version, 4);
  assert.equal((await call(api, 'GET', G('tester1'))).body.version, 1);
  // When anna saves tester1 with a new description (version 2) and posts it a third time
  const saved = await call(api, 'PUT', G('tester1'), { graph: { description: 'now with text', nodes: [], edges: [] }, expected_version: 1 });
  const third = await create(api, { id: 'tester1', kind: 'context' });
  // Then it is version 2, still 409, and the version stays 2
  assert.deepEqual([saved.body.version, saved.body.changed], [2, true]);
  assert.deepEqual([third.status, third.body.error, (await call(api, 'GET', G('tester1'))).body.version], [409, 'graph_exists', 2]);
});

// mark.req("IF-104", "REQ-API-107", "REQ-API-108")
each('TC-IF-104-37 golden 19: a bad ID, an unknown kind, a guest and no session are refused in the contract\'s order and write nothing', async (api) => {
  // Given the golden store, anna the owner
  goldenStore(api);
  await login(api, 'anna');
  const before = await ids(api);
  // When anna posts each bad ID with the kind context (A-408: outside the safe character set too: a space, non-ASCII, a NUL, a lone surrogate, which JSON carries as the escape "\ud800")
  const bad = ['', 'a/b', '.', '..', 'x/..', 'a b', ' ', '\u00e4', 'a\u0000b', '\ud800', 'a'.repeat(65), 123];
  for (const id of bad) {
    const refused = await create(api, { id, kind: 'context' });
    // Then each is 422 invalid with detail id
    assert.deepEqual([refused.status, refused.body], [422, { error: 'invalid', detail: 'id' }], `ID ${JSON.stringify(id)}`);
  }
  // When anna posts the kinds plan, nonsense and a kind that is not a text
  const plan = await create(api, { id: 'k1', kind: 'plan' });
  const nonsense = await create(api, { id: 'k1', kind: 'nonsense' });
  const noText = await create(api, { id: 'k1', kind: 7 });
  // Then the two kinds are 422 unknown_kind naming the kind, the third is 422 invalid with detail kind
  assert.deepEqual([plan.status, plan.body, nonsense.status, nonsense.body], [422, { error: 'unknown_kind', kind: 'plan' }, 422, { error: 'unknown_kind', kind: 'nonsense' }]);
  assert.deepEqual([noText.status, noText.body], [422, { error: 'invalid', detail: 'kind' }]);
  // And the order: the ID before the kind, the kind before an ID in use
  assert.equal((await create(api, { id: '..', kind: 'plan' })).body.error, 'invalid');
  assert.equal((await create(api, { id: 'cp2.multi', kind: 'plan' })).body.error, 'unknown_kind');
  // When a foreign Origin posts a good ID
  const foreign = await create(api, { id: 'g1', kind: 'context' }, { headers: { Origin: 'https://evil.example' } });
  assert.deepEqual([foreign.status, foreign.body], [403, { error: 'bad_origin' }]);
  // When ben (guest) and a request without a session post a good ID
  await login(api, 'ben');
  const guest = await create(api, { id: 'g1', kind: 'context' });
  const nobody = await create(api, { id: 'g1', kind: 'context' }, { credentials: 'omit' });
  // Then 403 not_owner and 401 unauthenticated
  assert.deepEqual([guest.status, guest.body, nobody.status, nobody.body], [403, { error: 'not_owner' }, 401, { error: 'unauthenticated' }]);
  // And nothing was written: the list is as before
  await login(api, 'anna');
  assert.deepEqual(await ids(api), before);
  // When anna posts the IDs on the edge that are allowed: 64 times a, a..b, a_b and a:b
  const allowed = ['a'.repeat(64), 'a..b', 'a_b', 'a:b'];
  const edge = [];
  for (const id of allowed) edge.push(await create(api, { id, kind: 'context' }));
  // Then all are created as version 1
  assert.deepEqual(edge.map((e) => [e.status, e.body.version]), allowed.map(() => [200, 1]));
  assert.deepEqual((await ids(api)).sort(), [...before, ...allowed].sort());
});

// mark.req("IF-104", "REQ-API-112")
each('TC-IF-104-38 golden 20: route 1 carries the label limit for every account', async (api) => {
  // Given the golden store and both accounts
  goldenStore(api);
  // When each asks who they are
  const answers = [];
  for (const user of ['anna', 'ben']) { await login(api, user); answers.push((await call(api, 'GET', '/api/v2/me')).body); }
  // Then route 1 has user, owner and limits, with the default label limit of 50
  for (const answer of answers) {
    assert.deepEqual(Object.keys(answer).sort(), ['limits', 'owner', 'user']);
    assert.deepEqual(answer.limits, { label_chars: 50 });
  }
  assert.deepEqual(answers.map((a) => a.owner), [true, false]);
});

// mark.req("IF-104", "REQ-API-109")
test('create refuses a kind whose empty graph breaks a rule as a save does, and writes nothing (mock only: the real registry has no such kind)', async () => {
  // Given the v4 mock with the kind strict, editable, whose rule needs_a_step fails on an empty graph, and anna
  const api = new GraphApiV4Mock();
  api.registry.strict = { rules: ['needs_a_step'], runs: false };
  api.profiles.strict = { editable: true, node_types: [], connection_fields: [] };
  api.registry.fixed = { rules: [], runs: false };
  api.profiles.fixed = { editable: false, reason: 'not for the editor', node_types: [], connection_fields: [] };
  goldenStore(api);
  await login(api, 'anna');
  // When anna creates a graph of kind fixed (not editable)
  const locked = await create(api, { id: 's0', kind: 'fixed' });
  // Then 422 not_editable with the kind and the reason, and the graph does not exist
  assert.deepEqual([locked.status, locked.body], [422, { error: 'not_editable', kind: 'fixed', reason: 'not for the editor' }]);
  assert.ok(!(await ids(api)).includes('s0'));
});
