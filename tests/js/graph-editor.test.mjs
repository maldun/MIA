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
  // Example: cp2.multi version 4 -> Edit offered; version 2 -> not offered, edit() opens nothing; ctx.one (context) -> not offered.
  // Given cp2.multi open at its current version
  const { root, viewer, editor } = await opened(['cp2.multi', 'ctx.one'], 'cp2.multi');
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
  await viewer.open('ctx.one');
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
