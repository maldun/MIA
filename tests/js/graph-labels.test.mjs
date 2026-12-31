// Names and relations on the picture of a context graph, state and ID in the panel (G-V4.CTXQUALITY T-S1b-05, REQ-GA-215 to 218):
// graph_app/adapter.js, drawing.js, panel.js, viewer.js. Run: node --test tests/js/graph-labels.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument } from './fake-dom.mjs';
import { pictureOf } from '../../graph_app/adapter.js';
import { createViewer } from '../../graph_app/viewer.js';
import { visDrawing } from '../../graph_app/drawing.js';
import { THEME_CHANGED } from '../../graph_app/theme.js';

const item = (id, data = {}) => ({ id, data: { type: 'Item', ...data } });
const link = (id, from, to, data = {}) => ({ id, from, to, data });
const context = (nodes, edges = []) => ({ id: 'c', kind: 'context', categories: [{ id: 'Item', name: 'Item', fields: [] }], nodes, edges });
const nodeLabels = (picture) => picture.nodes.map((n) => n.label);
const nameLine = (data, limit) => pictureOf({ graph: context([item('i1', data)]), limit }).nodes[0].label;

test('REQ-GA-215: a step is labelled with its name, else its title, else its ID, over its category', () => {
  // Example: {name: "Ada", title: "Dr"} -> "Ada\nItem"; {title: "water"} -> "water\nItem"; {} -> "i1\nItem".
  const nodes = [item('i1', { name: 'Ada', title: 'Dr' }), item('i2', { title: 'water' }), item('i3')];
  // When the picture is made
  // Then
  assert.deepEqual(nodeLabels(pictureOf({ graph: context(nodes), limit: 50 })), ['Ada\nItem', 'water\nItem', 'i3\nItem']);
});

test('REQ-GA-215: an empty, blank or non-text name or title counts as missing', () => {
  // Example: {name: "", title: "water"} -> "water"; {name: "  ", title: 7} -> "i1"; {name: ["x"]} -> "i1".
  assert.equal(nameLine({ name: '', title: 'water' }, 50), 'water\nItem');
  assert.equal(nameLine({ name: '  ', title: 7 }, 50), 'i1\nItem');
  assert.equal(nameLine({ name: ['x'], title: '' }, 50), 'i1\nItem');
});

test('REQ-GA-215: a name of exactly the limit is in full; a longer one is limit-1 characters and an ellipsis; the category is never cut', () => {
  // Example (limit 3): "abc" -> "abc", "abcd" -> "ab…", the category "Item" stays.
  assert.equal(nameLine({ name: 'abc' }, 3), 'abc\nItem');
  assert.equal(nameLine({ name: 'abcd' }, 3), 'ab\u2026\nItem');
  assert.equal(nameLine({ title: 'abcd' }, 3), 'ab\u2026\nItem');
});

test('REQ-GA-215: characters are counted by code point, an emoji at the cut is never halved', () => {
  // Example (limit 3): "a😀b" (3 code points) in full; "a😀bc" -> "a😀…".
  assert.equal(nameLine({ name: 'a\u{1F600}b' }, 3), 'a\u{1F600}b\nItem');
  assert.equal(nameLine({ name: 'a\u{1F600}bc' }, 3), 'a\u{1F600}\u2026\nItem');
});

test('REQ-GA-215: without a usable limit nothing is shortened', () => {
  // Example: limit undefined, 0, -1, "5" or 2.5 -> the 80 characters in full.
  const name = 'a'.repeat(80);
  for (const limit of [undefined, null, 0, -1, '5', 2.5]) assert.equal(nameLine({ name }, limit), `${name}\nItem`, String(limit));
});

test('REQ-GA-215, REQ-GA-029: a line break in a name adds no label line; markup stays text', () => {
  // Example: "a\r\nb\nc" -> "a b c\nItem"; "<b>x</b>" -> as typed.
  assert.equal(nameLine({ name: 'a\r\nb\nc\rd\u2028e' }, 50), 'a b c d e\nItem');
  assert.equal(nameLine({ name: '<b>x</b>' }, 50), '<b>x</b>\nItem');
});

