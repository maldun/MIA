// Layout B, focus order, owner only and text in the editor (graph_app/editor.js, G-V4.EDIT T-06, REQ-GA-079, 083, 086, 087): the cases the
// browser checks see only in Firefox, here on the fake DOM over the IF-104 v3 JS mock. Run: node --test tests/js/graph-editor-layout.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { seededV3Mock, editorPageWith, settle } from '../helpers/graph_edit_page.mjs';
import { HOSTILE, textOf } from '../helpers/graph_view_page.mjs';

async function opened(ids, open, login = true) {
  const mock = await seededV3Mock(ids, { login });
  const page = await editorPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open(open);
  await settle();
  return page;
}
const areasOf = (root) => Array.from(root.children).flatMap((c) => (c.getAttribute('data-area') ? [c.getAttribute('data-area')]
  : Array.from(c.children).map((e) => e.getAttribute('data-area'))));
const EDITOR_CONTROLS = ['#edit-start', '#edit-undo', '#edit-redo', '#restore-shown', '[data-restore]', '[data-area=side-panel]', 'dialog[data-confirm]'];

test('REQ-GA-086: the second account gets no editing control, and edit() opens nothing', async () => {
  // Example: ben on cp2.multi, history open, version 2 shown -> none of Edit, Undo, Redo, Restore, the side panel, the confirmation.
  // Given ben on cp2.multi with its history open and version 2 shown
  const { root, doc, viewer, editor } = await opened(['cp2.multi'], 'cp2.multi', 'ben');
  await viewer.openHistory();
  await viewer.showVersion(2);
  await settle();
  // Then no editing control is in the page
  for (const selector of EDITOR_CONTROLS) assert.equal(doc.body.querySelectorAll(selector).length, 0, selector);
  // When edit() is called anyway on the current version
  await viewer.showVersion(4);
  await settle();
  await editor.edit();
  // Then no session opens
  assert.equal(editor.state().editing, false);
  assert.equal(root.querySelectorAll('[data-area=side-panel]').length, 0);
});

test('REQ-GA-086: the owner gets Edit and the history Restore buttons', async () => {
  // Example: anna on cp2.multi, history open -> #edit-start and three button[data-restore].
  // Given anna on cp2.multi with its history open
  const { root, viewer } = await opened(['cp2.multi'], 'cp2.multi');
  await viewer.openHistory();
  // Then Edit and Restore are there
  assert.equal(root.querySelectorAll('#edit-start').length, 1);
  assert.equal(root.querySelectorAll('button[data-restore]').length, 3);
});

test('REQ-GA-083 REQ-GA-079: the actions row comes before the left column, the side panel after the picture and before the history', async () => {
  // Example: areas in document order graph-list, search-band, other-things, actions-row, left-column, picture, side-panel, history-row, status-bar.
  // Given cp2.multi open for the owner
  const { root, editor } = await opened(['cp2.multi'], 'cp2.multi');
  // Then the actions row is before the left column in document order (the Tab order, D-672)
  assert.deepEqual(areasOf(root), ['graph-list', 'search-band', 'other-things', 'actions-row', 'left-column', 'picture', 'history-row', 'status-bar']);
  // When the owner chooses Edit
  await editor.edit();
  // Then the side panel is between the picture and the history, and the page is marked as editing for the grid
  assert.deepEqual(areasOf(root), ['graph-list', 'search-band', 'other-things', 'actions-row', 'left-column', 'picture', 'side-panel', 'history-row', 'status-bar']);
  assert.equal(root.classList.contains('editing'), true);
  // When the owner discards (nothing changed)
  await editor.discard();
  // Then the mark is gone with the side panel
  assert.equal(root.classList.contains('editing'), false);
  assert.equal(root.querySelectorAll('[data-area=side-panel]').length, 0);
});

test('REQ-GA-087: a connection in the changes names its ends as text', async () => {
  // Example: sample.code, connection from the hostile step to var.out -> the change reads "added connection e.. from <hostile> to var.out".
  // Given sample.code in edit mode
  const { root, editor } = await opened(['sample.code'], 'sample.code');
  await editor.edit();
  // When a connection from the hostile step is added through the form
  await editor.connect(HOSTILE, 'var.out');
  root.querySelector('#connect-add').click();
  await settle();
  // Then the change names both ends literally
  const id = editor.state().entries[0].target;
  assert.equal(textOf(root, '[data-change="1"]').trim(), `added connection ${id} from ${HOSTILE} to var.out`);
});

test('REQ-GA-087: the editor modules never write markup', () => {
  // Example: editor.js and edit-panel.js contain no innerHTML, outerHTML, insertAdjacentHTML or document.write.
  for (const file of ['editor.js', 'edit-panel.js']) {
    // Given the module's source
    const source = readFileSync(new URL(`../../graph_app/${file}`, import.meta.url), 'utf8');
    // Then it names no way to put markup into the page
    assert.deepEqual(source.match(/innerHTML|outerHTML|insertAdjacentHTML|document\.write/g), null, file);
  }
});

test('REQ-GA-083: during a session Edit stays a tab stop, marked aria-disabled, and choosing it again changes nothing', async () => {
  // Example: cp2.multi, Edit, one step added -> #edit-start without disabled, aria-disabled "true"; clicked -> still one entry; after Discard aria-disabled "false".
  // Given cp2.multi in edit mode with one step added
  const { root, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  await editor.addStep('data');
  const edit = root.querySelector('#edit-start');
  // Then Edit can take the focus but says it is not available
  assert.equal(edit.getAttribute('disabled'), null);
  assert.equal(edit.getAttribute('aria-disabled'), 'true');
  // When it is chosen again
  edit.click();
  await settle();
  // Then the session and its change stay as they were
  assert.equal(editor.state().entries.length, 1);
  // When the owner discards and says Yes
  const done = editor.discard();
  await settle();
  root.ownerDocument.body.querySelector('[data-confirm-yes]').click();
  await done;
  await settle();
  // Then Edit is available again
  assert.equal(edit.getAttribute('aria-disabled'), 'false');
});
