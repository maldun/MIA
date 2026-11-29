// The viewer's editor interface (graph_app/viewer.js, G-V4.EDIT page-interface-note.md section 2, finding 19, D-668): what an editor added
// to the viewer can hear and ask. Run: node --test tests/js/graph-viewer-editor.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument, flush } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';

const version = (n) => ({ graph: { id: 'g', nodes: [{ id: 'a', data: { type: 'data' } }, { id: 'b', data: { type: 'data' } }],
  edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }] }, version: n, current: 2, author: 'anna', time: `t${n}`, problems: [], steps: {} });

function page() {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const reads = [];
  const rec = { shows: [], connecting: [], connect: null, select: null, places: { a: { x: 1, y: 2 } } };
  const api = { me: async () => ({}), store: async () => ({ store: 'files', reachable: true }), listGraphs: async () => [{ id: 'g', description: '' }],
    readGraph: async (id, n) => { reads.push([id, n ?? null]); return version(n ?? 2); }, readArrangement: async () => ({ positions: null }),
    versions: async () => [{ version: 1, author: 'anna', time: 't1' }, { version: 2, author: 'anna', time: 't2' }] };
  const makeDrawing = () => ({ show: (data, options) => rec.shows.push({ data, options }), setOptions() {}, positions: () => rec.places,
    onDragEnd() {}, onStabilized() {}, onSelect: (fn) => { rec.select = fn; },
    setConnecting: (on) => rec.connecting.push(on), onConnect: (fn) => { rec.connect = fn; } });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  return { root, reads, rec, viewer };
}
const shownIds = (rec) => rec.shows.at(-1).data.nodes.map((n) => n.id);

test('section 2: onOpened hears the read answer after open, showVersion and reopen', async () => {
  // Example: open g -> answer of version 2; showVersion(1) -> version 1; reopen -> version 2 read again.
  // Given the viewer with a listener
  const { reads, viewer } = page();
  const heard = [];
  viewer.onOpened((answer) => heard.push(answer.version));
  await viewer.start();
  // When g is opened, version 1 shown and the graph read again
  await viewer.open('g');
  await viewer.showVersion(1);
  await viewer.reopen();
  // Then the listener heard each read answer, and reopen read the current version of g
  assert.deepEqual(heard, [2, 1, 2]);
  assert.deepEqual(reads, [['g', null], ['g', 1], ['g', null]]);
});

test('section 2: onSelection hears every selection: a step, a connection, nothing, also from a click in the picture', async () => {
  // Example: selectStep a -> {step: a}; selectConnection e1 -> {connection: e1}; selectNothing -> {}; picture click on b -> {step: b}.
  // Given g opened and a listener
  const { root, rec, viewer } = page();
  const heard = [];
  viewer.onSelection((s) => heard.push(s));
  await viewer.start();
  await viewer.open('g');
  // When the owner selects in turn
  await viewer.selectStep('a');
  await viewer.selectConnection('e1');
  await viewer.selectNothing();
  rec.select({ step: 'b' });
  await flush();
  // Then each was heard, and the left column kept its read-only fields
  assert.deepEqual(heard, [{ step: 'a' }, { connection: 'e1' }, {}, { step: 'b' }]);
  assert.equal(root.querySelectorAll('[data-area=left-column] input, [data-area=left-column] select, [data-area=left-column] textarea').length, 0);
});

test('section 2: drawWorking draws a working copy at the places shown, lists its steps and selects them; null draws the stored version', async () => {
  // Example: working copy with a new step n1 -> drawn a, b, n1, a at its shown place (1, 2), step list a, b, n1; selectStep n1 -> {step: n1};
  // connecting on; drawWorking(null) -> a, b again, connecting off.
  // Given g opened
  const { root, rec, viewer } = page();
  const heard = [];
  viewer.onSelection((s) => heard.push(s));
  await viewer.start();
  await viewer.open('g');
  const stored = shownIds(rec);
  // When a working copy with one more step is drawn and its new step selected
  const working = { description: '', nodes: [...version(2).graph.nodes, { id: 'n1', data: { type: 'data' } }], edges: version(2).graph.edges };
  viewer.drawWorking(working);
  const drawn = rec.shows.at(-1).data.nodes;
  const listed = root.querySelectorAll('[data-step-id]').map((e) => e.dataset.stepId);
  await viewer.selectStep('n1');
  const heading = root.querySelector('[data-area=left-column] h3').textContent;
  // And the stored version is drawn again
  viewer.drawWorking(null);
  // Then
  assert.deepEqual(drawn.map((n) => n.id), ['a', 'b', 'n1']);
  assert.deepEqual([drawn[0].x, drawn[0].y], [1, 2]);
  assert.deepEqual(listed, ['a', 'b', 'n1']);
  assert.deepEqual(heard, [{ step: 'n1' }]);
  assert.equal(heading, 'step n1');
  assert.deepEqual(shownIds(rec), stored);
  assert.deepEqual(root.querySelectorAll('[data-step-id]').map((e) => e.dataset.stepId), ['a', 'b']);
  assert.deepEqual(rec.connecting, [false, true, false]);
});