test('REQ-GA-217: a connection of a context graph carries its relation, shortened as a name; none without one', () => {
  // Example (limit 5): "leads" -> "leads", "leads to" -> "lead…", "a\nb" -> "a b", absent, "" or 3 -> no label.
  const nodes = [item('a'), item('b')];
  const edges = ['leads', 'leads to', 'a\nb', undefined, '', 3].map((relation, i) => link(`e${i}`, 'a', 'b', relation === undefined ? {} : { relation }));
  // When the picture is made
  const got = pictureOf({ graph: context(nodes, edges), limit: 5 }).edges;
  // Then
  assert.deepEqual(got.map((e) => e.label), ['leads', 'lead\u2026', 'a b', undefined, undefined, undefined]);
  assert.deepEqual(got.map((e) => 'label' in e), [true, true, true, false, false, false]);
});

test('REQ-GA-215, REQ-GA-217: a workflow graph is labelled as before and its connections carry no label', () => {
  // Example: data step "d" with a long name -> "d\ndata"; a connection with a relation -> no label.
  const graph = { id: 'w', nodes: [{ id: 'd', data: { type: 'data', name: 'Ada' } }], edges: [link('e', 'd', 'd', { relation: 'r' })] };
  // When the picture is made with a limit
  const got = pictureOf({ graph, limit: 2 });
  // Then
  assert.equal(got.nodes[0].label, 'd\ndata');
  assert.equal('label' in got.edges[0], false);
});

test('REQ-GA-200, REQ-GA-216: a proposed item is outlined dashed and its label says nothing of the state', () => {
  // Example: proposed "Ada" -> "Ada\nItem", borderDashes true.
  const [node] = pictureOf({ graph: context([item('p', { name: 'Ada', proposed: { document: 'd' } })]) }).nodes;
  assert.equal(node.label, 'Ada\nItem');
  assert.equal(node.shapeProperties?.borderDashes, true);
});

// ---- the page: viewer and panel

