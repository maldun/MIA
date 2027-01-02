// The drag gesture of the drawing (graph_app/drawing.js) for G-V4.CTXQUALITY S1b (REQ-GA-219, REQ-GA-220): Shift at the start of a gesture decides,
// and the vendored library, which keeps Shift-drags for its selection box (no dragStart), must not see Shift on a gesture that begins on a step.
// A recording vis stand-in replaces the library. Run: node --test tests/js/graph-drag-gesture.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { visDrawing } from '../../graph_app/drawing.js';

class DataSet {
  constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
  update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
  get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
}

/** where the stand-in picture has its steps (DOM points, the container at 10, 20 of the page); anything else is empty ground */
const PLACES = { '0,0': 'a', '90,0': 'b' };
const A = { x: 0, y: 0 };
const B = { x: 90, y: 0 };
const GROUND = { x: 300, y: 300 };

/** a drawn graph of the steps a and b, settled, with the page's pointer events and the library's callbacks to be fired by hand */
function drawn() {
  const record = { handlers: {}, listeners: {}, interaction: {}, selected: [] };
  class Network {
    constructor(container, data) { this.data = data; }
    on(name, fn) { record.handlers[name] = fn; }
    setOptions(o) { Object.assign(record.interaction, o.interaction); }
    setData(data) { this.data = data; }
    getPosition() { return { x: 0, y: 0 }; }
    getNodeAt(p) { return PLACES[`${p.x},${p.y}`]; }
    getSelectedNodes() { return record.selected; }
  }
  const listen = (name, fn) => { record.listeners[name] = fn; };
  globalThis.getComputedStyle = () => ({ getPropertyValue: () => 'rgb(1, 2, 3)' });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty() {} }, remove() {} }) };
  const container = { ownerDocument: doc, addEventListener: listen, getBoundingClientRect: () => ({ left: 10, top: 20 }) };
  const drawing = visDrawing(container, { DataSet, Network }, { setTimeout: (fn) => fn(), addEventListener: listen });
  drawing.show({ nodes: ['a', 'b'].map((id) => ({ id, label: id, shape: 'box', marks: [] })), edges: [] },
    { physics: false, layout: 'free', solver: 'barnesHut', seed: 1, edges: 'rounded' });
  const connects = [];
  const moves = [];
  drawing.onConnect((c) => connects.push(c));
  drawing.onDragEnd((m) => moves.push(m.id));
  /** fires a page pointer event at DOM point `at`; returns it, so the Shift the library would read can be checked */
  const pointer = (type, at, shiftKey = false, more = {}) => {
    const event = { clientX: at.x + 10, clientY: at.y + 20, shiftKey, ...more };
    record.listeners[type]?.(event);
    return event;
  };
  /** one drag as page and library see it: the library reports no dragStart when the event it gets still has Shift (its selection box) */
  const drag = (from, to, { down = false, move = down } = {}) => {
    pointer('pointerdown', from, down);
    const moved = pointer('pointermove', to, move);
    const nodes = PLACES[`${from.x},${from.y}`] ? [PLACES[`${from.x},${from.y}`]] : record.selected;
    if (!moved.shiftKey) record.handlers.dragStart({ nodes, pointer: { DOM: from }, event: { srcEvent: moved } });
    const up = pointer('pointerup', to, move);
    record.handlers.dragEnd({ nodes, pointer: { DOM: to }, event: { srcEvent: up } });
  };
  const dragging = () => [record.interaction.dragNodes, record.interaction.dragView];
  return { drawing, record, pointer, drag, dragging, connects, moves };
}

test('REQ-GA-220: Shift held at the start of a drag connects, also when it is released in mid-drag', () => {
  // Example: edit mode; pointer down on a with Shift, moved to b and released without Shift -> onConnect {from: a, to: b}, no move reported.
  // Given edit mode
  const { drawing, drag, connects, moves } = drawn();
  drawing.setConnecting(true);
  // When a drag from a to b starts with Shift and ends without it
  drag(A, B, { down: true, move: false });
  // Then it connected
  assert.deepEqual(connects, [{ from: 'a', to: 'b' }]);
  assert.deepEqual(moves, []);
});

test('REQ-GA-219: Shift pressed only in mid-drag leaves a plain drag a move', () => {
  // Example: edit mode; pointer down on a without Shift, moved with Shift -> the library reads no Shift, a move of a, no onConnect.
  // Given edit mode
  const { drawing, pointer, drag, connects, moves } = drawn();
  drawing.setConnecting(true);
  // When Shift is pressed after the drag has started
  pointer('pointerdown', A);
  const seen = pointer('pointermove', B, true).shiftKey;
  drag(A, B, { down: false, move: true });
  // Then the library saw no Shift and the drag moved a
  assert.equal(seen, false);
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, ['a']);
});

