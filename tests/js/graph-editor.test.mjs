// The editor core (graph_app/editor.js, G-V4.EDIT T-04, REQ-GA-056, 061, 062, 067, 069): the cases the protected page checks leave open.
// The page runs on the fake DOM over the IF-104 v3 JS mock with the protected helpers. Run: node --test tests/js/graph-editor.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { seededV3Mock, editorPageWith, settle } from '../helpers/graph_edit_page.mjs';
import { offered, textOf } from '../helpers/graph_view_page.mjs';

async function opened(ids, open) {
  const mock = await seededV3Mock(ids);
  const page = await editorPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open(open);
  await settle();
  return page;
}
const writes = (mock) => mock.requests.filter((r) => r.method !== 'GET' && r.path !== '/api/login' && !r.path.endsWith('/check'));

test('REQ-GA-056: Edit is offered on the current version of an editable kind only', async () => {
  // Example: cp2.multi version 4 -> Edit offered; version 2 -> not offered, edit() opens nothing; odd.plan (kind plan) -> not offered.
  // (odd.plan, not ctx.one: context graphs are editable since G-V4.CONTEXT's A-230)
  // Given cp2.multi open at its current version
  const { root, viewer, editor } = await opened(['cp2.multi', 'odd.plan'], 'cp2.multi');
  // Then Edit is offered
  assert.equal(offered(root, '#edit-start'), true);
  // When an older version is shown
  await viewer.showVersion(2);
  await settle();
  // Then Edit is not offered and edit() opens no session
  assert.equal(offered(root, '#edit-start'), false);
  await editor.edit();
  assert.equal(editor.state().editing, false);
  // When a graph of a kind that is not editable is opened
  await viewer.open('odd.plan');
  await settle();
  // Then Edit is not offered
  assert.equal(offered(root, '#edit-start'), false);
});

test('REQ-GA-061: the answer of an older check never replaces the report of a newer change', async () => {
  // Example: change 1 (cycle) checked slowly, change 2 (Undo) checked at once -> after both answers no rule is shown.
  // Given cp2.multi in edit mode, and the first check held back until the second has answered
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  const routes = mock.fetch;
  let release;
  const held = new Promise((resolve) => { release = resolve; });
  let first = true;
  mock.fetch = async (input, init = {}) => {
    if (first && String(input).endsWith('/check')) {
      first = false;
      const answer = await routes(input, init);
      await held;
      return answer;
    }
    return routes(input, init);
  };
  // When a cycle is added (its check held) and undone (its check answered)
  await editor.connect('var.out', 'step.write');
  root.querySelector('#connect-add').click();
  await settle();
  await editor.undo();
  release();
  await settle();
  // Then the report is the newer one: no rule, Keep offered
  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
  assert.equal(offered(root, '#edit-keep'), true);
});

test('REQ-GA-062: keep() with a broken rule sends nothing', async () => {
  // Example: cycle added -> Keep disabled; keep() -> no PUT.
  // Given cp2.multi in edit mode with a cycle
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  await editor.connect('var.out', 'step.write');
  root.querySelector('#connect-add').click();
  await settle();
  // When keep is asked
  await editor.keep();
  // Then nothing was written and the session goes on
  assert.deepEqual(writes(mock), []);
  assert.equal(editor.state().editing, true);
});

test('REQ-GA-061: a check that does not answer is said, and Keep waits for a report', async () => {
  // Example: the store does not answer (503) -> [data-edit-message] says the rules could not be checked; Keep disabled.
  // Given cp2.multi in edit mode, the store then unreachable
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  mock.unreachable = true;
  // When a step is added
  await editor.addStep('data');
  // Then the side panel says so and Keep is not offered
  assert.ok(textOf(root, '[data-edit-message]').includes('could not be checked'), textOf(root, '[data-edit-message]'));
  assert.equal(offered(root, '#edit-keep'), false);
});

