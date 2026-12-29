// Undo and redo over the editor's states (graph_app/undo-stack.js, G-V4.EDIT T-04, REQ-GA-063). Run: node --test tests/js/graph-undo-stack.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { start, push, undo, redo, canUndo, canRedo } from '../../graph_app/undo-stack.js';

test('REQ-GA-063: undo and redo go one state at a time; a new state drops what could be redone', () => {
  // Example: a, push b, push c, undo -> b, redo -> c, undo, undo -> a, push d -> d with nothing to redo.
  // Given a stack started at a with two states pushed
  let h = push(push(start('a'), 'b'), 'c');
  // When one state is undone and redone
  h = undo(h);
  assert.equal(h.present, 'b');
  h = redo(h);
  // Then the last state is back
  assert.equal(h.present, 'c');
  // When both are undone and a new state is pushed
  h = push(undo(undo(h)), 'd');
  // Then nothing can be redone, and one state can be undone
  assert.equal(h.present, 'd');
  assert.equal(canRedo(h), false);
  assert.equal(canUndo(h), true);
  assert.equal(undo(h).present, 'a');
});

test('REQ-GA-063: undo and redo at the ends change nothing', () => {
  // Example: start(a): undo -> the same stack, redo -> the same stack; neither can be done.
  // Given a fresh stack
  const h = start('a');
  // When undo and redo are asked with nothing to undo or redo
  // Then the stack is returned as it is
  assert.equal(undo(h), h);
  assert.equal(redo(h), h);
  assert.deepEqual([canUndo(h), canRedo(h)], [false, false]);
});
