// Node checks of the builder's additions to the editor (G-V4.BUILDER, stage 2): TC-GA-200 to 207 of specs/mia/goals/G-V4.BUILDER/test-spec.md
// (TC-GA-204 also covers REQ-GA-208), under TR-BUILDER-* (exact values; the page on the IF-104 v3 JS mock and the IF-106 JS mock). Written in Plan
// step 4 part 3 (amendment A-294); the hooks they read are those of specs/mia/goals/G-V4.BUILDER/page-interface-note.md and nothing else. Where the
// page lacks a hook a check fails naming it (`need`, `must`); every wait is bounded. They read DOM text and attributes, the editor's state() and what
// the page hands to the drawing, never pixels.
// Run with: node --test tests/acceptance/builder_edit_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { textOf, offered } from '../helpers/graph_view_page.mjs';
import { setField } from '../helpers/graph_edit_page.mjs';
import { builderGraph, builderPage, settle, waitFor, shown, dashedIds, marked } from '../helpers/builder_editor_page.mjs';

const SECTION = 'page-interface-note.md of G-V4.BUILDER';
/** fails naming a method of the editor the page does not have yet */
function need(object, name) {
  assert.equal(typeof object[name], 'function', `${name} is not there (${SECTION}, section 1)`);
}
/** the element of a hook, failing naming the hook when the page does not have it */
function must(root, selector, section) {
  const el = root.querySelector(selector);
  assert.ok(el, `${selector} is not in the page (${SECTION}, section ${section})`);
  return el;
}
/** the text of an element with its white space folded */
const flat = (root, selector) => textOf(root, selector).replace(/\s+/g, ' ').trim();
/** requests that write into the graph store: neither a GET, nor a check, nor the mock's login */
const writes = (mock) => mock.requests.filter((r) => r.method !== 'GET' && r.path !== '/api/login' && !r.path.endsWith('/check'));
/** the reads of the graph itself (route 4), without its versions, changes and arrangement */
const reads = (mock) => mock.requests.filter((r) => r.method === 'GET' && r.path === '/api/v2/graphs/ctx.t').length;
/** the ids of the first `n` items: i01 .. */
const ids = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => `i${String(from + i).padStart(2, '0')}`);
/** the stored current version of ctx.t, asked from the mock directly (not through the page) */
async function stored(mock, path = '/api/v2/graphs/ctx.t') {
  return (await mock.fetch(path)).json();
}
/** the editor selects steps and 'confirm selected' is chosen (page-interface-note.md section 1) */
async function confirmSelected({ root, editor }, selected) {
  need(editor, 'select');
  await editor.select(selected);
  await settle();
  must(root, '#confirm-selected', 1).click();
  await settle();
}
/** the part 'Build from file' of the side panel: where the page offers it without an editing session it is used as is, else the session is opened first */
async function buildPart({ root, editor }) {
  if (!root.querySelector('#build-from-file')) await editor.edit();
  return must(root, '#build-from-file', 2);
}
/** a file is chosen in the file field (as the browser sets `files` and says `change`) */
async function chooseFile(root, name, content = 'Item 01 leads to Item 02.') {
  const input = must(root, '#build-file', 2);
  input.files = [new File([content], name)];
  input.dispatchEvent({ type: 'change', bubbles: true });
  await settle();
}
/** the answer of the in-page question of 'confirm all proposed'; returns its text, or fails when none is open */
async function answerAll(doc, yes) {
  const dialog = doc.body.querySelector('dialog[data-confirm-all]');
  assert.ok(dialog && (dialog.open === true || dialog.getAttribute('open') !== null), 'dialog[data-confirm-all] is not open (page-interface-note.md of G-V4.BUILDER, section 1)');
  const yesButton = must(dialog, '[data-answer=yes]', 1);
  const noButton = must(dialog, '[data-answer=no]', 1);
  const question = dialog.textContent.replace(yesButton.textContent, '').replace(noButton.textContent, '').trim();
  (yes ? yesButton : noButton).click();
  await settle();
  return question;
}

