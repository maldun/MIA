// Pure helpers of the builder's additions to the editor (G-V4.BUILDER T-08, REQ-GA-201, 205, 206, 207): confirming, source and original, who confirmed.
// node --test tests/js/graph-edit-proposed.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { confirmProposed, proposedCount, sourceOf, confirmedIn } from '../../graph_app/edit-model.js';

const mark = { run: 'b1', document: 'doc.md', sha256: 'x', passages: ['A is here.', 'A again.'], original: { name: 'A' } };
const graph = () => ({ description: null, edges: [], nodes: [{ id: 'a', data: { type: 'item', name: 'A', proposed: mark } },
  { id: 'b', data: { type: 'item', name: 'B', proposed: mark } }, { id: 'c', data: { type: 'item', name: 'C' } }] });

test('REQ-GA-201: confirming two of three removes the mark of those and records one change_step each', () => {
  const g = graph();
  const done = confirmProposed(g, ['a', 'c']);
  assert.equal(proposedCount(done.graph), 1);
  assert.deepEqual(done.entries.map((e) => [e.op, e.target, Boolean(e.before.proposed), Boolean(e.after.proposed)]), [['change_step', 'a', true, false]]);
  assert.equal(proposedCount(g), 2, 'the graph handed in is untouched');
  assert.equal(confirmProposed(g, ['c']), null);
});

test('REQ-GA-207: confirming all removes every mark', () => {
  assert.equal(proposedCount(confirmProposed(graph()).graph), 0);
});

test('REQ-GA-205: the source lists document and passages (the list of the mark, A-303); a changed field names its original', () => {
  const data = { type: 'item', name: 'A renamed', proposed: mark };
  assert.deepEqual(sourceOf(data), { document: 'doc.md', passages: ['A is here.', 'A again.'], passageMatch: [], changed: [{ name: 'name', original: 'A' }] });
  assert.deepEqual(sourceOf({ name: 'A', proposed: { document: 'd', passages: ['p'], original: { name: 'A', kind: 'item' } } }).changed, []);
  assert.equal(sourceOf({ name: 'A' }), null);
});

test('REQ-GA-206: the newest record that removed the mark names who and when', () => {
  const entry = (target, proposed) => ({ op: 'change_step', target, before: { proposed: true }, after: proposed ? { proposed: true } : {} });
  const records = [{ author: 'anna', time: 't1', entries: [entry('a', false)] }, { author: 'maldun', time: 't2', entries: [entry('a', false)] }];
  assert.deepEqual(confirmedIn(records, 'a'), { by: 'maldun', at: 't2' });
  assert.equal(confirmedIn(records, 'b'), null);
  assert.equal(confirmedIn(null, 'a'), null);
});

test('REQ-GA-209: confirm all clears a marked connection between items already confirmed (a graph saved before REQ-GA-209)', () => {
  const g = { description: null, nodes: [{ id: 'a', data: { type: 'item', name: 'A' } }, { id: 'b', data: { type: 'item', name: 'B' } }],
    edges: [{ id: 'e', from: 'a', to: 'b', data: { relation: 'r', proposed: mark } }] };
  const done = confirmProposed(g);
  assert.ok(done, 'nothing confirmed');
  assert.equal(done.graph.edges[0].data.proposed, undefined);
  assert.equal(done.entries.length, 1);
});
