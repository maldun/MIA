// Regression tests for G-V4.REPLAY Verify findings F-1 and F-5 (REQ-GA-120, REQ-GA-127). Run: node --test tests/js/replay_multiselect.test.mjs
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
function page() {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => ({ graph: structuredClone((n ?? 2) === 1 ? V1 : V2), version: n ?? 2, current: 2, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: null }), versions: async () => [1, 2].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: async () => structuredClone(RECORDS) };
  const makeDrawing = () => ({ show(data) { shows.push(structuredClone(data)); }, setOptions() {}, positions: () => ({}), onDragEnd() {}, onSelect() {},
    setConnecting() {}, onConnect() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const replay = createReplay({ document: doc, viewer, api });
  return { root, viewer, replay, api, last: () => shows.at(-1) };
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
const ids = (data) => [data.nodes.map((n) => n.id).sort(), data.edges.map((e) => e.id).sort()];
const marked = (data) => [...data.nodes.filter((n) => n.change).map((n) => [n.id, n.change, n.label]), ...data.edges.filter((e) => e.change).map((e) => [e.id, e.change, e.label])];



test('F-1 after a multi-selection, Forward does not bring back an older single selection (REQ-GA-120)', async () => {
  const p = await started();
  await p.viewer.selectStep('a');
  await p.viewer.selectSteps(['a', 'b']);
  await p.press('#replay-forward');
  const headings = [...p.root.querySelectorAll('h3')].map((h) => h.textContent);
  assert.ok(!headings.includes('step a'), headings.join(' | '));      // the record text also says "step a", so look at the headings only
});

test('F-1 with no earlier single selection, Forward keeps the several-steps text (REQ-GA-120)', async () => {
  const p = await started();
  await p.viewer.selectSteps(['a', 'b']);
  await p.press('#replay-forward');
  assert.match(p.root.textContent, /2 steps/);
});

/** the reads of Start or Compare held back until the test lets them go */
async function held() {
  const p = page();
  await p.viewer.start(); await p.viewer.open('g'); await p.viewer.openHistory(); await settle();
  let release; const gate = new Promise((r) => { release = r; });
  const read = p.api.readGraph;
  p.api.readGraph = async (...a) => { await gate; return read(...a); };
  return { p, release };
}

test('F-5 Start whose reads end after an editing session began draws no playback (REQ-GA-127)', async () => {
  const { p, release } = await held();
  p.root.querySelector('#replay-start').click();
  await settle();
  p.viewer.showEditState('editing');
  release(); await settle();
  assert.notEqual(p.replay.state().mode, 'playback');
});

test('F-5 Compare whose reads end after an editing session began draws no comparison (REQ-GA-127)', async () => {
  const { p, release } = await held();
  p.root.querySelector('#replay-compare').click();
  await settle();
  p.viewer.showEditState('editing');
  release(); await settle();
  assert.notEqual(p.replay.state().mode, 'comparison');
});
