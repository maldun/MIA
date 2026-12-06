// A span, its jumps and the check at each boundary in the replay part (graph_app/replay.js with playback.js; G-V4.REPLAY T-03, REQ-GA-103 to
// 112, D-697, D-701, page-interface-note.md section 3). Run: node --test tests/js/graph-replay-span.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { createReplay } from '../../graph_app/replay.js';

const STEP = (id, value) => ({ id, data: { type: 'data', value } });
const V1 = { id: 'g', kind: 'workflow', description: 'd', nodes: [STEP('a', 1), STEP('b', 2)], edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }] };
const V2 = { ...V1, nodes: [STEP('a', 9), STEP('b', 2)] };
const CONTENTS = { 1: V1, 2: V2, 3: V1 };
const CHANGE_A = { n: 1, op: 'change_step', target: 'a', before: { type: 'data', value: 1 }, after: { type: 'data', value: 9 }, reason: null };
/** version 1 kept before the record, 2 changes a, 3 restores version 1 */
const RECORDS = [{ version: 1, kind: 'before_the_record', author: 'anna', time: 't1', entries: [] },
  { version: 2, kind: 'editor', from_version: 1, author: 'anna', time: 't2', entries: [CHANGE_A] },
  { version: 3, kind: 'restore', from_version: 2, author: 'anna', time: 't3', entries: [{ n: 1, op: 'restore', target: 1, before: null, after: null, reason: null }] }];

/** the viewer and the replay part over a stand-in api (`records` route 7's answer) and a drawing that records what it is handed */
function page(records = RECORDS) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => ({ graph: structuredClone(CONTENTS[n ?? 3]), version: n ?? 3, current: 3, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: null }), versions: async () => [1, 2, 3].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: async () => structuredClone(records) };
  const makeDrawing = () => ({ show(data) { shows.push(structuredClone(data)); }, setOptions() {}, positions: () => ({}), onDragEnd() {}, onSelect() {},
    setConnecting() {}, onConnect() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const replay = createReplay({ document: doc, viewer, api });
  const $ = (sel) => root.querySelector(sel);
  const press = async (sel, times = 1) => { for (let i = 0; i < times; i += 1) { $(sel).click(); await settle(); } };
  const choose = async (from, to) => {
    for (const [sel, v] of [['select[data-replay-from]', from], ['select[data-replay-to]', to]]) {
      $(sel).value = String(v);
      $(sel).dispatchEvent({ type: 'change', bubbles: true });
      await settle();
    }
  };
  return { root, viewer, replay, api, shows, $, press, choose, line: () => $('[data-replay-line]').textContent };
}
async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }
async function opened(records) {
  const p = page(records);
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  return p;
}
const offered = (p, sel) => p.$(sel).querySelectorAll('option').map((o) => Number(o.getAttribute('value')));
const disabled = (p, sel) => p.$(sel).getAttribute('disabled') !== null;
const marked = (data) => [...data.nodes.filter((n) => n.change), ...data.edges.filter((e) => e.change)];

test('From and To start with the shown version\'s own record; To offers only later versions, From only earlier ones (REQ-GA-103, D-701)', async () => {
  // Example: version 3 shown -> From 2, To 3; From offers 1, 2; To offers 3; From 1 -> To offers 2, 3; version 1 shown -> From = To = 1, Start disabled
  const p = await opened();
  assert.deepEqual([p.$('select[data-replay-from]').value, p.$('select[data-replay-to]').value], ['2', '3']);
  assert.deepEqual([offered(p, 'select[data-replay-from]'), offered(p, 'select[data-replay-to]')], [[1, 2], [3]]);
  await p.choose(1, 3);
  assert.deepEqual(offered(p, 'select[data-replay-to]'), [2, 3]);
  await p.viewer.showVersion(1);
  await settle();
  assert.deepEqual([p.$('select[data-replay-from]').value, p.$('select[data-replay-to]').value, disabled(p, '#replay-start')], ['1', '1', true]);
});

test('each version boundary names its version and whether it is identical; a restore is a named jump that marks nothing (REQ-GA-105, 106, 110)', async () => {
  // Example: span 1 -> 3: step 1 "version 2, entry 1: ... · version 2 reached: identical"; step 2 "Jump: version 3 restores version 1 · version 3
  // reached: identical", the drawing version 3's content without a mark; Back draws version 2 again
  const p = await opened();
  await p.choose(1, 3);
  await p.press('#replay-start');
  await p.press('#replay-forward');
  assert.equal(p.line(), 'version 2, entry 1: changed step a: value: 1 → 9 · version 2 reached: identical');
  await p.press('#replay-forward');
  assert.equal(p.line(), 'Jump: version 3 restores version 1 · version 3 reached: identical');
  assert.deepEqual(p.replay.state().graph, V1);
  assert.deepEqual(marked(p.shows.at(-1)), []);
  assert.equal(disabled(p, '#replay-forward'), true);
  await p.press('#replay-back');
  assert.deepEqual(p.replay.state().graph, V2);
});

