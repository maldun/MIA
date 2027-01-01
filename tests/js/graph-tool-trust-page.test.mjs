// The page's action that trusts the code tool (G-V4.GRAPHAPI.CODE, TC-CODE-023, REQ-CODE-023, D-747, A-422): `toolActions` of graph_app/panel.js
// (pure, beside `stepActions`, whose one action stays as TC-CODE-018 has it) and the client call `trustTool` of graph_app/api.js (route 18 of IF-104 v5).
// Run: node --test tests/js/graph-tool-trust-page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { httpApi } from '../../graph_app/api.js';
import * as panel from '../../graph_app/panel.js';

const OWNER = { user: 'anna', owner: true };
const SECOND = { user: 'ben', owner: false };
const info = (trust, code = true) => ({ trust, lifecycle: 'tested', reason: '', changed_since_trusted: false, code, step_trust: null });
const step = { id: 'C1', data: { type: 'transform', toolbox_id: 'code.python' } };
const other = { id: 'C2', data: { type: 'transform', toolbox_id: 'import.demo' } };

test('REQ-CODE-023: the owner sees the tool action on a code step while the code tool is untrusted, nobody else and on no other tool', () => {
  // Example: toolActions(C1, "processing", untrusted, owner) -> [["trust_tool", text]]; tool trusted -> []; ben -> []; the tool import.demo -> [].
  // Given the panel's pure function
  assert.equal(typeof panel.toolActions, 'function', 'graph_app/panel.js has no toolActions yet');
  // When the owner selects a code step whose code tool is untrusted
  const shown = panel.toolActions(step, 'processing', info('untrusted'), OWNER);
  // Then there is exactly one action, named trust_tool, with a text
  assert.equal(shown.length, 1);
  assert.equal(shown[0][0], 'trust_tool');
  assert.ok(typeof shown[0][1] === 'string' && shown[0][1].length > 0);
  // And none for a trusted tool, a second account, another tool, a plain step, a data step and a missing account
  assert.deepEqual(panel.toolActions(step, 'processing', info('trusted'), OWNER), []);
  assert.deepEqual(panel.toolActions(step, 'processing', info('untrusted'), SECOND), []);
  assert.deepEqual(panel.toolActions(other, 'processing', info('untrusted'), OWNER), []);
  assert.deepEqual(panel.toolActions(step, 'processing', info('untrusted', false), OWNER), []);
  assert.deepEqual(panel.toolActions({ id: 'D1', data: { type: 'data' } }, 'data', undefined, OWNER), []);
  assert.deepEqual(panel.toolActions(step, 'processing', info('untrusted'), undefined), []);
});

test('REQ-CODE-023: the action calls the route of the code tool once, with the session', async () => {
  // Example: trustTool("code.python") -> POST /api/v2/toolbox/code.python/trust {}, credentials same-origin.
  // Given the client over a recording fetch
  const calls = [];
  const fetchFn = async (url, init) => { calls.push({ url, init }); return new Response(JSON.stringify({ id: 'code.python', trust: 'trusted', by: 'anna' }), { status: 200, headers: { 'Content-Type': 'application/json' } }); };
  const api = httpApi(fetchFn);
  assert.equal(typeof api.trustTool, 'function', 'graph_app/api.js has no trustTool yet');
  // When the action's call is made
  const answer = await api.trustTool('code.python');
  // Then one POST went to route 18 with the session
  assert.equal(answer.trust, 'trusted');
  assert.equal(calls.length, 1);
  assert.deepEqual([calls[0].init.method, calls[0].url, JSON.parse(calls[0].init.body), calls[0].init.credentials],
    ['POST', '/api/v2/toolbox/code.python/trust', {}, 'same-origin']);
});
