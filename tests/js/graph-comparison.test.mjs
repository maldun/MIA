// The difference module (graph_app/comparison.js; G-V4.REPLAY T-04, REQ-GA-113, 129; page-interface-note.md section 1): the entries derive
// of graph_api_v2.py gives from one graph to another, in its order. Run: node --test tests/js/graph-comparison.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { difference } from '../../graph_app/comparison.js';

const G = () => ({ id: 'g', kind: 'workflow', description: 'd',
  nodes: [{ id: 'a', data: { type: 'data' } }, { id: 'b', data: { type: 'transform', toolbox_id: 't1' } }, { id: 'c', data: { type: 'data' } }],
  edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }, { id: 'e2', from: 'b', to: 'c', data: {} }] });
const short = (entries) => entries.map((e) => `${e.op} ${e.target}`);

test('the entries come in the order of derive', () => {
  // Example: e1 removed, c removed (with e2), d added, b changed, e3 added, the description changed ->
  // remove_connection e1, remove_step c, add_step d, change_step b, add_connection e3, change_header description
  const before = G();
  const after = { ...G(), description: 'new',
    nodes: [{ id: 'a', data: { type: 'data' } }, { id: 'b', data: { type: 'transform', toolbox_id: 't2' } }, { id: 'd', data: { type: 'data' } }],
    edges: [{ id: 'e3', from: 'b', to: 'd', data: {} }] };
  // When the difference is taken
  const got = difference(before, after);
  // Then the order is derive's
  assert.deepEqual(short(got), ['remove_connection e1', 'remove_step c', 'add_step d', 'change_step b', 'add_connection e3', 'change_header description']);
});

test('each entry carries its old and new content, a removed step its connections', () => {
  // Example: remove_step c before {type: data}, connections [{id: e2, from: b, to: c, data: {}}]; change_step b before t1 after t2
  const after = { ...G(), nodes: [{ id: 'a', data: { type: 'data' } }, { id: 'b', data: { type: 'transform', toolbox_id: 't2' } }], edges: [G().edges[0]] };
  const [removed, changed] = difference(G(), after);
  assert.deepEqual(removed, { op: 'remove_step', target: 'c', before: { type: 'data' }, after: null, reason: null,
    connections: [{ id: 'e2', from: 'b', to: 'c', data: {} }] });
  assert.deepEqual(changed, { op: 'change_step', target: 'b', before: { type: 'transform', toolbox_id: 't1' },
    after: { type: 'transform', toolbox_id: 't2' }, reason: null });
});

test('equal content gives no entry: key order, a missing data and the order of steps do not count', () => {
  // Example: b's data with its keys swapped, e1 without data, the steps reversed -> []
  const after = { ...G(), nodes: [...G().nodes].reverse().map((n) => (n.id === 'b' ? { id: 'b', data: { toolbox_id: 't1', type: 'transform' } } : n)),
    edges: [{ id: 'e1', from: 'a', to: 'b' }, G().edges[1]] };
  assert.deepEqual(difference(G(), after), []);
});

test('a changed connection and the header fields of a context graph', () => {
  // Example: e1 moved to a -> c: change_connection e1; a context graph whose budget changed: change_header budget
  const moved = { ...G(), edges: [{ id: 'e1', from: 'a', to: 'c', data: {} }, G().edges[1]] };
  assert.deepEqual(difference(G(), moved).map((e) => [e.op, e.target, e.before.to, e.after.to]), [['change_connection', 'e1', 'b', 'c']]);
  const ctx = { ...G(), kind: 'context', budget: 1 };
  assert.deepEqual(short(difference(ctx, { ...ctx, budget: 2 })), ['change_header budget']);
});

test('the graphs given are never changed', () => {
  // Example: G() before and after a difference to an empty graph -> unchanged
  const before = G();
  difference(before, { ...G(), nodes: [], edges: [] })[0].connections?.push('x');
  assert.deepEqual(before, G());
});
