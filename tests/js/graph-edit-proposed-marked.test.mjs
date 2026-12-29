// TC-GA-210 (REQ-GA-207, REQ-GA-209) at the JS level on the fake DOM over the IF-104 v3 mock: the `proposed` part and 'confirm all proposed' show
// while an item or a connection is marked, not when nothing is. Written after V-4/V-8 (editor.js); green at once. The browser form (Firefox) is not written here.
// node --test tests/js/graph-edit-proposed-marked.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { builderGraph, builderPage, settle } from '../helpers/builder_editor_page.mjs';
import { offered } from '../helpers/graph_view_page.mjs';

const mark = { run: 'b0', document: 'doc.md', sha256: '0'.repeat(63) + '1', passages: ['A leads to B.'], original: { relation: 'leads to' } };
const part = (root) => root.querySelector('[data-part="proposed"]');
const marked = (working) => working.nodes.filter((n) => n.data?.proposed).length + working.edges.filter((e) => e.data?.proposed).length;

function withMarkedConnection(proposedItems) {
  const g = builderGraph({ total: 2, proposed: proposedItems });
  g.edges = [{ id: 'e1', from: 'i01', to: 'i02', data: { relation: 'leads to', source: 'doc.md', proposed: mark } }];
  return g;
}

test('TC-GA-210: a marked connection only shows the part and the control', async () => {
  const { root, editor } = await builderPage({ graph: withMarkedConnection(0) });
  await editor.edit();
  await settle();
  assert.ok(part(root));
  assert.ok(offered(root, '#confirm-all-proposed'));
});

test('TC-GA-210: an item and a connection marked show them; confirm all and yes clears both and the part goes', async () => {
  const { root, doc, editor } = await builderPage({ graph: withMarkedConnection(1) });
  await editor.edit();
  await settle();
  assert.ok(part(root));
  assert.ok(offered(root, '#confirm-all-proposed'));
  root.querySelector('#confirm-all-proposed').click();
  await settle();
  doc.body.querySelector('dialog[data-confirm-all] [data-answer=yes]').click();
  await settle();
  assert.equal(marked(editor.state().working), 0);
  assert.equal(part(root), null);
  assert.equal(root.querySelector('#confirm-all-proposed'), null);
});

test('TC-GA-210: nothing marked: neither the part nor the control, no proposed part among the parts', async () => {
  const { root, editor } = await builderPage({ graph: builderGraph({ total: 2, proposed: 0 }) });
  await editor.edit();
  await settle();
  assert.equal(part(root), null);
  assert.equal(root.querySelector('#confirm-all-proposed'), null);
  // the graph editor's page has its own data-part set (the build part and more); the seven of TC-GA-066 are the workflow editor's, so only `proposed` is checked
  assert.ok(![...root.querySelectorAll('[data-part]')].some((n) => n.getAttribute('data-part') === 'proposed'));
});
