// The layout of the replay part and what it may not do (graph_app/replay.js with viewer.js; G-V4.REPLAY T-05, REQ-GA-119 to 122, 125 to 127,
// D-696, D-698, D-705). Run: node --test tests/js/graph-replay-layout.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { createReplay } from '../../graph_app/replay.js';

const STEP = (id, value) => ({ id, data: { type: 'data', value } });
const V1 = { id: 'g', kind: 'workflow', description: 'd', nodes: [STEP('a', 1), STEP('b', 2)], edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }] };
const V2 = { ...V1, nodes: [STEP('a', 9), STEP('b', 2), STEP('n', 5)] };
const V3 = { ...V2, nodes: [STEP('a', 9), STEP('n', 5)], edges: [] };
const CONTENTS = { 1: V1, 2: V2, 3: V3 };
const entry = (n, op, target, before, after) => ({ n, op, target, before, after, reason: null });
const RECORDS = [{ version: 1, kind: 'before_the_record', author: 'anna', time: 't1', entries: [] },
  { version: 2, kind: 'editor', from_version: 1, author: 'anna', time: 't2', entries: [
    entry(1, 'change_step', 'a', { type: 'data', value: 1 }, { type: 'data', value: 9 }), entry(2, 'add_step', 'n', null, { type: 'data', value: 5 })] },
  { version: 3, kind: 'editor', from_version: 2, author: 'anna', time: 't3', entries: [
    entry(1, 'remove_connection', 'e1', { from: 'a', to: 'b', data: {} }, null), entry(2, 'remove_step', 'b', { type: 'data', value: 2 }, null)] }];

/** the viewer and the replay part over a stand-in api that records every call, and a drawing that places each step where it is handed or on
 *  a row (as VIEW's recording drawing) */
function page({ saved = null } = {}) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const calls = [];
  let places = {};
  const api = new Proxy({ me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => ({ graph: structuredClone(CONTENTS[n ?? 3]), version: n ?? 3, current: 3, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: saved }), versions: async () => [1, 2, 3].map((v) => ({ version: v, author: 'anna', time: `t${v}` })),
    changes: async () => structuredClone(RECORDS) }, { get: (t, name) => (...args) => { calls.push(name); return t[name]?.(...args); } });
  const makeDrawing = () => ({
    show(data) {
      shows.push(structuredClone(data));
      places = Object.fromEntries(data.nodes.map((n, i) => [n.id, { x: n.x ?? 1000 + i * 100, y: n.y ?? 500 }]));
    },
    setOptions() {}, positions: () => structuredClone(places), onDragEnd() {}, onSelect() {}, setConnecting() {}, onConnect() {} });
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
  return { root, viewer, replay, shows, calls, $, press, choose, places: () => structuredClone(places) };
}
async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }
async function opened(options) {
  const p = page(options);
  await p.viewer.start();
  await p.viewer.open('g');
  await p.viewer.openHistory();
  await settle();
  await p.choose(1, 3);
  return p;
}
const current = (p) => p.$('[data-replay-list]').querySelectorAll('[aria-current="step"]')
  .map((el) => el.getAttribute('data-entry') ?? `jump ${el.getAttribute('data-jump')}`);
const disabled = (p, sel) => p.$(sel).getAttribute('disabled') !== null;

test('REQ-GA-119: the entry of the current step is the only one highlighted; none at the start', async () => {
  // Example: span 1 to 3: Start -> none; Forward -> 2.1; Forward twice more -> 3.1; Back three times -> none; End -> the last entry (D-848).
  // Given the span 1 to 3, started
  const p = await opened();
  await p.press('#replay-start');
  // Then nothing is highlighted at the start
  assert.deepEqual(current(p), []);
  // When the owner steps forward, Then exactly the entry of that step is
  await p.press('#replay-forward');
  assert.deepEqual(current(p), ['2.1']);
  await p.press('#replay-forward', 2);
  assert.deepEqual(current(p), ['3.1']);
  // When the owner steps back to the start and ends, Then none is
  await p.press('#replay-back', 3);
  assert.deepEqual(current(p), []);
  await p.press('#replay-end');
  assert.equal(current(p).length, 1);
});

