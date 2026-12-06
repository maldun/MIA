// Node check of the connections of a build in the editor (G-V4.BUILDER, A-304, stage 2): TC-GA-209 of specs/mia/goals/G-V4.BUILDER/test-spec.md
// (REQ-GA-209, D-943), under TR-BUILDER-* (exact values; the page on the IF-104 v3 JS mock). The hooks it reads are those of
// page-interface-note.md of G-V4.BUILDER (`#confirm-selected`, `#confirm-all-proposed`, `editor.select`) and the editor's state(); a connection's
// mark is `data.proposed`, as `context_builder.saved_version` writes it. Every wait is bounded.
// Run with: node --test tests/acceptance/builder_edit_connections.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { builderGraph, builderPage, settle } from '../helpers/builder_editor_page.mjs';

const HASH = '0'.repeat(63) + '1';
const mark = (name) => ({ run: 'b0', document: 'doc.md', sha256: HASH, passages: [`${name} leads to the next.`], original: { relation: 'leads to' } });
const link = (id, from, to, proposed) => ({ id, from, to, data: { relation: 'leads to', source: proposed ? 'doc.md' : 'owner', ...(proposed ? { proposed: mark(id) } : {}) } });

/** ctx.t with items i01 to i05 marked proposed and i06 confirmed; the connections: e1 i01 -> i02, e2 i02 -> i03, e3 i03 -> i06 (one end confirmed
 *  already), e4 i04 -> i05, all marked proposed, and e5 i05 -> i06 which the owner made (not marked) */
function graph() {
  const g = builderGraph({ total: 6, proposed: 5 });
  g.edges = [link('e1', 'i01', 'i02', true), link('e2', 'i02', 'i03', true), link('e3', 'i03', 'i06', true), link('e4', 'i04', 'i05', true), link('e5', 'i05', 'i06', false)];
  return g;
}
/** the ids of the connections of a working copy or stored graph that carry the proposed mark */
const markedEdges = (g) => g.edges.filter((e) => e.data?.proposed).map((e) => e.id);
const markedNodes = (g) => g.nodes.filter((n) => n.data?.proposed).map((n) => n.id);
async function confirm({ root, editor }, selected) {
  assert.equal(typeof editor.select, 'function', 'editor.select is not there (page-interface-note.md of G-V4.BUILDER, section 1)');
  await editor.select(selected);
  await settle();
  const button = root.querySelector('#confirm-selected');
  assert.ok(button, '#confirm-selected is not in the page (page-interface-note.md of G-V4.BUILDER, section 1)');
  button.click();
  await settle();
}

test('TC-GA-209 REQ-GA-209: a connection loses its proposed mark when both its ends are confirmed, not before; keep writes it', async () => {
  // Example: e1 i01 -> i02: confirm i01 -> e1 still marked; confirm i02 too -> e1 unmarked. e3 i03 -> i06 loses it with i03 alone (i06 is confirmed).
  // Given the editor on ctx.t in an editing session: 5 items and 4 connections marked proposed
  const page = await builderPage({ graph: graph() });
  const { editor } = page;
  await editor.edit();
  assert.deepEqual(markedEdges(editor.state().working), ['e1', 'e2', 'e3', 'e4']);
  // When the owner confirms i01, one end of e1
  await confirm(page, ['i01']);
  // Then every connection is still marked
  assert.deepEqual(markedEdges(editor.state().working), ['e1', 'e2', 'e3', 'e4']);
  // When the owner confirms i02, the other end of e1
  await confirm(page, ['i02']);
  // Then e1 lost its mark, e2 (i03 still marked) did not
  assert.deepEqual(markedEdges(editor.state().working), ['e2', 'e3', 'e4']);
  // When the owner confirms i03
  await confirm(page, ['i03']);
  // Then e2 (i02, i03) and e3 (i03 and the confirmed i06) lost theirs; e4 (i04, i05 marked) did not
  assert.deepEqual(markedEdges(editor.state().working), ['e4']);
  // And the connection the owner made, e5, is unchanged and still not marked
  assert.equal(editor.state().working.edges.find((e) => e.id === 'e5').data.proposed, undefined);
  // And the items confirmed so far are exactly i01 to i03
  assert.deepEqual(markedNodes(editor.state().working), ['i04', 'i05']);
  // When the owner keeps
  await editor.keep();
  await settle();
  // Then the stored version holds e4 as the only marked connection
  const stored = (await (await page.mock.fetch('/api/v2/graphs/ctx.t')).json()).graph;
  assert.deepEqual(markedEdges(stored), ['e4']);
  assert.deepEqual(markedNodes(stored), ['i04', 'i05']);
});

test('TC-GA-209 REQ-GA-209: confirm all proposed leaves no connection marked', async () => {
  // Example: 5 items and 4 connections marked -> confirm all, yes -> no item and no connection marked.
  // Given the editor on the same graph in an editing session
  const page = await builderPage({ graph: graph() });
  const { root, doc, editor } = page;
  await editor.edit();
  // When the owner chooses 'confirm all proposed' and answers yes
  const button = root.querySelector('#confirm-all-proposed');
  assert.ok(button, '#confirm-all-proposed is not in the page (page-interface-note.md of G-V4.BUILDER, section 1)');
  button.click();
  await settle();
  const dialog = doc.body.querySelector('dialog[data-confirm-all]');
  assert.ok(dialog, 'dialog[data-confirm-all] is not open (page-interface-note.md of G-V4.BUILDER, section 1)');
  dialog.querySelector('[data-answer=yes]').click();
  await settle();
  // Then neither an item nor a connection is marked
  assert.deepEqual(markedNodes(editor.state().working), []);
  assert.deepEqual(markedEdges(editor.state().working), []);
});
