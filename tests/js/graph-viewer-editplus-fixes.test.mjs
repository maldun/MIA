// The viewer fixes of G-V4.EDITPLUS T-03 (TD-91 to TD-94) as unit tests of graph_app/panel.js, drawing.js and viewer.js.
// Run: node --test tests/js/graph-viewer-editplus-fixes.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';
import { stepFields } from '../../graph_app/panel.js';
import { visDrawing } from '../../graph_app/drawing.js';

const LIST = [{ id: 'a', kind: 'workflow', version: 1, steps: 1, connections: 0, description: 'first' },
  { id: 'b', kind: 'workflow', version: 1, steps: 1, connections: 0, description: 'second' }];
const read = (id) => ({ graph: { id, nodes: [{ id: `s.${id}`, data: { type: 'data' } }], edges: [] }, version: 1, current: 1, author: 'anna', time: 't', problems: [], steps: {} });

/** a page whose route 4 answers by `reply(id)`: a value, a rejection or a promise */
function page(reply) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const api = { me: async () => ({ user: 'anna' }), store: async () => ({ store: 'files', reachable: true, shown: 'live' }), listGraphs: async () => LIST,
    readGraph: async (id) => reply(id), readArrangement: async () => ({ positions: null }) };
  const makeDrawing = () => ({ show: (data) => shows.push(data), setOptions() {}, positions: () => ({}), onDragEnd() {}, onStabilized() {} });
  return { root, shows, viewer: createViewer({ document: doc, root, api, storage: null, makeDrawing }) };
}
const bandLines = (root) => root.querySelectorAll('[data-status-band] [data-band-line]').map((l) => l.textContent.trim());

test('REQ-GA-045: a failed opening is named in one band line with its reason and the picture stays', async () => {
  // Example: a drawn; b answers 404 not_found -> "The graph could not be loaded: not_found", then 500 -> "500", then no answer -> "MIA does not answer"; a still drawn.
  // Given a drawn
  const failure = { now: null };
  const { root, shows, viewer } = page((id) => { if (id === 'b' && failure.now) throw failure.now; return read(id); });
  await viewer.start();
  await viewer.open('a');
  for (const [reason, what] of [[{ status: 404, code: 'not_found', detail: {} }, 'not_found'], [{ status: 500, code: null, detail: {} }, '500'], [new TypeError('fetch failed'), 'MIA does not answer']]) {
    // When opening b fails this way
    failure.now = reason;
    await viewer.open('b');
    // Then one line names what failed and why, and nothing was drawn again
    const lines = bandLines(root);
    assert.equal(lines.length, 1, JSON.stringify(lines));
    assert.ok(lines[0].includes('The graph could not be loaded') && lines[0].includes(what), lines[0]);
    assert.equal(shows.length, 1);
  }
  // And a later opening that works takes the line away
  failure.now = null;
  await viewer.open('b');
  assert.deepEqual(bandLines(root), []);
});

test('REQ-GA-021: the answer of an earlier choice arriving last is dropped', async () => {
  // Example: a's answer held; b chosen after a, answered at once; a's answer arrives -> b stays drawn.
  // Given a's answer held back
  let release;
  const { shows, viewer } = page((id) => (id === 'a' ? new Promise((resolve) => { release = () => resolve(read('a')); }) : read('b')));
  await viewer.start();
  // When a is chosen, then b, and a's answer comes last
  const first = viewer.open('a');
  await flush();
  await viewer.open('b');
  release();
  await first;
  // Then b was drawn and a never was
  assert.deepEqual(shows.map((s) => s.nodes[0].id), ['s.b']);
});

test('REQ-GA-037: a processing step whose entry has no trust data shows five fields, untrusted with a reason, "none" where missing', () => {
  // Example: {kind: transform} -> trust untrusted, lifecycle none, reason "it is not in the toolbox", changed no, code no; a loop-controlling step the same; a data step none.
  const fields = (kind, info) => Object.fromEntries(stepFields({ id: 's', data: { type: 'x' } }, kind, info).map(([name, , value]) => [name, value]));
  for (const kind of ['processing', 'loop-controlling']) {
    for (const info of [{ kind: 'transform' }, undefined]) {
      assert.deepEqual(fields(kind, info), { kind, trust: 'untrusted', lifecycle: 'none', reason: 'it is not in the toolbox', changed_since_trusted: 'no', code: 'no' });
    }
  }
  assert.deepEqual(Object.keys(fields('data', { kind: 'data' })), ['kind']);
});

class DataSet {
  constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
  update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
  get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
}
function drawn(nodes) {
  globalThis.getComputedStyle = (probe) => ({ getPropertyValue: (prop) => (prop === 'color' ? `rgb(${probe.style.value.length}, 0, 0)` : 'sans-serif') });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty(p, v) { this.value = v; } }, remove() {} }) };
  class Network { constructor(c, data) { this.data = data; } on() {} setOptions() {} setData(d) { this.data = d; } getPosition() { return { x: 0, y: 0 }; } getPositions() { return {}; } }
  const win = { setTimeout() {} };
  visDrawing({ ownerDocument: doc }, { DataSet, Network }, win).show({ nodes, edges: [] }, { physics: false, layout: 'free', edges: 'rounded' });
  return win.graphViewTest;
}
const colourOf = (name) => `rgb(${`var(${name})`.length}, 0, 0)`;      // the stand-in browser: the colour tells the token

test('REQ-GA-158: untrusted is solid --danger 2 px, missing dashed --text-muted; border() hands out what vis got', () => {
  // Example: untrusted box -> {colour --danger, dashed false, width 2}; missing box -> {colour --text-muted, dashed true, width 1}; a trusted one -> solid, 1.
  const node = (id, extra) => ({ id, label: id, shape: 'box', marks: [], missing: false, ...extra });
  const hook = drawn([node('u', { marks: ['untrusted'] }), node('m', { missing: true }), node('t')]);
  const border = (id) => hook.border(id);
  assert.deepEqual(border('u'), { colour: colourOf('--danger'), dashed: false, width: 2 });
  assert.deepEqual(border('m'), { colour: colourOf('--text-muted'), dashed: true, width: 1 });
  assert.deepEqual(border('t'), { colour: colourOf('--text-muted'), dashed: false, width: 1 });
});
