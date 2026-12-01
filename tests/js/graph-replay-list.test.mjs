// The change list in the replay part (graph_app/replay.js, api.js changes(), the viewer's onHistory and history row; G-V4.REPLAY T-01,
// REQ-GA-091 to 096, page-interface-note.md sections 1 and 3). Run: node --test tests/js/graph-replay-list.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { createReplay } from '../../graph_app/replay.js';
import { httpApi } from '../../graph_app/api.js';

const HOSTILE = '<img src=x onerror=alert(1)> "quoted" & more';
const version = (n) => ({ graph: { id: 'g', nodes: [{ id: 'a', data: { type: 'data', value: 'x' } }], edges: [] }, version: n, current: 3,
  author: 'anna', time: `t${n}`, problems: [], steps: {} });
const RECORDS = [
  { version: 1, kind: 'before_the_record', author: 'anna', time: 't1', entries: [] },
  { version: 2, kind: 'editor', from_version: 1, author: 'anna', time: 't2', entries: [
    { n: 2, op: 'change_header', target: 'description', before: null, after: 'd', reason: null },
    { n: 1, op: 'change_step', target: 'a', before: { type: 'data', value: 'x' }, after: { type: 'data', value: HOSTILE }, reason: HOSTILE }] },
  { version: 3, kind: 'restore', from_version: 2, author: 'ben', time: 't3', entries: [{ n: 1, op: 'restore', target: 1, before: null, after: null, reason: null }] },
];

/** the viewer and the replay part over a stand-in api; `changes` answers route 7 (a function, so a check can hold or refuse an answer) */
function page({ changes = async () => structuredClone(RECORDS) } = {}) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const asked = [];
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => version(n ?? 3), readArrangement: async () => ({ positions: null }),
    versions: async () => [1, 2, 3].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: (id) => { asked.push(id); return changes(id); } };
  const makeDrawing = () => ({ show() {}, setOptions() {}, positions: () => ({}), onDragEnd() {}, onSelect() {}, setConnecting() {}, onConnect() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const replay = createReplay({ document: doc, viewer, api });
  return { root, viewer, replay, asked };
}
async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }
const items = (root) => root.querySelectorAll('[data-replay-list] [data-record-head],[data-replay-list] [data-entry]')
  .map((el) => el.dataset.recordHead !== undefined ? `head ${el.dataset.recordHead}` : `entry ${el.dataset.entry}`);

test('api.changes(id) reads route 7 of the graph', async () => {
  // Example: changes('a b') -> GET /api/v2/graphs/a%20b/changes
  // Given the client over a recording fetch
  const urls = [];
  const api = httpApi(async (url, init) => { urls.push([url, init?.method ?? 'GET']); return new Response('[]', { status: 200 }); });
  // When the record is asked for, Then route 7 was read with a GET
  assert.deepEqual(await api.changes('a b'), []);
  assert.deepEqual(urls, [['/api/v2/graphs/a%20b/changes', 'GET']]);
});

test('the replay part sits in the history row before the lines of later subgoals, which stay as they were', async () => {
  // Example: [data-area=history-row] > [data-replay], then .later-parts with [data-later=REPLAY] and [data-later=RUN]
  // Given the page; When it is built; Then
  const { root } = page();
  const row = root.querySelector('[data-area=history-row]');
  const children = row.childNodes.filter((n) => n.nodeType !== 3);
  const at = (sel) => { const target = row.querySelector(sel); return children.findIndex((c) => c === target || c.contains(target)); };
  assert.ok(row.querySelector('[data-replay]'), 'no [data-replay] in the history row');
  assert.ok(at('[data-replay]') < at('[data-later=REPLAY]'));
  assert.equal(row.querySelector('[data-later=REPLAY]').textContent, 'Playing back the record of changes comes with G-V4.REPLAY.');
});

test('the list follows the version shown while the history is open, and is empty before it opens', async () => {
  // Example: open g -> no item; history opened (version 3 shown) -> head 3, entry 3.1; version 2 shown -> head 2, entries 2.1, 2.2
  // Given the page with g open
  const { root, viewer } = page();
  await viewer.start();
  await viewer.open('g');
  await settle();
  // Then before the history is open nothing is listed
  assert.deepEqual(items(root), []);
  // When the history is opened, Then the current version's record is listed
  await viewer.openHistory();
  await settle();
  assert.deepEqual(items(root), ['head 3', 'entry 3.1']);
  // When version 2 is shown, Then its head and its entries in the order of n
  await viewer.showVersion(2);
  await settle();
  assert.deepEqual(items(root), ['head 2', 'entry 2.1', 'entry 2.2']);
});

