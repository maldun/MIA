// The drawing (graph_app/drawing.js) of the replay marks (G-V4.REPLAY T-02, REQ-GA-100, page-interface-note.md section 2): a step or
// connection handed with `change` is drawn marked, its word in its label. A recording vis stand-in replaces the vendored library.
// Run: node --test tests/js/graph-drawing-marks.test.mjs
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
  globalThis.getComputedStyle = () => ({ getPropertyValue: () => 'rgb(1, 2, 3)' });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty() {} }, remove() {} }) };
  const drawing = visDrawing({ ownerDocument: doc }, { DataSet, Network }, { setTimeout: (fn) => fn() });
  drawing.show({ nodes: nodes.map((n) => ({ shape: 'box', marks: [], label: n.id, ...n })), edges },
    { physics: false, layout: 'free', solver: 'barnesHut', seed: 1, edges: 'rounded' });
  return { node: (id) => Network.last.data.nodes.get(id), edge: (id) => Network.last.data.edges.get(id) };
}

test('a marked step is drawn with a wide border and keeps the label it is handed', () => {
  // Example: step a with change "added" and label "a\ndata · added" -> borderWidth 3, the same label; step b unmarked -> borderWidth 1
  const { node } = handed([{ id: 'a', change: 'added', label: 'a\ndata · added' }, { id: 'b' }], []);
  assert.deepEqual([node('a').borderWidth, node('a').label, node('b').borderWidth], [3, 'a\ndata · added', 1]);
});

test('a removed step is drawn dashed', () => {
  // Example: change "removed" -> borderDashes set
  const { node } = handed([{ id: 'a', change: 'removed', label: 'a\ndata · removed' }], []);
  assert.ok(node('a').shapeProperties.borderDashes);
});

test('a marked connection carries its word as label and is drawn wide; an unmarked one has no label', () => {
  // Example: e1 change "changed", label "changed" -> label "changed", width 3; e2 -> no label, width 1
  const { edge } = handed([{ id: 'a' }, { id: 'b' }], [{ id: 'e1', from: 'a', to: 'b', change: 'changed', label: 'changed' }, { id: 'e2', from: 'b', to: 'a' }]);
  assert.deepEqual([edge('e1').label, edge('e1').width, edge('e2').label, edge('e2').width], ['changed', 3, undefined, 1]);
});