test('section 4: a connecting drag in the drawn working copy reaches the editor through the viewer', async () => {
  // Example: drawWorking(copy), the drawing reports {from: a, to: b} -> the viewer's onConnect hears {from: a, to: b}.
  // Given g opened, a working copy drawn and a listener
  const { rec, viewer } = page();
  const heard = [];
  viewer.onConnect((c) => heard.push(c));
  await viewer.start();
  await viewer.open('g');
  viewer.drawWorking(version(2).graph);
  // When the drawing reports a connecting drag
  rec.connect({ from: 'a', to: 'b' });
  // Then the listener heard it
  assert.deepEqual(heard, [{ from: 'a', to: 'b' }]);
});

test('section 2: positions are the drawing\'s places; areas are the actions row, the left column and the picture', async () => {
  // Example: positions() -> {a: {x: 1, y: 2}}; areas() -> the elements with data-area actions-row, left-column, picture.
  const { root, viewer } = page();
  await viewer.start();
  const before = viewer.positions();
  await viewer.open('g');
  const { actionsRow, leftColumn, picture } = viewer.areas();
  assert.deepEqual(before, {});
  assert.deepEqual(viewer.positions(), { a: { x: 1, y: 2 } });
  assert.deepEqual([actionsRow, leftColumn, picture], ['actions-row', 'left-column', 'picture'].map((n) => root.querySelector(`[data-area=${n}]`)));
});

test('section 2, REQ-GA-069: guardLeaving is asked before open and showVersion; false leaves everything as it is, reopen does not ask', async () => {
  // Example: guard answers false -> open('g') and showVersion(1) read nothing and draw nothing; true -> both read; reopen never asks.
  // Given g opened and a guard answering false
  const { reads, rec, viewer } = page();
  await viewer.start();
  await viewer.open('g');
  let answer = false;
  let asked = 0;
  viewer.guardLeaving(async () => { asked += 1; return answer; });
  const drawn = rec.shows.length;
  // When the owner opens g again and chooses version 1
  await viewer.open('g');
  await viewer.showVersion(1);
  const refused = [reads.length, rec.shows.length];
  await viewer.reopen();
  const afterReopen = asked;
  answer = true;
  await viewer.showVersion(1);
  // Then nothing was read or drawn while the guard said no, reopen did not ask, and a yes lets the version be read
  assert.deepEqual(refused, [1, drawn]);
  assert.equal(afterReopen, 2);
  assert.equal(asked, 3);
  assert.deepEqual(reads.at(-1), ['g', 1]);
});

test('section 2: decorateHistory is called for every history entry after it is drawn, with its version and whether it is current', async () => {
  // Example: history of g (versions 1, 2; current 2) -> fn(item of 2, 2, true), fn(item of 1, 1, false); a button added stays in the item.
  // Given g opened and a decorator that adds a button
  const { root, viewer } = page();
  const seen = [];
  viewer.decorateHistory((item, n, current) => { seen.push([item.dataset.version, n, current]); if (!current) item.append(root.ownerDocument.createElement('button')); });
  await viewer.start();
  await viewer.open('g');
  // When the history is opened
  await viewer.openHistory();
  // Then each entry was handed over once
  assert.deepEqual(seen, [['2', 2, true], ['1', 1, false]]);
  assert.equal(root.querySelectorAll('[data-version="1"] button').length, 1);
});

test('REQ-GA-017 (changed, A-213): showEditState puts the editor\'s word into the status line; a newly drawn version says read-only again', async () => {
  // Example: g version 2 -> "... · read-only"; showEditState('editable') -> "... · editable"; drawWorking(copy) keeps it; showVersion(1) -> "read-only".
  // Given g opened; the status line of a viewer without an editor's word
  const { root, viewer } = page();
  const status = () => root.querySelector('[role=status]').textContent;
  await viewer.start();
  viewer.showEditState('editing');          // nothing shown yet: nothing changes
  await viewer.open('g');
  assert.ok(status().endsWith(' · read-only'), status());
  // When the editor says editable, then editing while it draws a working copy
  viewer.showEditState('editable');
  const editable = status();
  viewer.showEditState('editing');
  viewer.drawWorking(version(2).graph);
  // Then the status line ends in each word in turn
  assert.ok(editable.endsWith(' · version 2 · stored by anna · t2 · editable'), editable);
  assert.ok(status().endsWith(' · editing'), status());
  // When another version is drawn
  await viewer.showVersion(1);
  // Then it says read-only until the editor says otherwise
  assert.ok(status().endsWith(' · version 1 of 2 · stored by anna · t1 · read-only'), status());
});