test('REQ-GA-069: leaving the page while changes are not kept raises the browser warning', async () => {
  // Example: one change -> beforeunload prevented with returnValue ""; no change -> not prevented.
  // Given a page with a window, cp2.multi in edit mode
  const mock = await seededV3Mock(['cp2.multi']);
  const listeners = [];
  const page = await editorPageWith({ mock });
  page.doc.defaultView = { addEventListener: (type, fn) => listeners.push([type, fn]) };
  // the editor looks the window up when the session opens
  await page.viewer.start();
  await page.viewer.open('cp2.multi');
  await settle();
  await page.editor.edit();
  const leave = () => {
    const event = { returnValue: undefined, defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
    for (const [type, fn] of listeners) if (type === 'beforeunload') fn(event);
    return event;
  };
  // When the page is left with no change
  // Then nothing asks
  assert.equal(leave().defaultPrevented, false);
  // When it is left with one change
  await page.editor.addStep('data');
  const event = leave();
  // Then the browser's warning is asked for
  assert.equal(event.defaultPrevented, true);
  assert.equal(event.returnValue, '');
});

test('REQ-GA-070: Restore beside a history entry restores only, and Edit takes the Restore buttons out of a history already open', async () => {
  // Example: cp2.multi history open, Restore beside 2 clicked (the entry's own click shows a version) -> one restore, version 5 shown,
  // no read of version 2 afterwards; history opened again, Edit -> no button[data-restore] left.
  // Given cp2.multi with its history open
  const { root, viewer, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await viewer.openHistory();
  // When Restore beside version 2 is clicked
  root.querySelector('button[data-restore="2"]').click();
  await settle();
  // Then one restore was sent, no version 2 was read for showing, and version 5 is shown
  assert.equal(writes(mock).length, 1);
  assert.equal(mock.requests.filter((r) => r.method === 'GET' && r.query?.version === '2').length, 0);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'));
  // When the history is opened again and Edit chosen
  await viewer.openHistory();
  assert.equal(root.querySelectorAll('button[data-restore]').length, 4);
  await editor.edit();
  // Then no Restore is left in it; after Discard the buttons come back
  assert.equal(root.querySelectorAll('button[data-restore]').length, 0);
  await editor.discard();
  await settle();
  assert.equal(root.querySelectorAll('button[data-restore]').length, 4);
});

test('REQ-GA-075: the lists of the profile are read when a session starts; an unreadable list leaves only the stored value to choose', async () => {
  // Example: no toolbox read before Edit; Edit -> one GET /api/v2/toolbox; toolbox answering 503 -> step.write's choice offers '' and t4.
  // Given cp2.multi open, and a second page whose store does not answer the toolbox
  const { mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  const toolboxReads = () => mock.requests.filter((r) => r.path === '/api/v2/toolbox').length;
  assert.equal(toolboxReads(), 0);
  // When Edit is chosen
  await editor.edit();
  // Then the toolbox was read once
  assert.equal(toolboxReads(), 1);
  const other = await opened(['cp2.multi'], 'cp2.multi');
  const routes = other.mock.fetch;
  other.mock.fetch = async (input, init) => (String(input).endsWith('/toolbox')
    ? new Response(JSON.stringify({ error: 'store_unreachable' }), { status: 503 }) : routes(input, init));
  await other.editor.edit();
  await other.viewer.selectStep('step.write');
  await settle();
  // And there the stored tool stays the one choice besides the empty one
  assert.deepEqual(other.root.querySelectorAll('[data-form-field="toolbox_id"] option').map((o) => o.value), ['', 't4']);
});

test('REQ-GA-090: a start check that does not answer leaves the rules unchecked: no "No rule is broken.", the problem said', async () => {
  // Example: cp2.multi, store unreachable at Edit -> session opens, no [data-rules-ok], no [data-rule], [data-edit-message] "could not be checked".
  // Given cp2.multi open, the store then unreachable
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  mock.unreachable = true;
  // When the owner chooses Edit
  await editor.edit();
  // Then the session runs, but the panel claims no rule result and says the check failed
  assert.equal(editor.state().editing, true);
  assert.equal(root.querySelector('[data-rules-ok]'), null);
  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
  assert.ok(textOf(root, '[data-edit-message]').includes('could not be checked'), textOf(root, '[data-edit-message]'));
  assert.equal(offered(root, '#edit-keep'), false);
});
