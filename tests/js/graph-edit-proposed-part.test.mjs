// The side panel's `proposed` part (G-V4.BUILDER V-4, V-8 of the Verify draft, D-945 (4), (5); REQ-GA-079, REQ-GA-207, REQ-GA-209):
// not in the page at rest, and there while an item OR a connection is marked proposed. The page runs on the fake DOM over the IF-104 v3 mock.
// node --test tests/js/graph-edit-proposed-part.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { builderGraph, builderPage, settle } from '../helpers/builder_editor_page.mjs';
import { offered } from '../helpers/graph_view_page.mjs';

const mark = { run: 'b0', document: 'doc.md', sha256: '0'.repeat(63) + '1', passages: ['A leads to B.'], original: { relation: 'leads to' } };
const part = (root) => root.querySelector('[data-part="proposed"]');

/** two confirmed items and one connection between them that a build marked (a relation joining items the graph already held) */
function connectionOnly() {
  const g = builderGraph({ total: 2, proposed: 0 });
  g.edges = [{ id: 'e1', from: 'i01', to: 'i02', data: { relation: 'leads to', source: 'doc.md', proposed: mark } }];
  return g;
}

test('REQ-GA-079: with nothing marked the side panel has no proposed part, only its seven', async () => {
  const { root, editor } = await builderPage({ graph: builderGraph({ total: 2, proposed: 0 }) });
  await editor.edit();
  await settle();
  assert.equal(part(root), null, 'the proposed part is in the page at rest');
  assert.deepEqual([...root.querySelectorAll('[data-part]')].map((n) => n.getAttribute('data-part')).filter((n) => n === 'proposed'), []);
});

test('REQ-GA-207, 209: a marked connection between confirmed items shows the part and the control, and confirming clears it', async () => {
  const page = await builderPage({ graph: connectionOnly() });
  const { root, doc, editor } = page;
  await editor.edit();
  await settle();
  assert.ok(part(root), 'the proposed part is not offered for a marked connection');
  assert.equal(part(root).hidden, false);
  const button = root.querySelector('#confirm-all-proposed');
  assert.ok(button && offered(root, '#confirm-all-proposed'), 'confirm all proposed is not offered');
  button.click();
  await settle();
  const dialog = doc.body.querySelector('dialog[data-confirm-all]');
  assert.ok(dialog, 'the question is not asked');
  assert.match(dialog.textContent, /1 proposed connections/);
  dialog.querySelector('[data-answer=yes]').click();
  await settle();
  assert.deepEqual(editor.state().working.edges.filter((e) => e.data?.proposed), []);
  assert.equal(part(root), null, 'the part stays after the last mark is gone');
});
