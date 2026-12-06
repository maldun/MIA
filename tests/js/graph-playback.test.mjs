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

// ---- spans over several versions (T-03, REQ-GA-104 to 111, D-697)
const T = (t) => ({ type: 'transform', toolbox_id: t });
const withB = (g, t) => ({ ...g, nodes: [g.nodes[0], { id: 'b', data: T(t) }] });
const changeB = (n, from, to) => ({ ...entry('change_step', 'b', T(from), T(to)), n });
const editor = (version, entries) => ({ version, kind: 'editor', from_version: version - 1, entries });
const show = (steps) => steps.map((s) => (s.kind === 'jump' ? `jump ${s.version} ${s.jump}` : `entry ${s.version}.${s.n}`));
/** versions 1 to 5: b's tool t1 .. t3 by records 2 and 3; 4 kept before the record (tool t9); 5 restores version 1 */
const CONTENTS = { 1: G(), 2: withB(G(), 't2'), 3: withB(G(), 't3'), 4: withB(G(), 't9'), 5: G() };
const RECORDS = [{ version: 1, kind: 'before_the_record', entries: [] }, editor(2, [changeB(1, 't1', 't2')]), editor(3, [changeB(1, 't2', 't3')]),
  { version: 4, kind: 'before_the_record', entries: [] }, { version: 5, kind: 'restore', entries: [{ n: 1, op: 'restore', target: 1, before: null, after: null }] }];

test('a span chains the records of every version after From up to To, each boundary checked (REQ-GA-104, 110)', () => {
  // Example: 1 -> 3 -> steps 2.1, 3.1; boundaries 2 and 3 identical; the last graph is version 3
  const { steps, boundaries } = playSpan({ records: RECORDS, contents: CONTENTS, from: 1, to: 3 });
  assert.deepEqual(show(steps), ['entry 2.1', 'entry 3.1']);
  assert.deepEqual(boundaries, [{ version: 2, identical: true }, { version: 3, identical: true }]);
  assert.deepEqual(steps[1].graph, CONTENTS[3]);
});

test('a version kept before the record and a restore are one named jump each, to the kept content (REQ-GA-106, 107)', () => {
  // Example: 3 -> 5 -> jump 4 before_the_record (graph = version 4), jump 5 restore naming version 1 (graph = version 5); both boundaries identical
  const { steps, boundaries } = playSpan({ records: RECORDS, contents: CONTENTS, from: 3, to: 5 });
  assert.deepEqual(show(steps), ['jump 4 before_the_record', 'jump 5 restore']);
  assert.deepEqual([steps[0].graph, steps[1].graph], [CONTENTS[4], CONTENTS[5]]);
  assert.equal(steps[1].restored, 1);
  assert.deepEqual(boundaries, [{ version: 4, identical: true }, { version: 5, identical: true }]);
});

test('an entry that does not fit is a mismatch jump to its version, the rest of that record skipped, the span going on (REQ-GA-109, D-697)', () => {
  // Example: record 2 = [2.1 b t1 -> t2, 2.2 b from t7 (stale), 2.3 b t2 -> t4]: steps 2.1, jump 2 mismatch (n 2, change_step b), 3.1;
  // boundary 2 identical after the jump (D-842), 3 identical; no second jump at version 2
  const records = [editor(2, [changeB(1, 't1', 't2'), changeB(2, 't7', 't8'), changeB(3, 't2', 't4')]), editor(3, [changeB(1, 't2', 't3')])];
  const { steps, boundaries } = playSpan({ records, contents: CONTENTS, from: 1, to: 3 });
  assert.deepEqual(show(steps), ['entry 2.1', 'jump 2 mismatch', 'entry 3.1']);
  assert.deepEqual([steps[1].n, steps[1].op, steps[1].target], [2, 'change_step', 'b']);
  assert.deepEqual(steps[1].graph, CONTENTS[2]);
  assert.deepEqual(boundaries, [{ version: 2, identical: true }, { version: 3, identical: true }]);
});

test('a boundary that is not identical is a differs jump to the kept version, and the span goes on from it (REQ-GA-110, 111)', () => {
  // Example: record 2 without entries though version 2 changed b: no entry step, jump 2 differs (graph = version 2), 3.1; boundary 2 false
  const records = [editor(2, []), editor(3, [changeB(1, 't2', 't3')])];
  const { steps, boundaries } = playSpan({ records, contents: CONTENTS, from: 1, to: 3 });
  assert.deepEqual(show(steps), ['jump 2 differs', 'entry 3.1']);
  assert.deepEqual(steps[0].graph, CONTENTS[2]);
  assert.deepEqual(boundaries, [{ version: 2, identical: false }, { version: 3, identical: true }]);
});

test('a description left unchanged by the entries is a boundary that differs (REQ-GA-110: header fields included)', () => {
  // Example: version 2 = version 1 with description "e", record 2 empty -> jump 2 differs
  const contents = { 1: G(), 2: { ...G(), description: 'e' } };
  const { steps, boundaries } = playSpan({ records: [editor(2, [])], contents, from: 1, to: 2 });
  assert.deepEqual([show(steps), boundaries], [['jump 2 differs'], [{ version: 2, identical: false }]]);
});