/** a page over a stand-in api holding `graph`; `me` is route 1's answer */
async function page(graph, me = { user: 'anna', limits: { label_chars: 5 } }) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const shows = [];
  const api = { me: async () => me, store: async () => ({ store: 'files', reachable: true, shown: 'live' }),
    listGraphs: async () => [{ id: graph.id, kind: graph.kind, version: 1, steps: graph.nodes.length, connections: graph.edges.length, description: '' }],
    readGraph: async () => ({ graph, version: 1, current: 1, author: 'anna', time: 't', problems: [], steps: {} }),
    readArrangement: async () => ({ positions: null }), changes: async () => [] };
  const makeDrawing = () => ({ show: (data) => shows.push(data), setOptions() {}, positions: () => ({}), onDragEnd() {}, onStabilized() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  await viewer.start();
  await viewer.open(graph.id);
  return { root, viewer, last: () => shows.at(-1) };
}
const field = (root, name) => root.querySelector(`[data-area=left-column] [data-field="${name}"]`)?.textContent ?? null;

const pair = () => context([item('n1', { name: 'Jonathan', proposed: { document: 'd', passages: ['p'], original: {} } }), item('n2')],
  [link('c1', 'n1', 'n2', { relation: 'reported it' }), link('c2', 'n2', 'n1')]);

test('REQ-GA-215, REQ-GA-217: the page takes the limit from route 1, also for a working copy', async () => {
  // Example: limits.label_chars 5 -> "Jona…\nItem" and "repo…"; a working copy the same.
  const graph = pair();
  const { viewer, last } = await page(graph);
  const labels = () => [last().nodes[0].label, last().edges[0].label];
  assert.deepEqual(labels(), ['Jona\u2026\nItem', 'repo\u2026']);
  // When the editor draws a working copy
  viewer.drawWorking({ description: null, nodes: graph.nodes, edges: graph.edges });
  // Then
  assert.deepEqual(labels(), ['Jona\u2026\nItem', 'repo\u2026']);
});

test('REQ-GA-215: an answer of route 1 without a usable limit shortens nothing', async () => {
  // Example: {user} or {limits: {}} -> "Jonathan\nItem".
  for (const me of [{ user: 'anna' }, { user: 'anna', limits: {} }]) {
    const { last } = await page(pair(), me);
    assert.equal(last().nodes[0].label, 'Jonathan\nItem');
  }
});

test('REQ-GA-216, REQ-GA-218: a selected step of a context graph has its state and its ID as lines of their own', async () => {
  // Example: n1 proposed -> "State: proposed", "ID: n1"; n2 -> "State: confirmed".
  const { root, viewer } = await page(pair());
  await viewer.selectStep('n1');
  assert.equal(field(root, 'state'), 'State: proposed');
  assert.equal(field(root, 'id'), 'ID: n1');
  assert.equal(root.querySelector('[data-field=id]').closest('button, a'), null);
  await viewer.selectStep('n2');
  assert.equal(field(root, 'state'), 'State: confirmed');
});

test('REQ-GA-216, REQ-GA-218: a workflow step has its ID and no state; a missing step no state', async () => {
  // Example: data step "d" -> "ID: d", no State line; missing "gone" in a context graph -> "ID: gone", no State line.
  const flow = await page({ id: 'w', kind: 'workflow', nodes: [{ id: 'd', data: { type: 'data' } }], edges: [] });
  await flow.viewer.selectStep('d');
  assert.equal(field(flow.root, 'id'), 'ID: d');
  assert.equal(field(flow.root, 'state'), null);
  const open = await page(context([item('n1')], []));
  open.viewer.drawWorking({ description: null, nodes: [item('n1')], edges: [link('c', 'n1', 'gone')] });
  await open.viewer.selectStep('gone');
  assert.equal(field(open.root, 'id'), 'ID: gone');
  assert.equal(field(open.root, 'state'), null);
});

test('REQ-GA-217: the panel of a connection of a context graph has the whole relation', async () => {
  // Example (limit 5): c1 -> "relation: reported it"; c2 without -> "relation: none"; a workflow connection has no relation line.
  const { root, viewer } = await page(pair());
  await viewer.selectConnection('c1');
  assert.equal(field(root, 'relation'), 'relation: reported it');
  await viewer.selectConnection('c2');
  assert.equal(field(root, 'relation'), 'relation: none');
  const flow = await page({ id: 'w', kind: 'workflow', nodes: [{ id: 'd', data: { type: 'data' } }], edges: [link('e', 'd', 'd', { role: 'x' })] });
  await flow.viewer.selectConnection('e');
  assert.equal(field(flow.root, 'relation'), null);
});

test('REQ-GA-217: in a comparison a changed connection says its change word only, an unchanged one nothing', async () => {
  // Example: c1 changed -> "changed"; c2 (with a relation) unchanged -> no label; step n1 added -> "Jona…\nItem · added".
  const graph = context([item('n1', { name: 'Jonathan' }), item('n2')], [link('c1', 'n1', 'n2', { relation: 'a' }), link('c2', 'n2', 'n1', { relation: 'b' })]);
  const { viewer, last } = await page(graph);
  // When a comparison is drawn
  viewer.drawPlayed({ graph, marks: { nodes: { n1: 'added' }, edges: { c1: 'changed' } }, begin: true });
  // Then
  assert.equal(last().nodes[0].label, 'Jona\u2026\nItem · added');
  assert.equal(last().edges[0].label, 'changed');
  assert.equal('label' in last().edges[1], false);
});

test('REQ-GA-217: in a playback every connection keeps its relation, a changed one with its change word', async () => {
  // Example (limit 5): c1 changed, relation "reported" -> "repo… · changed"; c2 unchanged -> "b"; c3 added, without a relation -> "added".
  const graph = context([item('n1'), item('n2')], [link('c1', 'n1', 'n2', { relation: 'reported' }), link('c2', 'n2', 'n1', { relation: 'b' }), link('c3', 'n1', 'n2')]);
  const { viewer, last } = await page(graph);
  // When a step of a playback is drawn
  viewer.drawPlayed({ graph, marks: { nodes: {}, edges: { c1: 'changed', c3: 'added' } }, begin: true, playback: true });
  // Then
  assert.deepEqual(last().edges.map((e) => e.label), ['repo\u2026 · changed', 'b', 'added']);
});

test('REQ-GA-217, REQ-GA-033: "Reset to layers" keeps the labels and marks of a playback and of a comparison', async () => {
  // Example: a comparison with n1 added and c1 changed, then the reset -> the same labels and change words as before it, c2 still without a label.
  const graph = context([item('n1'), item('n2')], [link('c1', 'n1', 'n2', { relation: 'a' }), link('c2', 'n2', 'n1', { relation: 'b' })]);
  const { viewer, last } = await page(graph);
  const drawn = () => [...last().nodes, ...last().edges].map((x) => [x.id, x.label, x.change]);
  for (const playback of [false, true]) {
    viewer.drawPlayed({ graph, marks: { nodes: { n1: 'added' }, edges: { c1: 'changed' } }, begin: true, playback });
    const before = drawn();
    // When the places are reset
    await viewer.layered();
    // Then
    assert.deepEqual(drawn(), before, playback ? 'playback' : 'comparison');
  }
});

// ---- the drawing

class DataSet {
  constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
  update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
  get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
}

/** `picture` drawn on a recording vis-network whose colours are the token names; {seen, listeners} */
function drawnOn(picture) {
  globalThis.getComputedStyle = (probe) => ({ getPropertyValue: (prop) => (prop === 'color' ? probe.style.value : 'sans-serif') });
  const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty(p, v) { this.value = v; } }, remove() {} }) };
  const seen = { options: [] };
  class Network {
    on() {} setOptions(o) { seen.options.push(o); } setData(d) { seen.data = d; } getPosition() { return { x: 0, y: 0 }; } getPositions() { return {}; }
  }
  const listeners = {};
  const win = { setTimeout() {}, addEventListener: (name, fn) => { listeners[name] = fn; } };
  visDrawing({ ownerDocument: doc }, { DataSet, Network }, win).show(picture, { physics: false, layout: 'free', edges: 'rounded' });
  return { seen, listeners };
}

