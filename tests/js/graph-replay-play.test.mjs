// Playback step by step in the replay part (graph_app/replay.js with playback.js and the viewer's drawPlayed; G-V4.REPLAY T-02, REQ-GA-097 to
// 102, D-702, page-interface-note.md sections 1 to 3). Run: node --test tests/js/graph-replay-play.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { createReplay } from '../../graph_app/replay.js';

const STEP = (id, value) => ({ id, data: { type: 'data', value } });
const V1 = { id: 'g', kind: 'workflow', description: 'old', nodes: [STEP('a', 1), STEP('b', 2)], edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }] };
const ENTRIES = [
  { n: 1, op: 'add_step', target: 'c', before: null, after: { type: 'data', value: 3 }, reason: null },
  { n: 2, op: 'remove_step', target: 'b', before: { type: 'data', value: 2 }, after: null, reason: null },
  { n: 3, op: 'change_header', target: 'description', before: 'old', after: 'new', reason: null },
  { n: 4, op: 'change_step', target: 'a', before: { type: 'data', value: 1 }, after: { type: 'data', value: 9 }, reason: null },
];
const V2 = { ...V1, description: 'new', nodes: [STEP('a', 9), STEP('c', 3)], edges: [] };
const RECORDS = [{ version: 1, kind: 'before_the_record', author: 'anna', time: 't1', entries: [] },
  { version: 2, kind: 'editor', from_version: 1, author: 'anna', time: 't2', entries: ENTRIES }];

/** the viewer and the replay part over a stand-in api and a drawing that records what it is handed */
function page({ first = V1, second = V2, records = RECORDS } = {}) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => ({ graph: structuredClone((n ?? 2) === 1 ? first : second), version: n ?? 2, current: 2, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: null }), versions: async () => [1, 2].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: async () => structuredClone(records) };
  const makeDrawing = () => ({ show(data) { shows.push(structuredClone(data)); }, setOptions() {}, positions: () => ({}), onDragEnd() {}, onSelect() {},
    setConnecting() {}, onConnect() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const replay = createReplay({ document: doc, viewer, api });
  return { root, viewer, replay, api, last: () => shows.at(-1) };
}
async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }
async function started(graphs) {
  const p = page(graphs);
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  p.press = async (id, times = 1) => { for (let i = 0; i < times; i += 1) { p.root.querySelector(id).click(); await settle(); } };
  await p.press('#replay-start');
  return p;
}
const ids = (data) => [data.nodes.map((n) => n.id).sort(), data.edges.map((e) => e.id).sort()];
const marked = (data) => [...data.nodes.filter((n) => n.change).map((n) => [n.id, n.change, n.label]), ...data.edges.filter((e) => e.change).map((e) => [e.id, e.change, e.label])];

test('Start draws the start version and says how many steps lead to the end version (REQ-GA-097)', async () => {
  // Example: From 1, To 2 -> state().graph = version 1, the drawing a, b, e1, the line "4 steps from version 1 to version 2"
  const { root, replay, last } = await started();
  assert.deepEqual(replay.state().graph, V1);
  assert.deepEqual(ids(last()), [['a', 'b'], ['e1']]);
  assert.deepEqual(marked(last()), []);
  assert.equal(root.querySelector('[data-replay-line]').textContent, '4 steps from version 1 to version 2');
});

test('Forward marks the changed part with its word in the label; a removed step stays drawn one step (REQ-GA-098, 100, D-702)', async () => {
  // Example: after 1 c added; after 2 b drawn and marked removed (state().graph without b); after 3 b gone, no mark; after 4 a changed
  const { replay, last, press } = await started();
  await press('#replay-forward');
  assert.deepEqual(marked(last()), [['c', 'added', 'c\ndata · added']]);
  await press('#replay-forward');
  assert.deepEqual(ids(last()), [['a', 'b', 'c'], ['e1']]);
  assert.deepEqual(marked(last()), [['b', 'removed', 'b\ndata · removed']]);
  assert.deepEqual(replay.state().graph.nodes.map((n) => n.id), ['a', 'c']);
  await press('#replay-forward');
  assert.deepEqual(ids(last()), [['a', 'c'], []]);
  assert.deepEqual(marked(last()), []);
  await press('#replay-forward');
  assert.deepEqual(marked(last()), [['a', 'changed', 'a\ndata · changed']]);
});

test('a header change is named in the line with before and after, and marks nothing (REQ-GA-101)', async () => {
  // Example: entry 3 -> the line names version 2, entry 3, `changed the description: "old" → "new"`
  const { root, last, press } = await started();
  await press('#replay-forward', 3);
  assert.equal(root.querySelector('[data-replay-line]').textContent, 'version 2, entry 3: changed the description: "old" → "new"');
  assert.deepEqual(marked(last()), []);
});

