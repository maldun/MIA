// The page's step trust action (G-V4.GRAPHAPI.CODE, TC-CODE-018, REQ-CODE-018): `stepActions` of graph_app/panel.js (pure) and the client call
// `trustStep` of graph_app/api.js (route 16 of IF-104 v5, A-260, A-269). Red until the page has both (D-742).
// Run: node --test tests/js/graph-step-trust-page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { httpApi } from '../../graph_app/api.js';
import * as panel from '../../graph_app/panel.js';

const OWNER = { user: 'anna', owner: true };
const SECOND = { user: 'ben', owner: false };
const CODE_INFO = { trust: 'untrusted', lifecycle: 'draft', reason: '', changed_since_trusted: false, code: true, step_trust: null };
const PLAIN_INFO = { trust: 'trusted', lifecycle: 'verified', reason: '', changed_since_trusted: false, code: false, step_trust: null };
const step = { id: 'C1', data: { type: 'transform', toolbox_id: 'code.python' } };
const plain = { id: 'T1', data: { type: 'transform', toolbox_id: 'check.number' } };

test('REQ-CODE-018: the owner sees one action on a selected code step, the second account none, a plain step none', () => {
  // Example: stepActions(C1, "processing", code info, owner) -> [["trust_step", "Trust this code"]]; the same for ben -> []; for the plain step T1 -> [].
  // Given the panel's pure function and the three cases
  assert.equal(typeof panel.stepActions, 'function', 'graph_app/panel.js has no stepActions yet');
  // When each is asked
  const owner = panel.stepActions(step, 'processing', CODE_INFO, OWNER);
  const second = panel.stepActions(step, 'processing', CODE_INFO, SECOND);
  const none = panel.stepActions(plain, 'processing', PLAIN_INFO, OWNER);
  // Then the owner has exactly one action named trust_step, the others none
  assert.equal(owner.length, 1);
  assert.equal(owner[0][0], 'trust_step');
  assert.deepEqual(second, []);
  assert.deepEqual(none, []);
  // And a data step and a missing answer of the account give none either
  assert.deepEqual(panel.stepActions({ id: 'D1', data: { type: 'data' } }, 'data', undefined, OWNER), []);
  assert.deepEqual(panel.stepActions(step, 'processing', CODE_INFO, undefined), []);
});

test('REQ-CODE-018: the action calls the trust route once, with the step in the body and the session', async () => {
  // Example: trustStep("a b", "C1") -> POST /api/v2/graphs/a%20b/trust-step {"step": "C1"}, credentials same-origin, JSON.
  // Given the client over a recording fetch
  const calls = [];
  const fetchFn = async (url, init) => { calls.push({ url, init }); return new Response(JSON.stringify({ graph: 'a b', step: 'C1', trusted: true }), { status: 200, headers: { 'Content-Type': 'application/json' } }); };
  const api = httpApi(fetchFn);
  assert.equal(typeof api.trustStep, 'function', 'graph_app/api.js has no trustStep yet');
  // When the action's call is made
  const answer = await api.trustStep('a b', 'C1');
  // Then one POST went to route 16 with the step and the session
  assert.equal(answer.trusted, true);
  assert.equal(calls.length, 1);
  assert.deepEqual([calls[0].init.method, calls[0].url, JSON.parse(calls[0].init.body), calls[0].init.credentials],
    ['POST', '/api/v2/graphs/a%20b/trust-step', { step: 'C1' }, 'same-origin']);
});
