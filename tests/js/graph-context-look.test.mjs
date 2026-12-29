// The look of a context graph per category and the legends (G-V4.CONTEXT T-06, REQ-GA-052 to 054, D-658): the page-side table
// (graph_app/context-look.js), the look of one step (step-marks.js lookOf), the picture (adapter.js pictureOf) and the legend (legend.js).
// Run: node --test tests/js/graph-context-look.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { LOOK } from '../../graph_app/context-look.js';
import { lookOf, kindOf } from '../../graph_app/step-marks.js';
import { pictureOf } from '../../graph_app/adapter.js';
import { legendOf, showLegend } from '../../graph_app/legend.js';
import { installDocument } from './fake-dom.mjs';

const TABLE = { categories: { topic: { shape: 'ellipse', color: '--a' } }, default: { shape: 'box', color: '--z' } };
const context = () => ({
  id: 'c', kind: 'context',
  categories: [{ id: 'topic', name: 'Topic', fields: [] }, { id: 'claim', name: 'claim', fields: [] }, { id: 'unused', name: 'unused', fields: [] }],
  nodes: [{ id: 'k', data: { type: 'claim' } }, { id: 't', data: { type: 'topic' } }, { id: 'p', data: { type: 'person' } }, { id: 't2', data: { type: 'topic' } }],
  edges: [],
});

test('REQ-GA-052: the page-side table gives a shape and a design token per category of the fixtures and a default', () => {
  // Example: claim, source, topic and the default each {shape, color} with color a token name "--..."; shapes vis-network draws with the label inside.
  // Given the table
  // Then every entry has a shape with the label inside and a token name as colour
  for (const look of [...Object.values(LOOK.categories), LOOK.default]) {
    assert.ok(['box', 'ellipse', 'database', 'circle'].includes(look.shape), look.shape);
    assert.match(look.color, /^--[a-z-]+$/);
  }
  assert.deepEqual(Object.keys(LOOK.categories).sort(), ['claim', 'source', 'topic']);
});

test('REQ-GA-052: a step of a context graph takes its category look and name; a category not in the table or header the default and its ID', () => {
  // Example: t (topic "Topic") -> ellipse --a "Topic"; k (claim) -> box --z "claim"; p (person, not in the header) -> box --z "person".
  const g = context();
  // When the look of each step is taken
  const looks = g.nodes.map((n) => lookOf(n, g, TABLE));
  // Then
  assert.deepEqual(looks.map((l) => [l.shape, l.color, l.kind]),
    [['box', '--z', 'claim'], ['ellipse', '--a', 'Topic'], ['box', '--z', 'person'], ['ellipse', '--a', 'Topic']]);
});

test('REQ-GA-052: the picture of a context graph carries shape, colour and the label "<ID>\\n<category name>"; a workflow graph is unchanged', () => {
  // Example: t -> ellipse --a "t\nTopic"; a workflow data step -> ellipse, no colour, "d\ndata" with or without the table.
  // When the picture is made with the table
  const picture = pictureOf({ graph: context(), look: TABLE });
  // Then
  assert.deepEqual(picture.nodes.map((n) => [n.id, n.shape, n.color, n.label]),
    [['k', 'box', '--z', 'k\nclaim'], ['t', 'ellipse', '--a', 't\nTopic'], ['p', 'box', '--z', 'p\nperson'], ['t2', 'ellipse', '--a', 't2\nTopic']]);
  // And a workflow graph is drawn as before, whatever the table
  const flow = { id: 'w', nodes: [{ id: 'd', data: { type: 'data' } }], edges: [] };
  assert.deepEqual(pictureOf({ graph: flow, look: TABLE }), pictureOf({ graph: flow }));
  assert.equal(pictureOf({ graph: flow }).nodes[0].color, undefined);
  // And without a table handed in, the page's own table is used
  assert.deepEqual(pictureOf({ graph: context() }).nodes[1].shape, (LOOK.categories.topic ?? LOOK.default).shape);
});

test('REQ-GA-053: the legend of a context graph lists the categories of its steps in header order, then those not in the header', () => {
  // Example: steps claim, topic, person, topic; header topic, claim, unused -> Topic, claim, person (unused is not drawn, so not listed).
  // When the legend is made
  const items = legendOf(context(), TABLE);
  // Then
  assert.deepEqual(items, [{ id: 'topic', text: 'Topic', shape: 'ellipse', color: '--a' }, { id: 'claim', text: 'claim', shape: 'box', color: '--z' },
    { id: 'person', text: 'person', shape: 'box', color: '--z' }]);
});

test('REQ-GA-053, D-658: the legend of a workflow graph lists its step types in the order data, transform, master with VIEW\'s word and shape', () => {
  // Example: steps master, data, data -> data "data" ellipse, master "loop-controlling" hexagon; no colour; another kind -> null.
  // Given a workflow graph with a master and two data steps
  const flow = { id: 'w', nodes: [{ id: 'm', data: { type: 'master' } }, { id: 'a', data: { type: 'data' } }, { id: 'b', data: { type: 'data' } }], edges: [] };
  // Then the legend follows kindOf, in the fixed order, without colours
  assert.deepEqual(legendOf(flow), ['data', 'master'].map((t) => ({ id: t, text: kindOf({ data: { type: t } }, true).kind, shape: kindOf({ data: { type: t } }, true).shape })));
  // And a graph of another kind has none
  assert.equal(legendOf({ id: 's', kind: 'swarm', nodes: [{ id: 'a', data: { type: 'agent' } }], edges: [] }), null);
});

test('REQ-GA-053, 054: the legend is shown as text items with their shape and colour; none hides it; markup in a name stays text', () => {
  // Example: [{id '<b>x</b>', text '<img src=x>'}] -> one [data-legend-item] whose text is '<img src=x>', no child element but its swatch.
  const doc = installDocument();
  const place = doc.createElement('div');
  // When a legend with markup in its name is shown
  showLegend(place, [{ id: '<b>x</b>', text: '<img src=x onerror=alert(1)>', shape: 'box', color: '--z' }]);
  // Then it is one item holding the name as text, with the shape and colour as attributes
  const [item] = place.children;
  assert.equal(place.hidden, false);
  assert.deepEqual([item.getAttribute('data-legend-item'), item.textContent, item.getAttribute('data-shape'), item.getAttribute('data-color')],
    ['<b>x</b>', '<img src=x onerror=alert(1)>', 'box', '--z']);
  assert.equal(item._html, undefined);
  assert.deepEqual(item.children.map((c) => c.tagName), ['SPAN']);
  // When no legend is shown (a graph of another kind)
  showLegend(place, null);
  // Then the place is empty and hidden
  assert.deepEqual([place.children.length, place.hidden], [0, true]);
});
