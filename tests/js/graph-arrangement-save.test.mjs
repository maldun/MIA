// The arrangement save of G-V4.EDITPLUS T-04 (REQ-GA-141, 145): the page's client of route 11 and the viewer's playback state the editor reads.
// Run: node --test tests/js/graph-arrangement-save.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument } from './fake-dom.mjs';
import { httpApi } from '../../graph_app/api.js';
import { createViewer } from '../../graph_app/viewer.js';

test('REQ-GA-141: saveArrangement sends PUT .../arrangement {positions} with the session and answers route 11\'s body', async () => {
  // Example: saveArrangement('a b', {s: {x: 1, y: 2}}) -> PUT /api/v2/graphs/a%20b/arrangement {positions: {s: {x: 1, y: 2}}}.
  const calls = [];
  const fetchFn = async (url, init) => { calls.push({ url, init }); return new Response(JSON.stringify({ version: 1, saved: 1 }), { status: 200 }); };
  const answer = await httpApi(fetchFn).saveArrangement('a b', { s: { x: 1, y: 2 } });
  assert.deepEqual(answer, { version: 1, saved: 1 });
  assert.equal(calls[0].url, '/api/v2/graphs/a%20b/arrangement');
  assert.equal(calls[0].init.method, 'PUT');
  assert.equal(calls[0].init.credentials, 'same-origin');
  assert.deepEqual(JSON.parse(calls[0].init.body), { positions: { s: { x: 1, y: 2 } } });
});

test('REQ-GA-145: the viewer says when a played graph is drawn and when the shown version is drawn again', async () => {
  // Example: drawPlayed({graph, marks, begin}) -> playing() true, listener told true; drawPlayed(null) -> false, told false.
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const graph = { id: 'a', nodes: [{ id: 's', data: { type: 'data' } }], edges: [] };
  const api = { me: async () => ({ user: 'anna' }), store: async () => ({ store: 'files', reachable: true, shown: 'live' }),
    listGraphs: async () => [{ id: 'a', kind: 'workflow', version: 1, steps: 1, connections: 0, description: 'x' }],
    readGraph: async () => ({ graph, version: 1, current: 1, author: 'anna', time: 't', problems: [], steps: {} }), readArrangement: async () => ({ positions: null }) };
  const makeDrawing = () => ({ show() {}, setOptions() {}, positions: () => ({}), onDragEnd() {}, onStabilized() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const told = [];
  viewer.onPlayed((on) => told.push(on));
  await viewer.start();
  await viewer.open('a');
  assert.equal(viewer.playing(), false);
  viewer.drawPlayed({ graph, marks: { nodes: {}, edges: {} }, begin: true });
  assert.equal(viewer.playing(), true);
  viewer.drawPlayed(null);
  assert.equal(viewer.playing(), false);
  assert.deepEqual(told, [true, false]);
});