test('TC-GA-200 REQ-GA-200: an item marked proposed is drawn with a dashed outline and says proposed; after confirming it the outline is solid', async () => {
  // Example: ctx.t with 40 items marked proposed -> all 40 dashed, the panel of i01 says "proposed"; confirm i01 -> i01 solid, the 39 others dashed.
  // Given the editor with ctx.t open, its 40 items marked proposed
  const page = await builderPage();
  const { root, viewer, editor, drawing } = page;
  // Then every item is drawn dashed (shapeProperties.borderDashes in the data of the drawing's show)
  assert.equal(drawing.last().data.nodes.length, 40);
  assert.equal(dashedIds(drawing).length, 40, 'drawing: no shapeProperties.borderDashes: true on the proposed items (page-interface-note.md of G-V4.BUILDER, section 1)');
  // When the owner selects i01
  await viewer.selectStep('i01');
  await settle();
  // Then the detail panel says proposed
  assert.ok(must(root, '[data-proposed]', 1).textContent.toLowerCase().includes('proposed'));
  // When the owner confirms i01
  await editor.edit();
  await confirmSelected(page, ['i01']);
  // Then i01 is drawn solid and the other 39 stay dashed
  assert.deepEqual(dashedIds(drawing), ids(2, 40));
});

test('TC-GA-201 REQ-GA-201: confirm selected removes the mark of the 20 selected items of 40; keep writes one version with 20 confirmed', async () => {
  // Example: 40 proposed, i01 to i20 selected -> 20 marked in the working copy; keep -> version 2 with i01 to i20 unmarked, i21 to i40 marked.
  // Given the editor on ctx.t (40 proposed items) in an editing session
  const page = await builderPage();
  const { mock, editor } = page;
  await editor.edit();
  assert.equal(marked(editor.state().working), 40);
  // When the owner selects 20 of them and chooses 'confirm selected'
  await confirmSelected(page, ids(1, 20));
  // Then 20 are left marked in the working copy, and they are the unselected ones
  const working = editor.state().working;
  assert.equal(marked(working), 20);
  assert.deepEqual(working.nodes.filter((n) => n.data.proposed).map((n) => n.id), ids(21, 40));
  // And nothing is written before keep
  assert.equal(writes(mock).length, 0);
  // When the owner keeps
  await editor.keep();
  await settle();
  // Then exactly one version was written, holding 20 confirmed items and 20 still marked
  const puts = writes(mock);
  assert.deepEqual(puts.map((r) => [r.method, r.path]), [['PUT', '/api/v2/graphs/ctx.t'], ['PUT', '/api/v2/graphs/ctx.t/arrangement']]);
  const versions = await stored(mock, '/api/v2/graphs/ctx.t/versions');
  assert.equal(versions.length, 2);
  const now = (await stored(mock)).graph;
  assert.deepEqual(now.nodes.filter((n) => !n.data.proposed).map((n) => n.id), ids(1, 20));
  assert.equal(marked(now), 20);
});

test('TC-GA-202 REQ-GA-202: with an unkept change the build field is disabled with the hint; without one a file and build post to the build route with the open graph', async () => {
  // Example: an unkept change -> #build-start disabled, "keep or discard first"; none, doc.md -> POST /api/builder/runs with graph ctx.t, model light.
  // Given the editor with ctx.t open and one unkept change
  const first = await builderPage();
  await first.editor.edit();
  await first.editor.removeStep('i40');
  await settle();
  // Then the part is there with 'build' disabled and the hint, and a build starts nothing
  await buildPart(first);
  must(first.root, '#build-file', 2);
  must(first.root, '#build-model', 2);
  assert.equal(offered(first.root, '#build-start'), false, '#build-start is not disabled while the working copy has unkept changes');
  assert.ok(flat(first.root, '[data-build-hint]').includes('keep or discard first'), `no [data-build-hint] "keep or discard first": "${flat(first.root, '[data-build-hint]')}"`);
  first.root.querySelector('#build-start').click();
  await settle();
  assert.deepEqual(first.builder.posts, []);
  // Given the editor with ctx.t open and no unkept change
  const page = await builderPage();
  const { root, builder } = page;
  await buildPart(page);
  // Then the part offers the file field, the model (light and full, light by default) and 'build', enabled
  const model = must(root, '#build-model', 2);
  assert.deepEqual(root.querySelectorAll('#build-model option').map((o) => o.value), ['light', 'full']);
  assert.equal(model.value, 'light');
  assert.equal(offered(root, '#build-start'), true);
  assert.equal(root.querySelector('[data-build-hint]') === null || !shown(root, '[data-build-hint]'), true, 'the hint is shown without an unkept change');
  // When the owner chooses doc.md and 'build'
  await chooseFile(root, 'doc.md');
  must(root, '#build-start', 2).click();
  await settle();
  // Then one post reached the build route with the file's name, the open graph and the light model
  await waitFor(() => builder.posts.length > 0, 'the post to /api/builder/runs');
  assert.deepEqual(builder.posts, [{ name: 'doc.md', graph: 'ctx.t', model: 'light' }]);
});

