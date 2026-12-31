// The new graph form of G-V4.CTXQUALITY S1b (REQ-GA-212, 213, 214, 223): the client of route 15, the words of a refusal and the form on the page.
// Run: node --test tests/js/graph-new-form.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { httpApi } from '../../graph_app/api.js';
import { createRefusal } from '../../graph_app/new-graph.js';
import { GraphApiV4Mock } from '../helpers/mocks/if_104_v4_graph_api.mjs';
import { fixtureVersions, textOf, listed } from '../helpers/graph_view_page.mjs';
import { editorPageWith, settle, setField, answerConfirm } from '../helpers/graph_edit_page.mjs';

const CREATE = '/api/v2/graphs';
const posts = (mock) => mock.requests.filter((r) => r.method === 'POST' && r.path === CREATE);
const q = (root, selector) => root.querySelector(selector);
const message = (root) => textOf(root, '[data-new-graph-message]');

/** the owner's page over the v4 mock with cp2.multi; `before(mock)` scripts the mock before the page asks anything */
async function page({ before } = {}) {
  const mock = new GraphApiV4Mock();
  for (const v of fixtureVersions()) if (v.graph.id === 'cp2.multi') mock.seed(structuredClone(v.graph), v.author);
  await mock.fetch('/api/login', { method: 'POST', body: JSON.stringify({ user: 'anna', password: 'pw-anna' }), headers: { Origin: mock.origin } });
  before?.(mock);
  const p = await editorPageWith({ mock });
  await p.viewer.start();
  await settle();
  return p;
}

/** answers requests `method path` with `status` and `body` while `times` lasts */
function answer(mock, method, path, status, body, times = 1) {
  const routes = mock.fetch;
  let left = times;
  mock.fetch = async (input, init = {}) => {
    const url = new URL(String(input), mock.origin);
    if (left === 0 || (init.method ?? 'GET').toUpperCase() !== method || url.pathname !== path) return routes(input, init);
    left -= 1;
    mock.requests.push({ method, path, query: {}, body: init.body === undefined ? undefined : JSON.parse(init.body) });
    return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  };
}

async function fill(root, { id, description, kind }) {
  if (q(root, 'form[data-new-graph]').hidden) q(root, '#new-graph').click();
  await settle();
  if (id !== undefined) await setField(root, '[data-new-field=id]', id);
  if (description !== undefined) await setField(root, '[data-new-field=description]', description);
  if (kind !== undefined) await setField(root, '[data-new-field=kind]', kind);
}
async function create(root) { q(root, '#new-graph-create').click(); await settle(); }

test('REQ-GA-213: createGraph sends POST /api/v2/graphs with id and kind, and a description only when one is given', async () => {
  // Example: ({id: 'a', kind: 'context', description: ''}) -> body {"id": "a", "kind": "context"}; with 'why' -> the description is in it.
  const calls = [];
  const fetchFn = async (url, init) => { calls.push({ url, init }); return new Response(JSON.stringify({ graph: 'a', kind: 'context', version: 1 }), { status: 200 }); };
  const answered = await httpApi(fetchFn).createGraph({ id: 'a', kind: 'context', description: '' });
  await httpApi(fetchFn).createGraph({ id: 'a', kind: 'context', description: 'why' });
  assert.deepEqual(answered, { graph: 'a', kind: 'context', version: 1 });
  assert.deepEqual([calls[0].url, calls[0].init.method], ['/api/v2/graphs', 'POST']);
  assert.deepEqual(JSON.parse(calls[0].init.body), { id: 'a', kind: 'context' });
  assert.deepEqual(JSON.parse(calls[1].init.body), { id: 'a', kind: 'context', description: 'why' });
});

test('REQ-GA-223: each refusal of the create route is said in words with its parts', () => {
  // Example: 409 graph_exists -> "exists"; 422 invalid id -> the characters allowed and no number 64; rules_broken -> every rule's text.
  const words = (status, code, detail) => createRefusal({ status, code, detail });
  assert.match(words(409, 'graph_exists', {}), /graph with this ID exists/i);
  const id = words(422, 'invalid', { detail: 'id' });
  assert.ok(id.includes('A-Z') && /too long/.test(id) && !id.includes('64'), id);
  assert.match(words(422, 'invalid', { detail: 'kind' }), /kind/i);
  assert.ok(words(422, 'invalid', { detail: 'body' }).includes('body'));
  assert.ok(words(422, 'unknown_kind', { kind: 'plan' }).includes('plan'));
  assert.ok(words(422, 'not_editable', { kind: 'demo', reason: 'no profile' }).includes('no profile'));
  assert.ok(words(422, 'not_editable', { kind: 'demo' }).includes('demo'));
  const rules = words(422, 'rules_broken', { rules: [{ rule: 'R1', text: 'first text', parts: ['graph'] }, { rule: 'R2', text: 'second text', parts: [] }] });
  assert.ok(rules.includes('first text') && rules.includes('second text'), rules);
  assert.ok(words(422, 'refused', { rule: 'R9', detail: 'why' }).includes('why'));
  assert.match(words(401, 'unauthenticated', {}), /log in/i);
  assert.match(words(403, 'not_owner', {}), /owner/i);
  assert.match(words(503, 'store_unreachable', {}), /live store does not answer/);
  assert.ok(words(500, null, {}).includes('500'));
  assert.ok(createRefusal(new TypeError('fetch failed')).includes('no answer'));
});

