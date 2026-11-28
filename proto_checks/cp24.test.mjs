// PROTOTYPE round 05 CP24 checks (node --test, D-609): the editor in VIEW's frame, layout A (in place) and B (side panel), for a workflow and a
// context graph, on the fake DOM of the product's JS tests (read only) and a scripted API. The browser walk is cp24_browser.py.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { register } from 'node:module';

// graph_app_edit/ holds only CP24's own files; the browser gets the rest from VIEW's page and round 05/06's editor through the server's fallback
// (graph_proto_app.py, /edit/). The same fallback for node: a module of graph_app_edit/ that is not there is taken from graph_app/, then graph_app_v2/.
register('data:text/javascript,' + encodeURIComponent(`
  import { existsSync } from 'node:fs';
  import { fileURLToPath } from 'node:url';
  export async function resolve(spec, context, next) {
    const parent = context.parentURL ?? '';
    if (spec.startsWith('./') && parent.includes('/graph_app_edit/')) {
      for (const folder of ['graph_app_edit', 'graph_app', 'graph_app_v2']) {
        const url = new URL(spec, parent.replace('/graph_app_edit/', '/' + folder + '/'));
        if (existsSync(fileURLToPath(url))) return next(url.href, context);
      }
    }
    return next(spec, context);
  }`));

const { installDocument, flush } = await import('../tests/js/fake-dom.mjs');
const { createViewer } = await import('../graph_app_edit/viewer.js');
const { createEditor } = await import('../graph_app_edit/editor.js');

const KINDS = JSON.parse(readFileSync(new URL('./kinds_answer.json', import.meta.url)));
const CATS = [{ id: 'claim', name: 'claim', fields: [{ name: 'text', label: 'the claim', input: 'text', required: true }] },
  { id: 'topic', name: 'topic', fields: [{ name: 'title', label: 'title', input: 'text', required: true }] }];
const GRAPHS = {
  'plan.a': { id: 'plan.a', kind: 'workflow', description: 'a workflow', nodes: [{ id: 'in', data: { type: 'data', value: 'x' } }], edges: [] },
  'ctx.lookup': { id: 'ctx.lookup', kind: 'context', description: 'a context graph', categories: CATS, relations: [{ name: 'about', from: ['claim'], to: ['topic'] }],
    nodes: [{ id: 't.water', data: { type: 'topic', title: 'water', source: 'owner' } }], edges: [] },
};

/** a scripted API: one version per graph unless keep was called; check names a rule while a claim has no text */
function fakeApi({ owner = true } = {}) {
  const kept = [];
  const read = (id, version) => ({ graph: structuredClone(GRAPHS[id]), version: version ?? 1 + kept.filter((k) => k.id === id).length,
    current: 1 + kept.filter((k) => k.id === id).length, author: 'owner', time: 'now', problems: [], steps: {} });
  return {
    kept,
    me: async () => ({ user: 'owner', owner }),
    store: async () => ({ store: 'files', reachable: true, shown: 'live' }),
    listGraphs: async () => Object.values(GRAPHS).map((g) => ({ id: g.id, kind: g.kind, description: g.description, version: 1 })),
    readGraph: async (id, version) => read(id, version),
    versions: async () => [{ version: 1, author: 'owner', time: 'now' }],
    readArrangement: async () => ({ positions: null }),
    kinds: async () => KINDS,
    toolbox: async () => [],
    check: async (id, g) => ({ rules: g.nodes.filter((n) => n.data.type === 'claim' && !n.data.text).map((n) => ({ rule: 'category', text: 'a field is missing', parts: [n.id] })) }),
    keep: async (id, g, expected, changes) => { kept.push({ id, g, expected, changes }); return { version: expected + 1, changed: true, entries: changes.length }; },
    restore: async () => ({ version: 2, restored: 1 }),
    saveArrangement: async (id, positions) => ({ saved: Object.keys(positions).length }),
  };
}

function drawingStub() {
  return () => ({ show() {}, setOptions() {}, positions: () => ({ in: { x: 1, y: 2 } }), onDragEnd() {}, onSelect() {} });
}

async function page(layout, graphId, opts) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const api = fakeApi(opts);
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing: drawingStub() });
  const editor = createEditor({ document: doc, viewer, api, layout });
  await viewer.start();
  await editor.start();
  await viewer.open(graphId);
  await flush();
  const area = (name) => root.querySelector(`[data-area=${name}]`);
  const inside = (name, id) => Boolean(area(name)?.querySelector(`#${id}`));
  return { doc, root, api, viewer, editor, area, inside };
}

test('CP24 layout A: Edit, add step, connect, Undo, Redo, Keep, Discard, Save arrangement in the actions row; rules, form and changes in the left column', async () => {
  const { root, editor, inside, viewer } = await page('A', 'plan.a');
  assert.ok(root.classList.contains('layout-a'));
  assert.equal(root.querySelector('[data-area=actions-row] [data-later=EDIT]'), null, 'the "comes with G-V4.EDIT" line gives way to the controls');
  await editor.startEdit();
  for (const id of ['edit-toggle', 'add-step', 'add-conn', 'undo', 'redo', 'keep', 'discard', 'save-arr']) assert.ok(inside('actions-row', id), id);
  for (const id of ['rules', 'detail', 'session-changes']) assert.ok(inside('left-column', id), id);
  assert.equal(root.querySelector('[data-area=edit-panel]'), null, 'no side panel in A');
  const left = root.querySelector('[data-left-edit]');
  const order = ['rules', 'detail', 'session-changes'].map((id) => left.querySelectorAll('*').indexOf(left.querySelector(`#${id}`)));
  assert.deepEqual([...order].sort((a, b) => a - b), order, 'rule report on top, the form, then the changes to keep');
  assert.ok(viewer.hooks.areas.selection.hidden, 'the read-only selection gives way to the form while editing');
});

