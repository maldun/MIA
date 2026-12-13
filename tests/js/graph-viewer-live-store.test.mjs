// The viewer's read-only notice of G-V4.EDITPLUS T-06 (REQ-GA-153, 154, 156, 159, 045). Run: node --test tests/js/graph-viewer-live-store.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';

function page(answers) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const asked = { store: 0 };
  const api = { me: async () => ({ user: 'anna' }), store: async () => { asked.store += 1; const a = answers.shift(); if (a instanceof Error) throw a; return a; },
    listGraphs: async () => [], readGraph: async () => { throw { status: 404, code: 'not_found', detail: {} }; }, readArrangement: async () => ({ positions: null }) };
  const makeDrawing = () => ({ show() {}, setOptions() {}, positions: () => ({}), onDragEnd() {}, onStabilized() {} });
  return { root, asked, viewer: createViewer({ document: doc, root, api, storage: null, makeDrawing }) };
}
const AWAY = { store: 'files', shown: 'copy', reachable: true, live_reachable: false };
const OK = { store: 'files', shown: 'copy', reachable: true, live_reachable: true };
const notice = (root) => root.querySelector('[data-status-band] [data-notice=live_unreachable]');

test('REQ-GA-154: a live store that does not answer puts the notice with "Try again" into the band, and a band line does not remove it', async () => {
  // Example: route 2 live_reachable false -> notice; a failed opening says its line beside it
  const { root, viewer } = page([AWAY]);
  await viewer.start();
  assert.equal(viewer.liveReachable(), false);
  assert.ok(notice(root).textContent.includes('the live store does not answer'));
  assert.equal(root.querySelectorAll('#store-try-again').length, 1);
  await viewer.open('x');
  assert.ok(notice(root), 'the notice went with the band line');
  assert.equal(root.querySelectorAll('[data-band-line]').length, 1);
});

test('REQ-GA-156, 159: one press asks route 2 once; away again names the try, back removes the notice; no timer', async () => {
  // Example: [AWAY at start] press -> AWAY: "Tried again at"; press -> OK: notice gone
  const { root, asked, viewer } = page([AWAY, AWAY, OK]);
  const told = [];
  viewer.onLive((on) => told.push(on));
  await viewer.start();
  assert.equal(asked.store, 1);
  await viewer.tryAgain();
  assert.equal(asked.store, 2);
  assert.ok(/Tried again at \d\d:\d\d:\d\d: the live store still does not answer\./.test(notice(root).textContent));
  await viewer.tryAgain();
  assert.equal(asked.store, 3);
  assert.equal(notice(root), null);
  assert.equal(viewer.liveReachable(), true);
  assert.deepEqual(told, [false, true]);
});

test('REQ-GA-045: a route 2 that fails on "Try again" is named in the band and the state stays', async () => {
  const { root, viewer } = page([AWAY, new TypeError('fetch failed')]);
  await viewer.start();
  await viewer.tryAgain();
  assert.equal(viewer.liveReachable(), false);
  assert.ok(root.querySelector('[data-band-line]').textContent.includes('MIA does not answer'));
});