test('REQ-GA-223: markup in a refusal stays text on the page', async () => {
  // Example: a rule text "<img ...>" from the backend is shown as these characters, and no img element is made.
  const hostile = '<img src=x onerror=alert(1)>';
  const { root, mock } = await page();
  answer(mock, 'POST', CREATE, 422, { error: 'rules_broken', rules: [{ rule: 'R', parts: [], text: hostile }] });
  await fill(root, { id: 'x1', kind: 'context' });
  await create(root);
  assert.ok(message(root).includes(hostile));
  assert.equal(q(root, 'img'), null);
});

test('REQ-GA-212: the button opens and closes the form and says so; opening focuses the ID field', async () => {
  // Example: click -> form shown, aria-expanded true, focus in the ID field; click again -> hidden, typed ID kept.
  const { root, doc } = await page();
  const button = q(root, '#new-graph');
  const form = q(root, 'form[data-new-graph]');
  assert.deepEqual([form.hidden, button.getAttribute('aria-expanded'), button.getAttribute('aria-controls')], [true, 'false', form.id]);
  button.click();
  await settle();
  assert.deepEqual([form.hidden, button.getAttribute('aria-expanded')], [false, 'true']);
  assert.equal(doc.activeElement, q(root, '[data-new-field=id]'));
  await setField(root, '[data-new-field=id]', 'kept');
  button.click();
  await settle();
  assert.deepEqual([form.hidden, q(root, '[data-new-field=id]').value], [true, 'kept']);
});

test('REQ-GA-213: a typed description is sent, and Enter (the form\'s submit) creates once without reloading', async () => {
  // Example: ID x2, description "notes", submit event -> one POST with all three keys; the event is prevented.
  const { root, mock } = await page();
  await fill(root, { id: 'x2', description: 'notes', kind: 'context' });
  const prevented = !q(root, 'form[data-new-graph]').dispatchEvent({ type: 'submit' });
  await settle();
  assert.equal(prevented, true);
  assert.deepEqual(posts(mock).map((r) => r.body), [{ id: 'x2', kind: 'context', description: 'notes' }]);
});

test('REQ-GA-213: the Create button does not also submit the form', async () => {
  // Example: the click on the submit button is prevented, so the browser sends no second submit.
  const { root } = await page();
  await fill(root, { id: 'x3' });
  assert.equal(q(root, '#new-graph-create').click(), false);
});

test('REQ-GA-213: two clicks on Create while the first is unanswered send one request', async () => {
  // Example: click, click, then settle -> one POST.
  const { root, mock } = await page();
  await fill(root, { id: 'x4' });
  q(root, '#new-graph-create').click();
  q(root, '#new-graph-create').click();
  await settle();
  assert.equal(posts(mock).length, 1);
});

test('REQ-GA-214: after success the form is closed and empty, and a typed filter is emptied so that the new graph is listed', async () => {
  // Example: filter "cp2" typed, create x5 -> the filter box is empty, every graph is listed with x5, x5 open in the status bar (Verify S1b F-14).
  const { root, viewer } = await page();
  const all = listed(root);
  await setField(root, '#graph-filter', 'cp2');
  assert.deepEqual(listed(root), ['cp2.multi']);
  await fill(root, { id: 'x5', description: 'd' });
  await create(root);
  assert.equal(q(root, 'form[data-new-graph]').hidden, true);
  assert.deepEqual([q(root, '[data-new-field=id]').value, q(root, '[data-new-field=description]').value, message(root)], ['', '', '']);
  assert.equal(q(root, '#graph-filter').value, '');
  assert.deepEqual([...listed(root)].sort(), [...all, 'x5'].sort());
  assert.equal(q(root, '[data-graph-id="x5"]').getAttribute('aria-current'), 'true');
  assert.ok(textOf(root, '[data-area=status-bar]').includes('x5'));
});

