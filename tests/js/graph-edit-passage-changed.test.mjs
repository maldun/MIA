// TC-GA-211 (REQ-GA-210) and TC-GA-212 (REQ-GA-211) at the JS level on the fake DOM over the IF-104 v3 mock: the panel of a built item and of a built
// connection shows `changed: <document> -> <passage>` after a passage whose mark entry is `changed`, nothing for a verbatim one or a mark without
// `passage_match`. Written with T-10 (A-314, A-315); the browser form (Firefox) is not written here.
// node --test tests/js/graph-edit-passage-changed.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { builderGraph, builderPage, settle } from '../helpers/builder_editor_page.mjs';

const CHANGED = [{ document: 'I', passage: 'i' }, { document: '.', passage: '' }];
const markOf = (passages, match, original) => ({ run: 'b0', document: 'doc.md', sha256: '0'.repeat(63) + '1', passages, ...(match ? { passage_match: match } : {}), original });
const verbatim = { match: 'verbatim', changes: [] };
const changed = { match: 'changed', changes: CHANGED };
const flat = (root, selector) => root.querySelectorAll(selector).map((n) => n.textContent.replace(/\s+/g, ' ').trim());

function withMarks(itemMark, edgeMark, edgeRelation = 'leads to') {
  const g = builderGraph({ total: 2, proposed: 0 });
  g.nodes[0].data.proposed = itemMark;
  g.edges = [{ id: 'e1', from: 'i01', to: 'i02', data: { relation: edgeRelation, source: 'doc.md', ...(edgeMark ? { proposed: edgeMark } : {}) } }];
  return g;
}

test('TC-GA-211: an item with a verbatim and a changed passage shows changed after the second only', async () => {
  // Example: "Item 01 is named here." verbatim, "item 01 is named here" changed I -> i, . -> nothing.
  const mark = markOf(['Item 01 is named here.', 'item 01 is named here'], [verbatim, changed], { name: 'Item 01' });
  const { root, viewer } = await builderPage({ graph: withMarks(mark, null) });
  await viewer.selectStep('i01');
  await settle();
  assert.deepEqual(flat(root, '[data-source-passage]'), ['passage: Item 01 is named here.', 'passage: item 01 is named here']);
  assert.deepEqual(flat(root, '[data-passage-changed]'), ['changed: I → i, . → (nothing)']);
  // the hook follows its passage directly
  const passage = root.querySelectorAll('[data-source-passage]')[1];
  assert.equal(passage.nextSibling?.getAttribute('data-passage-changed') !== null, true, 'the changed line does not follow its passage');
});

test('TC-GA-211: a mark without passage_match shows no changed', async () => {
  const mark = markOf(['Item 01 is named here.'], null, { name: 'Item 01' });
  const { root, viewer } = await builderPage({ graph: withMarks(mark, null) });
  await viewer.selectStep('i01');
  await settle();
  assert.equal(flat(root, '[data-source-passage]').length, 1);
  assert.equal(root.querySelector('[data-passage-changed]'), null);
});

test('TC-GA-212: a connection of a build shows file, passages, changed after the second, and the original relation', async () => {
  // Example: relation "leads to" differs from its original "points at" -> original shown with the field marked.
  const mark = markOf(['Item 01 leads to item 02.', 'item 01 leads to item 02'], [verbatim, changed], { relation: 'points at' });
  const { root, viewer } = await builderPage({ graph: withMarks(null, mark) });
  await viewer.selectConnection('e1');
  await settle();
  assert.deepEqual(flat(root, '[data-source-document]'), ['file: doc.md']);
  assert.equal(flat(root, '[data-source-passage]').length, 2);
  assert.deepEqual(flat(root, '[data-passage-changed]'), ['changed: I → i, . → (nothing)']);
  assert.ok(flat(root, '[data-original] [data-original-field=relation]')[0].includes('points at'));
  // the parts stand before the stored text, as for an item
  const text = root.querySelector('[data-stored-text]');
  assert.ok(text, 'no stored text');
  assert.equal(root.querySelector('[data-source-document]').parentNode, text.parentNode);
});

test('TC-GA-212: a connection without a mark shows none of these', async () => {
  const { root, viewer } = await builderPage({ graph: withMarks(null, null) });
  await viewer.selectConnection('e1');
  await settle();
  for (const s of ['[data-source-document]', '[data-source-passage]', '[data-passage-changed]', '[data-original]', '[data-proposed]']) assert.equal(root.querySelector(s), null, s);
});