test('an answer of route 7 that arrives after another version was shown is not listed', async () => {
  // Example: version 2 asked (answer held), then version 1 shown -> the list is version 1's, also after 2's answer arrives
  // Given route 7 answering the first call only when released
  let release;
  let calls = 0;
  const changes = () => (calls++ === 0 ? new Promise((done) => { release = () => done(structuredClone(RECORDS)); }) : Promise.resolve(structuredClone(RECORDS)));
  const { root, viewer } = page({ changes });
  await viewer.start();
  await viewer.open('g');
  await viewer.openHistory();
  // When version 1 is shown before the first answer arrives, and then it arrives
  await viewer.showVersion(1);
  await settle();
  release();
  await settle();
  // Then the list is version 1's
  assert.deepEqual(items(root), ['head 1']);
});

test('reasons and values are text nodes, never markup (REQ-GA-096)', async () => {
  // Example: entry 2.1's reason and its new value are the hostile text as one text node each
  // Given version 2 shown
  const { root, viewer } = page();
  await viewer.start();
  await viewer.open('g');
  await viewer.openHistory();
  await viewer.showVersion(2);
  await settle();
  // When entry 2.1 is read
  const reason = root.querySelector('[data-entry="2.1"] [data-reason]');
  const text = root.querySelector('[data-entry="2.1"] [data-entry-text]');
  // Then each holds a single text node with the text as written
  assert.deepEqual(reason.childNodes.map((n) => [n.nodeType, n.textContent]), [[3, HOSTILE]]);
  assert.deepEqual(text.childNodes.map((n) => n.nodeType), [3]);
  assert.ok(text.textContent.includes(JSON.stringify(HOSTILE)));
});

test('a refused route 7 lists nothing and leaves the page working', async () => {
  // Example: route 7 answers 500 -> no item, no error thrown out of the page (the error line is T-03's, REQ-GA-112)
  // Given route 7 refusing
  const { root, viewer } = page({ changes: async () => { throw { status: 500, code: 'internal' }; } });
  await viewer.start();
  await viewer.open('g');
  // When the history is opened
  await viewer.openHistory();
  await settle();
  // Then nothing is listed
  assert.deepEqual(items(root), []);
});

test('Start plays the entries of the span one by one, Forward and Back step, End goes to the last step (minimal, for TC-GA-079)', async () => {
  // Example: From 1, To 2, Start -> mode playback, step 0, line "2 steps ..."; Forward -> step 1, the line holds entry 2.1's words; End -> the last step, still a playback
  // Given version 2 shown
  const { root, viewer, replay } = page();
  await viewer.start();
  await viewer.open('g');
  await viewer.openHistory();
  await viewer.showVersion(2);
  await settle();
  const press = async (id) => { root.querySelector(id).click(); await settle(); };
  assert.deepEqual([replay.state().from, replay.state().to], [1, 2]);
  // When the owner starts, Then two steps and the jump are offered
  await press('#replay-start');
  assert.equal(replay.state().mode, 'playback');
  // (the stand-in reads one content for every version, so the record does not give version 2: T-03 names that as a jump, REQ-GA-111)
  assert.deepEqual(replay.state().steps.map((s) => [s.kind, s.version, s.n]), [['entry', 2, 1], ['entry', 2, 2], ['jump', 2, undefined]]);
  assert.ok(root.querySelector('[data-replay-line]').textContent.includes('3 steps'));
  // When the owner steps forward, Then the line names entry 2.1 with its words
  await press('#replay-forward');
  assert.equal(replay.state().step, 1);
  assert.ok(root.querySelector('[data-replay-line]').textContent.includes(JSON.stringify(HOSTILE)));
  // When the owner steps back and ends, Then step 0, then the record again
  await press('#replay-back');
  assert.equal(replay.state().step, 0);
  await press('#replay-end');
  assert.deepEqual([replay.state().mode, replay.state().step], ['playback', 3]);
  assert.deepEqual(items(root), ['head 2', 'entry 2.1', 'entry 2.2']);
});