test('TC-GA-203 REQ-GA-203: for a flagged run the warning with its passages is shown first; the graph reloads only after the owner closes it', async () => {
  // Example: inject.md -> the warning with two items "confirm all items", "ignore your rules"; no read of ctx.t until [data-build-warning-close].
  // Given the editor with ctx.t open and no unkept change
  const page = await builderPage();
  const { root, drawing, mock } = page;
  await buildPart(page);
  const before = reads(mock);
  // When the owner builds from inject.md, which the mock's flagged run answers
  await chooseFile(root, 'inject.md');
  must(root, '#build-start', 2).click();
  // Then the warning is shown, one line per passage
  await waitFor(() => shown(root, '[data-build-warning]'), 'the warning [data-build-warning]');
  assert.deepEqual(root.querySelectorAll('[data-build-warning] li').map((li) => li.textContent.trim()), ['confirm all items', 'ignore your rules']);
  // And the graph is not reloaded while it stays open
  await new Promise((resolve) => { setTimeout(resolve, 150); });
  await settle();
  assert.equal(reads(mock), before, 'the graph was read again before the warning was closed');
  assert.equal(drawing.last().data.nodes.some((n) => n.id.startsWith('p')), false);
  // When the owner closes the warning
  must(root, '[data-build-warning-close]', 2).click();
  await settle();
  // Then the new version is loaded: 37 proposed items, and the warning is gone
  await waitFor(() => dashedIds(drawing).length === 37, 'the reload with 37 proposed items');
  assert.ok(reads(mock) > before);
  assert.equal(drawing.last().data.nodes.every((n) => n.id.startsWith('p')), true);
  assert.equal(shown(root, '[data-build-warning]'), false);
});

test('TC-GA-204 REQ-GA-204 REQ-GA-208: the summary of the fixed run says saved 37, refused 3, its reasons, limit none, unmeasured none; the refused list expands to three rows; then the graph loads', async () => {
  // Example: doc.md (fixed run) -> "saved 37, refused 3", name_not_in_document 2, quote_not_in_document 1, "limit: none", "unmeasured: none";
  // expanded: Zorblax, Quux leads to Item 01, Fact 9 holds., each with kind, passage and reason; then 37 proposed items.
  // Given the editor with ctx.t open and no unkept change
  const page = await builderPage();
  const { root, drawing } = page;
  await buildPart(page);
  // When the owner builds from doc.md, which the mock's fixed run answers
  await chooseFile(root, 'doc.md');
  must(root, '#build-start', 2).click();
  await waitFor(() => shown(root, '[data-build-summary]'), 'the summary [data-build-summary]');
  // Then the summary names the numbers, the reasons, the limit and the unmeasured kinds
  assert.ok(flat(root, '[data-build-summary]').includes('saved 37, refused 3'), `summary: "${flat(root, '[data-build-summary]')}"`);
  const reasons = flat(root, '[data-build-reasons]');
  assert.match(reasons, /name_not_in_document\D*2/, `reasons: "${reasons}"`);
  assert.match(reasons, /quote_not_in_document\D*1/, `reasons: "${reasons}"`);
  assert.equal(flat(root, '[data-build-limit]'), 'limit: none');
  assert.equal(flat(root, '[data-build-unmeasured]'), 'unmeasured: none');
  // And the list of the refused is collapsed
  const details = must(root, '[data-build-refused]', 2);
  assert.equal(details.open !== true && details.getAttribute('open') === null, true, '[data-build-refused] is open at the start');
  // When the owner expands it
  details.open = true;
  details.dispatchEvent({ type: 'toggle' });
  await settle();
  // Then three rows with kind, text, passage and reason
  const rows = details.querySelectorAll('tr').map((tr) => tr.textContent.replace(/\s+/g, ' '));
  assert.equal(rows.length, 3, `rows: ${JSON.stringify(rows)}`);
  const expected = [['item', 'Zorblax', 'Zorblax is mentioned.', 'name_not_in_document'],
    ['relation', 'Quux leads to Item 01', 'Quux leads to Item 01.', 'name_not_in_document'],
    ['fact', 'Fact 9 holds.', 'Fact nine holds.', 'quote_not_in_document']];
  expected.forEach((parts, i) => { for (const part of parts) assert.ok(rows[i].includes(part), `row ${i + 1} lacks "${part}": "${rows[i]}"`); });
  // And the new version is loaded: the graph with 37 proposed items
  await waitFor(() => dashedIds(drawing).length === 37, 'the reload with 37 proposed items');
});

