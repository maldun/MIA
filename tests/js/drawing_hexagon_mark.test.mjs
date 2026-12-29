// Regression test for G-V4.REPLAY Verify finding F-2 (REQ-GA-100, REQ-GA-116): the hexagon of a loop step draws its mark colour.
// Run: node --test tests/js/drawing_hexagon_mark.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { visDrawing } from '../../graph_app/drawing.js';

class DataSet {
  constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
  update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
  get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
}
class Network {
  constructor(container, data) { this.data = data; Network.last = this; }
  on() {}
  setOptions() {}
  setData(data) { this.data = data; }
}

/** what vis-network is handed for the nodes and edges of one show() */
function handed(nodes, edges) {
  // each probe resolves to its token's name, so a colour names the token it came from
  globalThis.getComputedStyle = (probe) => ({ getPropertyValue: () => probe.value });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty(prop, value) { this.owner.value = value; } }, remove() {} }) };
  const createElement = doc.createElement;
  doc.createElement = () => { const probe = createElement(); probe.style.owner = probe; return probe; };
  const win = { setTimeout: (fn) => fn() };
  const drawing = visDrawing({ ownerDocument: doc }, { DataSet, Network }, win);
  drawing.show({ nodes: nodes.map((n) => ({ shape: 'box', marks: [], label: n.id, ...n })), edges },
    { physics: false, layout: 'free', solver: 'barnesHut', seed: 1, edges: 'rounded' });
  return { node: (id) => Network.last.data.nodes.get(id), edge: (id) => Network.last.data.edges.get(id), hook: win.graphViewTest };
}


/** the border colour the hexagon renderer strokes with for a step of this change, and the dash it sets */
function stroked(change, state) {
  const { node } = handed([{ id: 'h', shape: 'hexagon', ...(change ? { change } : {}) }], []);
  const calls = { stroke: [], dash: [] };
  const ctx = { font: '', save() {}, restore() {}, beginPath() {}, moveTo() {}, lineTo() {}, closePath() {}, fill() {}, fillText() {},
    measureText: () => ({ width: 10 }), setLineDash: (d) => calls.dash.push(d), stroke() { calls.stroke.push(this.strokeStyle); } };
  node('h').ctxRenderer({ ctx, x: 0, y: 0, state, label: 'h' }).drawNode();
  return calls;
}

test('a marked loop step is drawn in its mark colour, a removed one dashed (REQ-GA-116)', () => {
  // Example: added -> var(--ok), removed -> var(--danger) and dashed, changed -> var(--warn)
  assert.equal(stroked('added').stroke[0], 'var(--ok)');
  assert.equal(stroked('changed').stroke[0], 'var(--warn)');
  const removed = stroked('removed');
  assert.deepEqual([removed.stroke[0], removed.dash[0]], ['var(--danger)', [4, 3]]);
});

test('an unmarked loop step keeps the plain border colour', () => {
  assert.equal(stroked(null).stroke[0], 'var(--text-muted)');
});
