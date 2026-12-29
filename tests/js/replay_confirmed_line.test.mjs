// Regression tests for G-V4.REPLAY Verify finding F-3 (REQ-GA-135, TC-GA-112): the "confirmed by" line (REQ-GA-206) stays in a playback.
// Run: node --test tests/js/replay_confirmed_line.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { createReplay } from '../../graph_app/replay.js';

const MARK = { document: 'd.md', passages: ['p'] };
const ITEM = (id, extra = {}) => ({ id, data: { type: 'item', name: id.toUpperCase(), ...extra } });
const V1 = { id: 'g', kind: 'context', description: 'x', nodes: [ITEM('a', { proposed: MARK }), ITEM('b'), ITEM('c')], edges: [] };
const V2 = { ...V1, nodes: [ITEM('a'), ITEM('c'), ITEM('d')] };
// step a is confirmed by anna at t2 (the playback's first step); b has no confirmed entry; b is removed at the second step, so the third picture lacks it
const ENTRIES = [
  { n: 1, op: 'change_step', target: 'a', before: { type: 'item', name: 'A', proposed: MARK }, after: { type: 'item', name: 'A' }, reason: null },
  { n: 2, op: 'remove_step', target: 'b', before: { type: 'item', name: 'B' }, after: null, reason: null },
  { n: 3, op: 'add_step', target: 'd', before: null, after: { type: 'item', name: 'D' }, reason: null },
];
const RECORDS = [{ version: 1, kind: 'before_the_record', author: 'anna', time: 't1', entries: [] },
  { version: 2, kind: 'editor', from_version: 1, author: 'anna', time: 't2', entries: ENTRIES }];

function page() {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const calls = { changes: 0 };
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => ({ graph: structuredClone((n ?? 2) === 1 ? V1 : V2), version: n ?? 2, current: 2, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: null }), versions: async () => [1, 2].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: async () => { calls.changes += 1; return structuredClone(RECORDS); } };
  const makeDrawing = () => ({ show() {}, setOptions() {}, positions: () => ({}), onDragEnd() {}, onSelect() {}, setConnecting() {}, onConnect() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  createReplay({ document: doc, viewer, api });
  return { root, viewer, api, calls };
}
async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }
async function started() {
  const p = page();
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  p.press = async (id, times = 1) => { for (let i = 0; i < times; i += 1) { p.root.querySelector(id).click(); await settle(); } };
  await p.press('#replay-start');
  return p;
}
const heading = (p) => p.root.querySelector('h3')?.textContent;
const line = (p, what) => p.root.querySelector(`[data-confirmed-${what}]`)?.textContent;

test('F-3 a step confirmed by someone keeps the line when a playback shows it (REQ-GA-135)', async () => {
  const p = await started();
  await p.viewer.selectStep('a');
  await p.press('#replay-forward');
  assert.equal(heading(p), 'step a');
  assert.equal(line(p, 'by'), 'confirmed by anna');
  assert.equal(line(p, 'at'), 'at: t2');
});

test('F-3 a step with no confirmed entry shows no line in a playback (REQ-GA-135)', async () => {
  const p = await started();
  await p.viewer.selectStep('b');
  await p.press('#replay-forward');
  assert.equal(heading(p), 'step b');
  assert.equal(line(p, 'by'), undefined);
  assert.equal(line(p, 'at'), undefined);
});

test('F-3 a step the picture does not have shows "Nothing selected." (REQ-GA-135, 120)', async () => {
  const p = await started();
  await p.viewer.selectStep('b');
  await p.press('#replay-forward', 3);          // b is gone from the third picture
  assert.match(p.root.querySelector('[data-area=selection]')?.textContent ?? p.root.textContent, /Nothing selected/);
  assert.equal(line(p, 'by'), undefined);
});

test('F-3 a step still proposed shows no line, in a playback as outside one (REQ-GA-135, 206)', async () => {
  const p = await started();
  await p.viewer.selectStep('a');               // the start picture still has the mark on a
  assert.equal(line(p, 'by'), undefined);
});

test('F-3 an answer that arrives after the selection changed is dropped (REQ-GA-135)', async () => {
  const p = await started();
  await p.viewer.selectStep('a');               // still proposed in the start picture: no read of the record yet
  let release; const gate = new Promise((r) => { release = r; });
  p.api.changes = async () => { await gate; return structuredClone(RECORDS); };
  p.root.querySelector('#replay-forward').click();     // a is confirmed now; its line waits for the record
  await settle();
  const second = p.viewer.selectStep('c');         // its own answer waits too
  release(); await second; await settle();
  assert.equal(heading(p), 'step c');
  assert.equal(line(p, 'by'), undefined);
});

test('F-3 a playback does not read the record again for every step (REQ-GA-135, 206)', async () => {
  const p = await started();
  await p.viewer.selectStep('b');
  const before = p.calls.changes;
  await p.press('#replay-forward', 3);
  await p.press('#replay-back', 2);
  assert.ok(p.calls.changes - before <= 1, `route 7 read ${p.calls.changes - before} times`);
});