test('REQ-GA-120: the left column shows the selected step as the current step draws it, and "Nothing selected." while it is gone', async () => {
  // Example: a selected at step 0 -> its stored value 1; Forward -> 9; e1 selected, Forward past its removal (step 3, still drawn there) -> "Nothing selected.";
  // Back -> e1 again.
  // Given the span 1 to 3, started, a selected
  const p = await opened();
  await p.press('#replay-start');
  await p.viewer.selectStep('a');
  const field = () => p.$('[data-area=left-column] [data-stored-text]')?.textContent ?? null;
  assert.match(field(), /"value": 1\b/);
  // When the owner steps forward, Then the column shows a after its change
  await p.press('#replay-forward');
  assert.match(field(), /"value": 9\b/);
  // When e1 is selected and the playback passes its removal
  await p.viewer.selectConnection('e1');
  await p.press('#replay-forward', 3);
  // Then the column says nothing is selected
  assert.equal(field(), null);
  assert.ok(p.$('[data-area=left-column]').querySelectorAll('p').some((x) => x.textContent === 'Nothing selected.'));
  // When the owner steps back to where e1 is drawn, Then it is shown again
  await p.press('#replay-back');
  assert.match(p.$('[data-area=left-column]').textContent, /connection e1/);
});

test('REQ-GA-121, 122: the start version is laid out afresh; every step keeps that place; an added step gets a free place, the same twice', async () => {
  // Example: version 3 shown at its places; Start 1 to 3 -> a and b handed without a place; later steps hold a's and b's places; n added at
  // step 2 is handed a place no placed step has, held from then on, the same in a second play.
  // Given the span 1 to 3
  const p = await opened();
  const plays = [];
  for (let play = 0; play < 2; play += 1) {
    // When the owner starts and steps to the end
    await p.press('#replay-start');
    // Then the start version is handed without places (its own layout)
    assert.deepEqual(p.shows.at(-1).nodes.map((n) => [n.id, n.x]), [['a', undefined], ['b', undefined]]);
    const states = [p.places()];
    for (let k = 0; k < 4; k += 1) {
      await p.press('#replay-forward');
      states.push(p.places());
    }
    plays.push(states);
    await p.press('#replay-end');
  }
  // Then a keeps one place in every state of both plays, and b while it is drawn
  for (const id of ['a', 'b']) assert.equal(new Set(plays.flat().filter((s) => s[id]).map((s) => JSON.stringify(s[id]))).size, 1, id);
  // And n, added at step 2, has a place no other step has, the same from then on and in both plays
  const n = new Set(plays.flatMap((states) => states.slice(2)).map((s) => JSON.stringify(s.n)));
  assert.equal(n.size, 1);
  assert.notDeepEqual(plays[0][2].n, plays[0][2].a);
  assert.notDeepEqual(plays[0][2].n, plays[0][2].b);
});

test('REQ-GA-121: with a saved arrangement every step stands at its saved place through the playback', async () => {
  // Example: saved a (0, 0), b (200, 0) -> a and b handed at those places, held, in every state.
  // Given a saved arrangement
  const p = await opened({ saved: { a: { x: 0, y: 0 }, b: { x: 200, y: 0 } } });
  // When the owner plays the span
  await p.press('#replay-start');
  const states = [p.shows.at(-1)];
  for (let k = 0; k < 3; k += 1) {
    await p.press('#replay-forward');
    states.push(p.shows.at(-1));
  }
  // Then a and b are handed at their saved places every time
  for (const s of states) {
    const a = s.nodes.find((x) => x.id === 'a');
    assert.deepEqual([a.x, a.y, a.fixed], [0, 0, true]);
  }
  assert.deepEqual(states[0].nodes.find((x) => x.id === 'b').x, 200);
});

test('REQ-GA-126: a session of records, playback, End and comparison only reads', async () => {
  // Example: the calls after opening are changes, readGraph (and the reads of the history), never a write.
  // Given the span 1 to 3, the calls so far forgotten
  const p = await opened();
  p.calls.length = 0;
  // When the owner plays, ends and compares
  await p.press('#replay-start');
  await p.press('#replay-forward', 4);
  await p.press('#replay-back', 4);
  await p.press('#replay-end');
  await p.press('#replay-compare');
  // Then only reading calls were made
  assert.deepEqual([...new Set(p.calls)].sort(), ['readGraph']);
});

test('REQ-GA-127: while an editing session runs, Start and Compare are not offered and a running playback ends', async () => {
  // Example: the edit state "editing" -> Start, Compare, Back, Forward disabled, mode record; "editable" -> Start and Compare offered again.
  // Given a playback at step 1
  const p = await opened();
  await p.press('#replay-start');
  await p.press('#replay-forward');
  // When an editing session starts (the editor says so through the viewer)
  p.viewer.showEditState('editing');
  await settle();
  // Then the playback is left and nothing of the replay is offered
  assert.equal(p.replay.state().mode, 'record');
  assert.deepEqual(['#replay-start', '#replay-compare', '#replay-back', '#replay-forward', '#replay-end'].map((s) => disabled(p, s)), [true, true, true, true, true]);
  // When the session ends (Keep or Discard), Then Start and Compare are offered again
  p.viewer.showEditState('editable');
  await settle();
  assert.deepEqual([disabled(p, '#replay-start'), disabled(p, '#replay-compare')], [false, false]);
});