test('REQ-GA-220: a connecting drag holds the step and the view still, and both are free again when it ends', () => {
  // Example: edit mode; Shift down on a -> dragNodes false, dragView false; pointer up (anywhere, outside the picture too) -> both true.
  // Given edit mode
  const { drawing, pointer, dragging } = drawn();
  drawing.setConnecting(true);
  // When the pointer goes down on a with Shift, and up again far outside
  const down = pointer('pointerdown', A, true);
  const during = dragging();
  pointer('pointerup', { x: -500, y: -500 }, true);
  // Then the library saw no Shift, held still during the gesture, and drags again after it
  assert.equal(down.shiftKey, false);
  assert.deepEqual(during, [false, false]);
  assert.deepEqual(dragging(), [true, true]);
});

test('REQ-GA-220: a cancelled connecting drag frees the step and the view and leaves nothing behind', () => {
  // Example: edit mode; Shift down on a, dragStart, pointercancel -> dragging allowed again; the next dragEnd without a new gesture is a move of a.
  // Given a connecting drag under way
  const { drawing, record, pointer, dragging, connects, moves } = drawn();
  drawing.setConnecting(true);
  const down = pointer('pointerdown', A, true);
  record.handlers.dragStart({ nodes: ['a'], pointer: { DOM: A }, event: { srcEvent: down } });
  // When the browser cancels the pointer
  pointer('pointercancel', B, true);
  record.handlers.dragEnd({ nodes: ['a'], pointer: { DOM: B } });
  // Then dragging is allowed again and nothing is connected
  assert.deepEqual(dragging(), [true, true]);
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, ['a']);
});

test('REQ-GA-220: a connecting drag whose pointer up was lost is undone by the next press', () => {
  // Example: edit mode; Shift down on a, no pointer up, then a press on empty ground -> dragNodes and dragView true again.
  // Given a connecting drag without an end
  const { drawing, pointer, dragging } = drawn();
  drawing.setConnecting(true);
  pointer('pointerdown', A, true);
  // When the pointer is pressed again
  pointer('pointerdown', GROUND);
  // Then dragging is allowed again
  assert.deepEqual(dragging(), [true, true]);
});

test('REQ-GA-220: outside edit mode a Shift-drag of a step is a plain drag', () => {
  // Example: not editing; Shift-drag a onto b -> the library reads no Shift (no selection box), a move of a, no onConnect.
  // Given not editing
  const { pointer, drag, connects, moves } = drawn();
  // When a is Shift-dragged onto b
  const seen = pointer('pointerdown', A, true).shiftKey;
  drag(A, B, { down: true });
  // Then it is a move
  assert.equal(seen, false);
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, ['a']);
});

test('REQ-GA-220: a Shift-drag onto its own step or onto empty ground connects nothing and moves nothing', () => {
  // Example: edit mode; Shift-drag a onto a, then a onto (300, 300) -> no onConnect, no move reported.
  // Given edit mode
  const { drawing, drag, connects, moves } = drawn();
  drawing.setConnecting(true);
  // When a is Shift-dragged onto itself and onto empty ground
  drag(A, A, { down: true });
  drag(A, GROUND, { down: true });
  // Then nothing happened
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, []);
});

test('REQ-GA-219: a Shift-drag from empty ground stays the library\'s selection box and reports no drop in edit mode', () => {
  // Example: edit mode, b selected; Shift down on empty ground -> the library keeps Shift (also when released in mid-drag); no move, no onConnect.
  // Given edit mode with b selected
  const { drawing, record, pointer, drag, dragging, connects, moves } = drawn();
  drawing.setConnecting(true);
  record.selected = ['b'];
  // When empty ground is Shift-dragged
  const seen = [pointer('pointerdown', GROUND, true).shiftKey, pointer('pointermove', B, false).shiftKey];
  drag(GROUND, B, { down: true });
  // Then the library had Shift throughout, and neither a move nor a connection was reported
  assert.deepEqual(seen, [true, true]);
  assert.deepEqual(dragging(), [true, true]);
  assert.deepEqual(connects, []);
  assert.deepEqual(moves, []);
});

test('REQ-GA-201: Ctrl-click still selects several steps in edit mode', () => {
  // Example: edit mode; Ctrl down and up on b with a already selected -> ctrlKey untouched, the click reports {steps: [a, b]}, dragging allowed.
  // Given edit mode, the selection recorded
  const { drawing, record, pointer, dragging } = drawn();
  drawing.setConnecting(true);
  const picks = [];
  drawing.onSelect((s) => picks.push(s));
  // When b is Ctrl-clicked (the library's multiselect has added it)
  const down = pointer('pointerdown', B, false, { ctrlKey: true });
  pointer('pointerup', B, false, { ctrlKey: true });
  record.selected = ['a', 'b'];
  record.handlers.click({ nodes: ['b'], edges: [] });
  // Then both are selected and the event still says Ctrl
  assert.equal(down.ctrlKey, true);
  assert.deepEqual(picks, [{ steps: ['a', 'b'] }]);
  assert.deepEqual(dragging(), [true, true]);
});