test('in a playback the list holds every version of the span: a record\'s head and entries, or its jump (REQ-GA-105)', async () => {
  // Example: span 1 -> 3 -> head 2, entry 2.1, jump 3 "Jump: version 3 restores version 1"
  const p = await opened();
  await p.choose(1, 3);
  await p.press('#replay-start');
  const items = p.$('[data-replay-list]').querySelectorAll('[data-record-head],[data-entry],[data-jump]');
  assert.deepEqual(items.map((el) => el.dataset.recordHead ?? el.dataset.entry ?? `jump ${el.dataset.jump}`), ['2', '2.1', 'jump 3']);
  assert.equal(items[2].textContent, 'Jump: version 3 restores version 1');
});

test('a version before the record is a jump named so (REQ-GA-106)', async () => {
  // Example: version 2 kept before the record too, span 1 -> 2 -> "Jump: version 2 was kept before the record existed · version 2 reached: identical"
  const p = await opened([RECORDS[0], { ...RECORDS[1], kind: 'before_the_record', entries: [] }, RECORDS[2]]);
  await p.choose(1, 2);
  await p.press('#replay-start');
  await p.press('#replay-forward');
  assert.equal(p.line(), 'Jump: version 2 was kept before the record existed · version 2 reached: identical');
});

test('an entry that does not fit and a boundary that differs are named jumps; the span goes on from the kept version (REQ-GA-109, 111, D-697)', async () => {
  // Example: record 2 = [2.1 a from 5 (stale)] -> "Jump: entry 1 of version 2 (change_step a) does not fit; going on from version 2 as kept";
  // record 2 without entries -> "Jump: version 2 reached: not identical; going on from version 2 as kept"; the graph version 2 both times
  const stale = { ...CHANGE_A, before: { type: 'data', value: 5 } };
  for (const [entries, said] of [[[stale], 'Jump: entry 1 of version 2 (change_step a) does not fit; going on from version 2 as kept'],
    [[], 'Jump: version 2 reached: not identical; going on from version 2 as kept']]) {
    const p = await opened([RECORDS[0], { ...RECORDS[1], entries }, RECORDS[2]]);
    await p.choose(1, 3);
    await p.press('#replay-start');
    await p.press('#replay-forward');
    assert.equal(p.line(), said);
    assert.deepEqual(p.replay.state().graph, V2);
    assert.deepEqual(marked(p.shows.at(-1)), []);
    assert.equal(disabled(p, '#replay-forward'), false, 'the span does not go on');
  }
});

test('a failed route 7 says the record was not loaded, with the error code, and offers no playback (REQ-GA-112)', async () => {
  // Example: changes rejects {status 500, code internal} -> [data-replay-error] "The record was not loaded: internal"; Start disabled; a press draws nothing
  const p = page();
  p.api.changes = async () => { throw { status: 500, code: 'internal', detail: {} }; };
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  assert.equal(p.$('[data-replay-error]').textContent, 'The record was not loaded: internal');
  const shows = p.shows.length;
  await p.choose(1, 3);
  assert.equal(disabled(p, '#replay-start'), true);
  await p.press('#replay-start');
  assert.deepEqual([p.replay.state().mode, p.shows.length, disabled(p, '#replay-forward')], ['record', shows, true]);
});

test('a version of the span that cannot be read at Start says so with the message, and leaves the picture (REQ-GA-112)', async () => {
  // Example: route 4 of version 2 rejected with TypeError "no answer" -> "The record was not loaded: no answer"; mode record, nothing drawn;
  // showing another version takes the line away
  const p = await opened();
  const read = p.api.readGraph;
  p.api.readGraph = async (id, n) => { if (n === 2) throw new TypeError('no answer'); return read(id, n); };
  await p.choose(1, 3);
  const shows = p.shows.length;
  await p.press('#replay-start');
  assert.equal(p.$('[data-replay-error]').textContent, 'The record was not loaded: no answer');
  assert.deepEqual([p.replay.state().mode, p.shows.length, disabled(p, '#replay-forward')], ['record', shows, true]);
  p.api.readGraph = read;
  await p.viewer.showVersion(2);
  await settle();
  assert.equal(p.$('[data-replay-error]'), null);
});