test('CP24 layout B: a third column holds rule report, add step, connect, form, changes, Keep and Discard; the actions row keeps Edit, Undo, Redo, Save arrangement', async () => {
  const { root, editor, inside, area } = await page('B', 'plan.a');
  await editor.startEdit();
  assert.ok(root.classList.contains('layout-b') && root.classList.contains('editing'));
  for (const id of ['rules', 'add-step', 'add-conn', 'detail', 'session-changes', 'keep', 'discard']) assert.ok(inside('edit-panel', id), id);
  for (const id of ['edit-toggle', 'undo', 'redo', 'save-arr']) assert.ok(inside('actions-row', id), id);
  assert.ok(!inside('left-column', 'detail') && !inside('left-column', 'rules'), 'the left column stays read-only');
  assert.equal(area('edit-panel').hidden, false);
  editor.stopEdit();
  assert.equal(area('edit-panel').hidden, true, 'the side panel is gone when editing stops');
});

test('CP24 switch: changing the layout while editing keeps the working copy, the undo history and the form', async () => {
  const { doc, root, editor, inside } = await page('A', 'plan.a');
  await editor.startEdit();
  root.querySelector('#new-name').value = 'in2';
  root.querySelector('#new-kind').value = 'data';
  editor.addStep();
  await flush();
  assert.equal(editor.draft().nodes.length, 2);
  const switchBox = root.querySelector('#layout-switch');
  switchBox.value = 'B';
  switchBox.dispatchEvent({ type: 'change' });
  assert.equal(editor.layout(), 'B');
  assert.equal(editor.draft().nodes.length, 2, 'the working copy stays');
  assert.ok(inside('edit-panel', 'detail') && root.querySelector('#detail').textContent.includes('in2'), 'the form of the new step moved with it');
  assert.equal(root.querySelector('#undo').hasAttribute?.('disabled') ?? root.querySelector('#undo').getAttribute('disabled') !== null, false, 'Undo is still offered');
  editor.undo();
  await flush();
  assert.equal(editor.draft().nodes.length, 1);
  void doc;
});

test('CP24 edit mode enters and leaves: Edit hides while editing; Discard brings back the read-only view and nothing is kept', async () => {
  for (const layout of ['A', 'B']) {
    const { root, editor, api } = await page(layout, 'plan.a');
    assert.equal(root.querySelector('#edit-toggle').hidden, false, layout);
    assert.equal(root.querySelector('#keep').hidden, true, layout);
    await editor.startEdit();
    assert.equal(root.querySelector('#edit-toggle').hidden, true, layout);
    assert.equal(root.querySelector('#keep').hidden, false, layout);
    root.querySelector('#discard').click();
    assert.equal(editor.editing(), false, layout);
    assert.equal(root.querySelector('#edit-toggle').hidden, false, layout);
    assert.equal(api.kept.length, 0, layout);
  }
});

test('CP24 context graph in both layouts: kinds from its categories, the header button, a broken rule blocks Keep, a filled claim is kept', async () => {
  for (const layout of ['A', 'B']) {
    const { root, editor, api } = await page(layout, 'ctx.lookup');
    await editor.startEdit();
    const kinds = root.querySelector('#new-kind').querySelectorAll('option').map((o) => o.value);
    assert.deepEqual(kinds, ['claim', 'topic'], layout);
    assert.equal(root.querySelector('#edit-header').hidden, false, `${layout}: categories and relations offered for a context graph`);
    root.querySelector('#new-name').value = 'c.salt';
    root.querySelector('#new-kind').value = 'claim';
    editor.addStep();
    await flush();
    assert.match(root.querySelector('#rules').textContent, /category/, layout);
    assert.notEqual(root.querySelector('#keep').getAttribute('disabled'), null, `${layout}: Keep disabled while a rule is broken`);
    const form = root.querySelector('#detail');
    const input = (label) => form.querySelectorAll('input').find((i) => i.getAttribute('aria-label') === label);     // the fake DOM's selectors split at spaces
    input('the claim').value = 'salt water boils above 100 C';
    input('source note (where this comes from)').value = 'owner';
    form.querySelectorAll('button').find((b) => b.textContent.startsWith('Apply')).click();
    await flush();
    assert.equal(root.querySelector('#rules').children.length, 0, layout);
    assert.equal(root.querySelector('#keep').getAttribute('disabled'), null, `${layout}: Keep offered when every rule holds`);
    await editor.keep();
    assert.equal(api.kept.length, 1, layout);
    assert.ok(api.kept[0].g.categories, `${layout}: the header travels with the kept graph`);
  }
});

test('CP24 a workflow graph has no header button; an account other than the owner sees no editing control', async () => {
  const wf = await page('A', 'plan.a');
  await wf.editor.startEdit();
  assert.equal(wf.root.querySelector('#edit-header').hidden, true);
  const guest = await page('B', 'plan.a', { owner: false });
  for (const id of ['edit-toggle', 'save-arr', 'restore']) assert.equal(guest.root.querySelector(`#${id}`).hidden, true, id);
});
