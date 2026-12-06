// The arrangement of a graph (graph_app/arrangement.js, R6, REQ-GA-030, REQ-GA-032, REQ-GA-033). Run: node --test tests/js/graph-arrangement.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { placed, layered } from '../../graph_app/arrangement.js';

const nodes = (...ids) => ids.map((id) => ({ id, label: id }));
const edge = (id, from, to) => ({ id, from, to, arrows: 'to' });

test('REQ-GA-030: saved places are used and held; steps without one are left to the solver', () => {
  // Example: a at 10, -3 saved, b moved to 5, 6 -> a {x: 10, y: -3, fixed}, b {x: 5, y: 6, fixed}, c no place; a place of an unknown step ignored.
  // Given three steps, a saved place for a and z, and b moved by the owner
  // When the places are applied
  const out = placed(nodes('a', 'b', 'c'), { a: { x: 10, y: -3 }, z: { x: 1, y: 1 } }, { b: { x: 5, y: 6 } });
  // Then a and b are placed and held, c is free, and z is not drawn
  assert.deepEqual(out.map((n) => [n.id, n.x, n.y, n.fixed]), [['a', 10, -3, true], ['b', 5, 6, true], ['c', undefined, undefined, undefined]]);
});

test('REQ-GA-032: a moved place wins over the saved one', () => {
  // Example: a saved at 10, -3 and moved to 50, 50 -> 50, 50.
  // Given a saved and a moved place for a
  // When applied
  // Then the moved place is used
  assert.deepEqual(placed(nodes('a'), { a: { x: 10, y: -3 } }, { a: { x: 50, y: 50 } }).map((n) => [n.x, n.y]), [[50, 50]]);
});

test('REQ-GA-033: the layers point every connection forward, also with branches and joins', () => {
  // Example: a -> b -> d, a -> c -> d, a -> d -> levels a 0, b 1, c 1, d 2; every edge from lower to higher.
  // Given a graph with a branch and a join
  const ns = nodes('a', 'b', 'c', 'd');
  const es = [edge('e1', 'a', 'b'), edge('e2', 'a', 'c'), edge('e3', 'b', 'd'), edge('e4', 'c', 'd'), edge('e5', 'a', 'd')];
  // When the layers are made
  const level = Object.fromEntries(layered(ns, es).map((n) => [n.id, n.level]));
  // Then each connection goes forward
  assert.deepEqual(level, { a: 0, b: 1, c: 1, d: 2 });
  for (const e of es) assert.ok(level[e.from] < level[e.to], e.id);
});

test('REQ-GA-033: a cycle still gives every step a whole-number layer, and no place is held', () => {
  // Example: a -> b -> a, b -> c -> levels for a, b, c, all integers; a placed node loses x, y and fixed.
  // Given a cycle (a graph the rules refuse, but a stored one can hold) and a placed step
  const ns = [{ id: 'a', x: 1, y: 2, fixed: true }, { id: 'b' }, { id: 'c' }];
  // When the layers are made
  const out = layered(ns, [edge('e1', 'a', 'b'), edge('e2', 'b', 'a'), edge('e3', 'b', 'c')]);
  // Then every step has a layer and nothing is held at a place
  assert.ok(out.every((n) => Number.isInteger(n.level)));
  assert.ok(out.every((n) => n.x === undefined && n.y === undefined && !n.fixed));
  const level = Object.fromEntries(out.map((n) => [n.id, n.level]));
  assert.ok(level.b < level.c);
});

test('REQ-GA-122: a step without a place starts in the first free slot of its layer; placed steps keep theirs', async () => {
  // Example: a (0, 0) and b (0, -110) placed, n without connections -> n at (0, 110), held; a and b unchanged.
  const { freePlaces } = await import('../../graph_app/arrangement.js');
  // Given two placed steps in layer 0 at y 0 and -110 and a new step n in the same layer
  const ns = [{ id: 'a', x: 0, y: 0, fixed: true }, { id: 'b', x: 0, y: -110, fixed: true }, { id: 'n' }];
  // When the free places are given
  const out = freePlaces(ns, []);
  // Then n takes the slot y 110 of layer 0 and is held there, and a and b are as they were
  assert.deepEqual(out, [ns[0], ns[1], { id: 'n', x: 0, y: 110, fixed: true }]);
  // And the same input gives the same place again
  assert.deepEqual(freePlaces(ns, []), out);
});

test('REQ-GA-122: two new steps of one layer take two different slots; a later layer starts at x 220 per layer', async () => {
  // Example: a placed at (0, 0), a -> m, a -> k both new -> m (220, 0), k (220, 110).
  const { freePlaces } = await import('../../graph_app/arrangement.js');
  // Given a placed step a and two new steps after it
  const out = freePlaces([{ id: 'a', x: 0, y: 0, fixed: true }, { id: 'm' }, { id: 'k' }], [edge('e1', 'a', 'm'), edge('e2', 'a', 'k')]);
  // When placed, Then they stand in layer 1 in two slots
  assert.deepEqual(out.slice(1).map((n) => [n.id, n.x, n.y]), [['m', 220, 0], ['k', 220, 110]]);
});
