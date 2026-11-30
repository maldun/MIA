// The comparison in the replay part (graph_app/replay.js with comparison.js; G-V4.REPLAY T-04, REQ-GA-113 to 117, D-696,
// page-interface-note.md sections 2 and 3). Run: node --test tests/js/graph-replay-compare.test.mjs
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

const differences = (p) => p.$('[data-replay-list]').querySelectorAll('[data-difference]').map((el) => el.querySelector('[data-entry-text]').textContent);

test('Compare lists the net difference of From and To and draws To with the marks of what differs (REQ-GA-113 to 116)', async () => {
  // Example: From 1, To 2 -> one line "changed step a: value: 1 → 9"; mode comparison; the picture holds a and b, a marked "changed"
  const p = await opened();
  await p.choose(1, 2);
  // When Compare is pressed
  await p.press('#replay-compare');
  // Then one line, the comparison mode, and a marked "changed" in the picture
  assert.deepEqual(differences(p), ['changed step a: value: 1 → 9']);
  assert.equal(p.replay.state().mode, 'comparison');
  assert.deepEqual(marked(p.shows.at(-1)).map((x) => [x.id, x.change]), [['a', 'changed']]);
  assert.deepEqual(p.replay.marks(), { a: 'changed' });
  assert.equal(p.line(), '');
});

test('a removed step stays in the picture with its connections, marked removed (REQ-GA-115, 116)', async () => {
  // Example: version 2 without b and e1 compared with version 1 -> picture a, b, e1; b and e1 "removed"; one line for b with its connection
  const V2b = { ...V1, nodes: [STEP('a', 1)], edges: [] };
  CONTENTS[2] = V2b;
  try {
    const p = await opened();
    await p.choose(1, 2);
    await p.press('#replay-compare');
    const shown = p.shows.at(-1);
    assert.deepEqual([shown.nodes.map((n) => n.id).sort(), shown.edges.map((e) => e.id)], [['a', 'b'], ['e1']]);
    assert.deepEqual(marked(shown).map((x) => [x.id, x.change]), [['b', 'removed'], ['e1', 'removed']]);
    assert.equal(differences(p).length, 1);
  } finally {
    CONTENTS[2] = V2;
  }
});

test('two identical versions do not differ: the line says so, nothing is listed or marked (REQ-GA-117)', async () => {
  // Example: version 3 restores version 1; From 1, To 3 -> "Version 1 and version 3 do not differ."
  const p = await opened();
  await p.choose(1, 3);
  await p.press('#replay-compare');
  assert.equal(p.line(), 'Version 1 and version 3 do not differ.');
  assert.deepEqual([differences(p), marked(p.shows.at(-1))], [[], []]);
});

test('Compare is offered as Start is; End leaves the comparison and draws the shown version again', async () => {
  // Example: version 1 shown -> Compare disabled; version 3 shown, 1 to 2 compared, End -> mode record, no mark, End disabled
  const p = await opened();
  await p.viewer.showVersion(1);
  await settle();
  assert.equal(disabled(p, '#replay-compare'), true);
  await p.viewer.showVersion(3);
  await settle();
  await p.choose(1, 2);
  await p.press('#replay-compare');
  assert.equal(disabled(p, '#replay-end'), false);
  await p.press('#replay-end');
  assert.deepEqual([p.replay.state().mode, marked(p.shows.at(-1)), disabled(p, '#replay-end')], ['record', [], true]);
});

test('a version that cannot be read at Compare is said, and nothing is compared (REQ-GA-112)', async () => {
  // Example: route 4 refused with code "internal" -> "The record was not loaded: internal"; mode record
  const p = await opened();
  await p.choose(1, 2);
  p.api.readGraph = async () => { throw Object.assign(new Error('x'), { code: 'internal' }); };
  await p.press('#replay-compare');
  assert.equal(p.$('[data-replay-error]').textContent, 'The record was not loaded: internal');
  assert.equal(p.replay.state().mode, 'record');
});