test('REQ-GA-217: the drawing hands a plain connection label to vis-network, and keeps it through a light/dark change', () => {
  // Example: edge {label: "leads to"} -> vis edge with that label; after the theme event still that label, the edge font in --text-muted again.
  // Given a picture with a labelled and a plain connection
  const { seen, listeners } = drawnOn({ nodes: [], edges: [{ id: 'e', from: 'a', to: 'b', label: 'leads to' }, { id: 'f', from: 'b', to: 'a' }] });
  const handed = () => seen.data.edges.get().map((e) => [e.id, e.label]);
  assert.deepEqual(handed(), [['e', 'leads to'], ['f', undefined]]);
  // When the colour scheme changes
  seen.options.length = 0;
  listeners[THEME_CHANGED]();
  // Then
  assert.deepEqual(handed(), [['e', 'leads to'], ['f', undefined]]);
  assert.equal(seen.options.at(-1).edges.font.color, 'var(--text-muted)');
  // And the halo round the letters is a token too: the library's own is white, which hides them in a dark picture
  assert.equal(seen.options.at(-1).edges.font.strokeColor, 'var(--glass-solid)');
});

test('REQ-GA-016: a step under the pointer keeps the page\'s own fill, so its text stays readable in the dark scheme', () => {
  // Example: vis-network's default hover fill is light blue; with the light text of the dark scheme the name vanished.
  // Given a drawn step
  const { seen } = drawnOn({ nodes: [{ id: 'a', label: 'a', shape: 'box', marks: [] }], edges: [] });
  const [node] = seen.data.nodes.get();
  // Then the hover colours are the page's: the fill of the step at rest, the border of a selected one
  assert.deepEqual(node.color.hover, node.color.highlight);
  assert.equal(node.color.hover.background, node.color.background);
});