test('REQ-GA-214: the entry of the new graph is scrolled into the visible part of the list', async (t) => {
  // Example: create x8 -> the last scroll asked for is the entry x8, to the nearest edge; opening cp2.multi by hand asks for none.
  const { root, viewer } = await page();
  const scrolled = [];
  const element = Object.getPrototypeOf(q(root, '#new-graph'));
  element.scrollIntoView = function (options) { scrolled.push([this.dataset.graphId, options.block]); };
  t.after(() => { delete element.scrollIntoView; });
  await viewer.open('cp2.multi');
  assert.deepEqual(scrolled, []);
  await fill(root, { id: 'x8' });
  await create(root);
  assert.deepEqual(scrolled, [['x8', 'nearest']]);
});

test('REQ-GA-214: a refused create leaves the typed filter', async () => {
  // Example: filter "cp2" typed, create with the ID in use -> refusal in the form, filter still "cp2".
  const { root } = await page();
  await setField(root, '#graph-filter', 'cp2');
  await fill(root, { id: 'cp2.multi' });
  await create(root);
  assert.notEqual(message(root), '');
  assert.deepEqual([q(root, '#graph-filter').value, listed(root)], ['cp2', ['cp2.multi']]);
});

test('REQ-GA-214: a list that cannot be read after the create is said in the band, and the new graph is still opened', async () => {
  // Example: GET /api/v2/graphs answers 500 after the create -> band says "was created", x6 open, form closed.
  const { root, mock } = await page();
  await fill(root, { id: 'x6' });
  answer(mock, 'GET', CREATE, 500, {}, 1);
  await create(root);
  assert.match(textOf(root, '[data-status-band]'), /was created.*500/);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('x6'));
  assert.equal(q(root, 'form[data-new-graph]').hidden, true);
});

test('REQ-GA-214: with changes not kept the new graph is opened only after the owner agreed', async () => {
  // Example: editing cp2.multi with one change, create x7 -> question; No -> x7 listed, cp2.multi still open and edited.
  const { root, viewer, editor } = await page();
  await viewer.open('cp2.multi');
  await settle();
  await editor.edit();
  await editor.addStep('data');
  await fill(root, { id: 'x7' });
  await create(root);
  await answerConfirm(root, false);
  assert.ok(listed(root).includes('x7'));
  assert.ok(textOf(root, '[data-area=status-bar]').startsWith('Graph statuscp2.multi'), textOf(root, '[data-area=status-bar]'));
  assert.equal(editor.state().editing, true);
});

test('REQ-GA-223: a 503 makes the page read-only: New graph and Create are disabled, what was typed is kept', async () => {
  // Example: create answers 503 store_unreachable -> both buttons disabled, fields unchanged, no further POST; store back -> offered again.
  const { root, mock, viewer } = await page();
  answer(mock, 'POST', CREATE, 503, { error: 'store_unreachable' });
  await fill(root, { id: 'x8', description: 'keep me' });
  await create(root);
  const disabled = () => ['#new-graph', '#new-graph-create'].map((s) => q(root, s).getAttribute('disabled') !== null);
  assert.deepEqual(disabled(), [true, true]);
  assert.match(message(root), /live store does not answer/);
  await create(root);
  assert.equal(posts(mock).length, 1);
  assert.deepEqual([q(root, '[data-new-field=id]').value, q(root, '[data-new-field=description]').value], ['x8', 'keep me']);
  await viewer.tryAgain();
  await settle();
  assert.deepEqual(disabled(), [false, false]);
});

test('REQ-GA-212: Escape closes the open form, also while its button is disabled', async () => {
  // Example: form open, keydown Escape in the ID field -> form hidden.
  const { root } = await page();
  await fill(root, { id: 'x9' });
  q(root, '[data-new-field=id]').dispatchEvent({ type: 'keydown', key: 'Escape', bubbles: true });
  assert.equal(q(root, 'form[data-new-graph]').hidden, true);
});

test('REQ-GA-213: with kinds that cannot be read the form says so and sends nothing; a later try reads them', async () => {
  // Example: route 12 fails for the page's asks -> no option, message, no POST; after it answers, Create fills the choice.
  let fails = 0;
  const { root, mock } = await page({ before: (m) => { fails = 99; const routes = m.fetch;
    m.fetch = async (input, init) => (fails > 0 && String(input).endsWith('/api/v2/kinds') ? new Response('{}', { status: 500 }) : routes(input, init)); } });
  await fill(root, { id: 'y1' });
  await create(root);
  assert.match(message(root), /kinds/i);
  assert.equal(posts(mock).length, 0);
  fails = 0;
  await create(root);
  assert.equal(posts(mock).length, 0);
  assert.equal(q(root, '[data-new-field=kind]').value, 'workflow');
  assert.equal(message(root), '');
});