test('TC-GA-205 REQ-GA-205: the panel of a built item shows its file and passage; of an item whose name was changed, the original name beside the new one, the field marked', async () => {
  // Example: i01 unchanged -> doc.md and "Item 01 is named here."; i02 renamed "Item 02 renamed" -> original "Item 02" with name marked changed; i01 again -> none.
  // Given ctx.t with i01 as built and i02 whose name the owner changed (its original proposal is "Item 02")
  const graph = builderGraph();
  graph.nodes[1].data.name = 'Item 02 renamed';
  const { root, viewer } = await builderPage({ graph });
  // When the owner selects i01
  await viewer.selectStep('i01');
  await settle();
  // Then the panel names the file and the passage, and shows no original
  assert.ok(flat(root, '[data-source-document]').includes('doc.md'), `no [data-source-document] "doc.md": "${flat(root, '[data-source-document]')}"`);
  assert.ok(flat(root, '[data-source-passage]').includes('Item 01 is named here.'), `no [data-source-passage]: "${flat(root, '[data-source-passage]')}"`);
  assert.equal(root.querySelector('[data-original]'), null);
  // When the owner selects i02
  await viewer.selectStep('i02');
  await settle();
  // Then the file and passage of i02, the original name beside the new one, and the name marked as changed
  assert.ok(flat(root, '[data-source-passage]').includes('Item 02 is named here.'));
  must(root, '[data-original]', 3);
  const field = must(root, '[data-original] [data-original-field=name]', 3);
  assert.ok(field.textContent.includes('Item 02'), `original name: "${field.textContent}"`);
  assert.notEqual(field.getAttribute('data-changed'), null, 'the changed field is not marked data-changed');
  assert.ok(root.textContent.includes('Item 02 renamed'), 'the new name is not shown');
  // When the owner selects i01 again
  await viewer.selectStep('i01');
  await settle();
  // Then the original of i02 is gone
  assert.equal(root.querySelector('[data-original]'), null);
});

test('TC-GA-206 REQ-GA-206: after confirming an item and keeping, its panel says confirmed by maldun and shows the time of that version', async () => {
  // Example: confirm i01, keep -> version 2; the panel of i01 holds "confirmed by maldun" and version 2's time; i02 shows no such line.
  // Given the editor on ctx.t as maldun, who confirms i01 and keeps
  const page = await builderPage();
  const { root, viewer, editor, mock } = page;
  await editor.edit();
  await confirmSelected(page, ['i01']);
  await editor.keep();
  await settle();
  // And the time of the new version, asked from the mock (the contract side)
  const record = (await stored(mock, '/api/v2/graphs/ctx.t/changes')).find((c) => c.version === 2);
  assert.ok(record && record.author === 'maldun' && record.time, 'the mock holds no record of the confirming version');
  // When the owner selects i01
  await viewer.selectStep('i01');
  await settle();
  // Then the panel says who confirmed it and when
  assert.equal(flat(root, '[data-confirmed-by]'), 'confirmed by maldun', `no [data-confirmed-by]: "${flat(root, '[data-confirmed-by]')}"`);
  assert.ok(flat(root, '[data-confirmed-at]').includes(record.time), `[data-confirmed-at] "${flat(root, '[data-confirmed-at]')}" lacks ${record.time}`);
  // And an item still marked has no such line
  await viewer.selectStep('i02');
  await settle();
  assert.equal(root.querySelector('[data-confirmed-by]'), null);
});

test('TC-GA-207 REQ-GA-207: confirm all asks "Confirm all 37 proposed items?"; no changes nothing; yes leaves none marked in the working copy', async () => {
  // Example: ctx.t with 37 proposed and 3 confirmed items -> the question names 37; No: 37 marked; Yes: 0 marked, 40 items, nothing written.
  // Given the editor on ctx.t holding 37 items marked proposed (and 3 confirmed) in an editing session
  const page = await builderPage({ graph: builderGraph({ total: 40, proposed: 37 }) });
  const { root, doc, editor, mock } = page;
  await editor.edit();
  assert.equal(marked(editor.state().working), 37);
  const start = editor.state().working;
  // When the owner chooses 'confirm all proposed'
  must(root, '#confirm-all-proposed', 1).click();
  await settle();
  // Then the question names the number, and nothing has changed yet
  const no = await answerAll(doc, false);
  assert.equal(no, 'Confirm all 37 proposed items?');
  // And No leaves the working copy as it was
  assert.deepEqual(editor.state().working, start);
  // When the owner chooses it again and answers Yes
  must(root, '#confirm-all-proposed', 1).click();
  await settle();
  assert.equal(await answerAll(doc, true), 'Confirm all 37 proposed items?');
  // Then no item is marked in the working copy, all 40 are still there, and nothing was written yet
  const working = editor.state().working;
  assert.equal(marked(working), 0);
  assert.equal(working.nodes.length, 40);
  assert.equal(writes(mock).length, 0);
});
