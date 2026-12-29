// The drawing (graph_app/drawing.js) for G-V4.EDIT: a placed step can be moved again (REQ-GA-064, D-670) and the connecting drag
// (page-interface-note.md section 4). A recording vis stand-in replaces the vendored library. Run: node --test tests/js/graph-drawing-edit.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { visDrawing } from '../../graph_app/drawing.js';

class DataSet {
  constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
  update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
  get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
}

/** a vis stand-in: records setOptions and stabilize, answers positions from its node data and getNodeAt from `record.at` (DOM point -> step) */
function fakeVis() {
  const record = { options: [], stabilize: 0, handlers: {}, network: null, at: {} };
  class Network {
    constructor(container, data) { this.data = data; record.network = this; }
    on(name, fn) { record.handlers[name] = fn; }
    setOptions(o) { record.options.push(o); }
    setData(data) { this.data = data; }
    stabilize() { record.stabilize += 1; }
    getPosition(id) { const n = this.data.nodes.get(id); return { x: n.x, y: n.y }; }
    getPositions() { return Object.fromEntries(this.data.nodes.get().map((n) => [n.id, { x: n.x, y: n.y }])); }
    getNodeAt(p) { return record.at[`${p.x},${p.y}`]; }
  }
  return { vis: { DataSet, Network }, record };
}

function drawn(nodes) {
  globalThis.getComputedStyle = () => ({ getPropertyValue: () => 'rgb(1, 2, 3)' });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty() {} }, remove() {} }) };
  const win = { setTimeout: (fn) => fn() };
  const { vis, record } = fakeVis();
  const drawing = visDrawing({ ownerDocument: doc }, vis, win);
  drawing.show({ nodes: nodes.map((n) => ({ label: n.id, shape: 'box', marks: [], ...n })), edges: [] },
    { physics: true, layout: 'free', solver: 'barnesHut', seed: 1, edges: 'rounded' });
  const node = (id) => record.network.data.nodes.get(id);
  /** the library's drag of step `id` from DOM point `from` to `to` (getNodeAt answers `id` at `from`); `shiftKey`: the Shift key is held (REQ-GA-220) */
  const drag = (id, from, to, shiftKey = false) => {
    record.at[`${from.x},${from.y}`] = id;
    const event = { srcEvent: { shiftKey } };
    record.handlers.dragStart?.({ nodes: [id], pointer: { DOM: from }, event });
    record.handlers.dragEnd({ nodes: [id], pointer: { DOM: to }, event });
  };
  return { drawing, record, node, drag };
}

test('REQ-GA-064: a step handed with a saved place is held while the picture settles and released once it has settled', () => {
  // Example: a {x: 10, y: -3, fixed: true}, b without a place -> a fixed until stabilizationIterationsDone, then not fixed; the solver off.
  // Given a picture with a saved place for a
  const { record, node } = drawn([{ id: 'a', x: 10, y: -3, fixed: true }, { id: 'b' }]);
  const whileSettling = node('a').fixed;
  // When the picture has settled
  record.handlers.stabilizationIterationsDone();
  // Then a was held while settling and is free now, at its place, with the solver off
  assert.equal(whileSettling, true);
  assert.deepEqual([node('a').x, node('a').y, Boolean(node('a').fixed)], [10, -3, false]);
  assert.equal(record.options.at(-1).physics.enabled, false);
});

test('REQ-GA-064, REQ-GA-032: a dropped step is not fixed, and is held again while the arrangement is switched on and settles', () => {
  // Example: a dropped at (500, 7) -> not fixed; arrangement on -> a and the saved b fixed while settling, both free after.
  // Given a settled picture with a saved place for b, and a dropped at (500, 7)
  const { drawing, record, node } = drawn([{ id: 'a' }, { id: 'b', x: 1, y: 2, fixed: true }, { id: 'c' }]);
  drawing.setOptions({ physics: false });
  record.handlers.stabilizationIterationsDone();
  record.network.data.nodes.update({ id: 'a', x: 500, y: 7 });
  record.handlers.dragEnd({ nodes: ['a'], pointer: { DOM: { x: 0, y: 0 } } });
  const dropped = Boolean(node('a').fixed);
  // When the arrangement is switched on
  drawing.setOptions({ physics: true });
  const held = ['a', 'b', 'c'].map((id) => Boolean(node(id).fixed));
  record.handlers.stabilizationIterationsDone();
  // Then a was not fixed after the drop, a and b were held while settling (c moves freely), and none is fixed afterwards
  assert.equal(dropped, false);
  assert.equal(record.stabilize, 1);
  assert.deepEqual(held, [true, true, false]);
  assert.deepEqual(['a', 'b', 'c'].map((id) => Boolean(node(id).fixed)), [false, false, false]);
  assert.deepEqual([node('a').x, node('a').y], [500, 7]);
});

test('page-interface-note section 4 (A-401): while connecting a Shift-drag from one step to another calls onConnect and moves nothing; a plain drag moves', () => {
  // Example: setConnecting(true); Shift-drag a (0, 0) onto b (90, 0) -> onConnect {from: a, to: b}; onto itself -> nothing; dragEnd not reported;
  // the same drag without Shift -> dragEnd for a, onConnect not called (REQ-GA-219, REQ-GA-220).
  // Given a settled picture, connecting on, both callbacks recorded
  const { drawing, record, drag } = drawn([{ id: 'a' }, { id: 'b' }]);
  record.handlers.stabilizationIterationsDone();
  const connects = [];
  const moves = [];
  drawing.onConnect((c) => connects.push(c));
  drawing.onDragEnd((m) => moves.push(m.id));
  record.at['90,0'] = 'b';
  drawing.setConnecting(true);
  const options = record.options.at(-1).interaction;
  // When a is Shift-dragged onto b, then onto itself, then onto empty space
  drag('a', { x: 0, y: 0 }, { x: 90, y: 0 }, true);
  drag('a', { x: 0, y: 0 }, { x: 3, y: 3 }, true);
  record.at['3,3'] = 'a';
  drag('a', { x: 0, y: 0 }, { x: 3, y: 3 }, true);
  // Then one connection a -> b was reported and no move
  assert.deepEqual(connects, [{ from: 'a', to: 'b' }]);
  assert.deepEqual(moves, []);
  // When a is dragged onto b without Shift
  drag('a', { x: 0, y: 0 }, { x: 90, y: 0 });
  // Then it is a move and no connection, and the library drags steps and the view as outside edit mode
  assert.deepEqual(connects, [{ from: 'a', to: 'b' }]);
  assert.deepEqual(moves, ['a']);
  assert.deepEqual([options.dragNodes, options.dragView], [true, true]);
});

test('page-interface-note section 4: with connecting off a drag between steps is a move and calls no onConnect', () => {
  // Example: setConnecting(true) then (false); drag a onto b -> onConnect not called, dragEnd reported for a; dragging allowed again.
  // Given connecting switched on and off again
  const { drawing, record, drag } = drawn([{ id: 'a' }, { id: 'b' }]);
  record.handlers.stabilizationIterationsDone();
  const connects = [];
  const moves = [];
  drawing.onConnect((c) => connects.push(c));
  drawing.onDragEnd((m) => moves.push(m.id));
  record.at['90,0'] = 'b';
  drawing.setConnecting(true);
  drawing.setConnecting(false);
  // When a is dragged onto b
  drag('a', { x: 0, y: 0 }, { x: 90, y: 0 });
  // Then it is a move
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, ['a']);
  assert.deepEqual([record.options.at(-1).interaction.dragNodes, record.options.at(-1).interaction.dragView], [true, true]);
});
