// The copy form of G-V4.EDITPLUS T-05 (REQ-GA-149, 150, 151, 152): the client of route 14 and the words of the band and the refusals.
// Run: node --test tests/js/graph-copy-form.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { httpApi } from '../../graph_app/api.js';
import { copyDone, copyRefusal } from '../../graph_app/editor.js';

test('REQ-GA-149: copyStep sends POST .../copy-step {step, target, name, version} and answers route 14\'s body', async () => {
  // Example: copyStep('a b', {step: 's', target: 't', name: 'n', version: 4}) -> POST /api/v2/graphs/a%20b/copy-step with exactly that body.
  const calls = [];
  const fetchFn = async (url, init) => { calls.push({ url, init }); return new Response(JSON.stringify({ graph: 't', step: 'n', version: 3, changed: true }), { status: 200 }); };
  const answer = await httpApi(fetchFn).copyStep('a b', { step: 's', target: 't', name: 'n', version: 4 });
  assert.deepEqual(answer, { graph: 't', step: 'n', version: 3, changed: true });
  assert.equal(calls[0].url, '/api/v2/graphs/a%20b/copy-step');
  assert.equal(calls[0].init.method, 'POST');
  assert.deepEqual(JSON.parse(calls[0].init.body), { step: 's', target: 't', name: 'n', version: 4 });
});

test('REQ-GA-150: the band line names the step, the target, the copy and the target\'s new version', () => {
  // Example: ("step.write", {graph: plan.b, step: step.copy, version: 3}) -> Copied "step.write" into plan.b as "step.copy": plan.b is now version 3.
  assert.equal(copyDone('step.write', { graph: 'plan.b', step: 'step.copy', version: 3 }), 'Copied "step.write" into plan.b as "step.copy": plan.b is now version 3.');
});

test('REQ-GA-151: each refusal of route 14 is one sentence with its parts', () => {
  // Example: name_taken {name: n} -> names n; kinds_differ -> both kinds; same_graph -> "the same graph"; rules_broken -> rule and parts.
  const words = (status, code, detail) => copyRefusal('plan.b', { status, code, detail });
  assert.ok(words(409, 'name_taken', { name: 'n1' }).includes('"n1"'));
  assert.ok(words(422, 'same_graph', {}).includes('the same graph'));
  const kinds = words(422, 'kinds_differ', { from_kind: 'workflow', to_kind: 'context' });
  assert.ok(kinds.includes('workflow') && kinds.includes('context'));
  assert.ok(words(422, 'not_editable', { kind: 'demo', reason: 'no profile' }).includes('no profile'));
  assert.ok(words(422, 'unknown_kind', { kind: 'plan' }).includes('plan'));
  assert.ok(words(422, 'rules_broken', { rules: [{ rule: 'R1', text: 'x', parts: ['a', 'b'] }] }).includes('R1'));
  assert.ok(words(422, 'refused', { rule: 'R9', detail: 'why' }).includes('why'));
  assert.ok(words(404, 'not_found', {}).includes('not found'));
  assert.ok(words(500, null, {}).includes('500'));
});

test('REQ-GA-152: a hostile ID is only text in the words', () => {
  // Example: an ID with markup comes back unchanged inside the sentence (the page puts it in with textContent).
  const hostile = '<img src=x onerror=alert(1)> step "quoted" & more';
  assert.ok(copyRefusal('plan.b', { status: 409, code: 'name_taken', detail: { name: hostile } }).includes(hostile));
  assert.ok(copyDone(hostile, { graph: 'plan.b', step: hostile, version: 2 }).includes(hostile));
});
