// The playback module (graph_app/playback.js; G-V4.REPLAY T-02, REQ-GA-097, 098, 108; page-interface-note.md section 1): an entry played as
// apply_change of graph_api_v2.py plays it, and the steps of a span of one version. Run: node --test tests/js/graph-playback.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { applyEntry, playSpan } from '../../graph_app/playback.js';

const G = () => ({ id: 'g', kind: 'workflow', description: 'd',
  nodes: [{ id: 'a', data: { type: 'data', value: 1 } }, { id: 'b', data: { type: 'transform', toolbox_id: 't1' } }],
  edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }] });
const entry = (op, target, before, after) => ({ n: 1, op, target, before, after, reason: null });

test('each operation plays as apply_change plays it', () => {
  // Example: add_step c; change_step b to t2; remove_step a (with e1); add_connection e2 b -> c; change_connection e1's data; remove_connection e1
  const g = G();
  assert.deepEqual(applyEntry(g, entry('add_step', 'c', null, { type: 'data' })).nodes.map((n) => n.id), ['a', 'b', 'c']);
  assert.deepEqual(applyEntry(g, entry('change_step', 'b', { type: 'transform', toolbox_id: 't1' }, { type: 'transform', toolbox_id: 't2' })).nodes[1],
    { id: 'b', data: { type: 'transform', toolbox_id: 't2' } });
  const removed = applyEntry(g, entry('remove_step', 'a', { type: 'data', value: 1 }, null));
  assert.deepEqual([removed.nodes.map((n) => n.id), removed.edges], [['b'], []]);
  assert.deepEqual(applyEntry(g, entry('add_connection', 'e2', null, { from: 'b', to: 'a', data: {} })).edges[1], { id: 'e2', from: 'b', to: 'a', data: {} });
  assert.deepEqual(applyEntry(g, entry('change_connection', 'e1', { from: 'a', to: 'b', data: {} }, { from: 'a', to: 'b', data: { role: 'order' } })).edges,
    [{ id: 'e1', from: 'a', to: 'b', data: { role: 'order' } }]);
  assert.deepEqual(applyEntry(g, entry('remove_connection', 'e1', { from: 'a', to: 'b', data: {} }, null)).edges, []);
  assert.equal(applyEntry(g, entry('change_header', 'description', 'd', 'new')).description, 'new');
});

test('an entry that does not fit is refused, its before included, and the graph given is never changed', () => {
  // Example: change_step b from t9 (stale), add_step a (exists), remove_connection e9 (missing), change_header categories (not a workflow
  // header field), change_header description from 'x' (stale), add_step c with a before -> each throws; G() unchanged.
  const g = G();
  for (const e of [entry('change_step', 'b', { type: 'transform', toolbox_id: 't9' }, {}), entry('add_step', 'a', null, {}),
    entry('remove_connection', 'e9', { from: 'a', to: 'b', data: {} }, null), entry('change_header', 'categories', null, ['x']),
    entry('change_header', 'description', 'x', 'y'), entry('add_step', 'c', { type: 'data' }, { type: 'data' }), entry('restore', 1, null, null)]) {
    assert.throws(() => applyEntry(g, e), Error, `${e.op} ${e.target}`);
  }
  applyEntry(g, entry('change_step', 'b', { type: 'transform', toolbox_id: 't1' }, { type: 'transform', toolbox_id: 't2' }));
  assert.deepEqual(g, G());
});

test('a before compares as JSON values: the order of keys does not matter, and a missing data is {}', () => {
  // Example: change_step b with before {toolbox_id, type} fits; a connection stored without data fits before {from, to, data: {}}
  const g = { ...G(), edges: [{ id: 'e1', from: 'a', to: 'b' }] };
  assert.doesNotThrow(() => applyEntry(g, entry('change_step', 'b', { toolbox_id: 't1', type: 'transform' }, {})));
  assert.doesNotThrow(() => applyEntry(g, entry('remove_connection', 'e1', { to: 'b', from: 'a', data: {} }, null)));
});

test('a context graph takes change_header of its header fields', () => {
  // Example: kind context, categories ['a'] -> ['a', 'b']
  const g = { ...G(), kind: 'context', categories: ['a'] };
  assert.deepEqual(applyEntry(g, entry('change_header', 'categories', ['a'], ['a', 'b'])).categories, ['a', 'b']);
});

test('playSpan over one version: the steps of its entries in the order of n, each with the played graph', () => {
  // Example: from 1 to 2, record of version 2 with entries n 2 (description) and n 1 (change_step b) -> steps 2.1, 2.2; the graph of 2.2
  // holds both; boundary of version 2 identical when the content of version 2 is the played graph
  const v1 = G();
  const t2 = { type: 'transform', toolbox_id: 't2' };
  const v2 = { ...G(), description: 'e', nodes: [v1.nodes[0], { id: 'b', data: t2 }] };
  const records = [{ version: 2, kind: 'editor', from_version: 1, entries: [
    { ...entry('change_header', 'description', 'd', 'e'), n: 2 }, entry('change_step', 'b', v1.nodes[1].data, t2)] }];
  const { steps, boundaries } = playSpan({ records, contents: { 1: v1, 2: v2 }, from: 1, to: 2 });
  assert.deepEqual(steps.map((s) => [s.kind, s.version, s.n, s.op, s.target]), [['entry', 2, 1, 'change_step', 'b'], ['entry', 2, 2, 'change_header', 'description']]);
  assert.deepEqual(steps[0].graph.nodes[1].data, t2);
  assert.equal(steps[0].graph.description, 'd');
  assert.equal(steps[1].graph.description, 'e');
  assert.deepEqual(boundaries, [{ version: 2, identical: true }]);
  assert.deepEqual(v1, G(), 'the start content was changed');
});

test('until the jumps of T-03, a span ends at the first entry that does not fit, without an error', () => {
  // Example: from 1 to 2 where version 2's first entry changes b from t9 (stale) -> no step, no boundary, nothing thrown
  const records = [{ version: 2, kind: 'editor', from_version: 1, entries: [entry('change_step', 'b', { type: 'transform', toolbox_id: 't9' }, {})] }];
  assert.deepEqual(playSpan({ records, contents: { 1: G() }, from: 1, to: 2 }), { steps: [], boundaries: [] });
});