test('a removed connection is drawn one more step, marked, its word as its label', async () => {
  // Example: the viewer handed version 1 with e1 marked removed -> e1 drawn with change "removed" and label "removed"
  const { last, press, viewer } = await started();
  viewer.drawPlayed({ graph: V1, marks: { nodes: {}, edges: { e1: 'removed' } } });
  assert.deepEqual(marked(last()), [['e1', 'removed', 'removed']]);
  await press('#replay-end');
});

test('Back draws the step before again, unmarked as before its entry; at step 0 the start version unmarked (REQ-GA-098)', async () => {
  // Example: Forward twice, Back -> c added again (b not drawn); Back -> version 1, no mark
  const { replay, last, press } = await started();
  await press('#replay-forward', 2);
  await press('#replay-back');
  assert.deepEqual(marked(last()), [['c', 'added', 'c\ndata · added']]);
  assert.deepEqual(ids(last()), [['a', 'b', 'c'], ['e1']]);
  await press('#replay-back');
  assert.deepEqual([replay.state().step, marked(last()), ids(last())], [0, [], [['a', 'b'], ['e1']]]);
});

test('End goes to the last step and stays in the playback, drawn with its mark as by Forward (REQ-GA-102, D-848)', async () => {
  // Example: Forward once, End -> mode playback, step = steps.length, the last step's graph and mark; Back on, Forward and End off
  const { replay, root, last, press } = await started();
  await press('#replay-forward');
  assert.equal(root.querySelector('#replay-end').getAttribute('disabled'), null);
  await press('#replay-end');
  const { mode, step, steps, graph } = replay.state();
  assert.deepEqual([mode, step], ['playback', steps.length]);
  assert.notEqual(graph, null);
  assert.deepEqual(ids(last()), [graph.nodes.map((n) => n.id).sort(), graph.edges.map((e) => e.id).sort()]);
  const off = (s) => root.querySelector(s).getAttribute('disabled') !== null;
  assert.deepEqual([off('#replay-back'), off('#replay-forward'), off('#replay-end')], [false, true, true]);
  // Then Forward reaches the same picture (same marks)
  const marksAtEnd = replay.marks();
  await press('#replay-start');
  await press('#replay-forward', steps.length);
  assert.deepEqual(replay.marks(), marksAtEnd);
});

test('a pressed End twice, or at the last step, at the last step changes nothing (REQ-GA-102)', async () => {
  const { replay, root, press } = await started();
  await press('#replay-end');
  await press('#replay-end');
  assert.deepEqual([replay.state().mode, replay.state().step], ['playback', replay.state().steps.length]);
  assert.notEqual(root.querySelector('#replay-end').getAttribute('disabled'), null);
});

test('the marks of the shown picture are read through marks(): {id: word}, empty outside a playback', async () => {
  // Example: after Forward -> {c: 'added'}; after a new Start -> {}
  const { replay, press } = await started();
  await press('#replay-forward');
  assert.deepEqual(replay.marks(), { c: 'added' });
  await press('#replay-start');
  assert.deepEqual(replay.marks(), {});
});

test('a refused route 4 at Start leaves the record shown and the page working (the error line comes with T-03, REQ-GA-112)', async () => {
  // Example: readGraph of version 1 throws at Start -> mode record, no playback, no unhandled rejection
  const p = page();
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  p.api.readGraph = async () => { throw Object.assign(new Error('internal'), { status: 500 }); };
  p.root.querySelector('#replay-start').click();
  await settle();
  assert.deepEqual([p.replay.state().mode, p.replay.state().graph], ['record', null]);
});

test('REQ-GA-217: a playback of a context graph keeps the relations; a changed connection has its change word after the relation', async () => {
  // Example: e1 "leads", e2 "helps" becomes "blocks" -> start: leads, helps; after the step: leads, "blocks · changed" (Verify S1b F-03, F-13)
  const ITEM = (id) => ({ id, data: { type: 'item', name: id } });
  const link = (id, relation) => ({ id, from: 'a', to: 'b', data: { relation } });
  const graph = (relation) => ({ id: 'g', kind: 'context', description: '', nodes: [ITEM('a'), ITEM('b')], edges: [link('e1', 'leads'), link('e2', relation)] });
  const { id: target, ...before } = link('e2', 'helps');
  const { id: _, ...after } = link('e2', 'blocks');
  const records = [RECORDS[0], { ...RECORDS[1], entries: [{ n: 1, op: 'change_connection', target, before, after, reason: null }] }];
  const { last, press } = await started({ first: graph('helps'), second: graph('blocks'), records });
  const labels = () => Object.fromEntries(last().edges.map((e) => [e.id, e.label]));
  assert.deepEqual(labels(), { e1: 'leads', e2: 'helps' });
  await press('#replay-forward');
  assert.deepEqual(labels(), { e1: 'leads', e2: 'blocks · changed' });
});
