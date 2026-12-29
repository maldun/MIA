// Node checks of the graph page's S1b additions (G-V4.CTXQUALITY, stage 1): TC-GA-213 and TC-GA-214 of specs/mia/goals/G-V4.CTXQUALITY/test-spec.md,
// under TR-CTQ-019 (exact values, hand counts), TR-CTQ-021 (the real page modules on the fake DOM over the IF-104 v4 JS mock, only through its routes)
// and TR-CTQ-024 (each check can fail). Written in the red-test step as amendment A-406; the mock is A-400's. The checks read DOM text, attributes and what
// the page hands to the drawing, never pixels. The hooks of the new parts are named in HOOK below (no page-interface note of S1b exists yet; the Implement
// phase builds them or the note and this table change together). Until S1b is built every case fails by assertion naming the missing hook or label.
// Run with: node --test tests/acceptance/graph_ctxquality_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { GraphApiV4Mock } from '../helpers/mocks/if_104_v4_graph_api.mjs';
import { fixtureVersions, mockGet, textOf, fieldValue, listed } from '../helpers/graph_view_page.mjs';
import { EDIT_VERSIONS, editorPageWith, settle, setField } from '../helpers/graph_edit_page.mjs';

const HOOK = {
  button: '#new-graph', form: 'form[data-new-graph]', id: '[data-new-field=id]', kind: '[data-new-field=kind]', create: '#new-graph-create',
  message: '[data-new-graph-message]',
};
const CREATE = '/api/v2/graphs';
const ELLIPSIS = '\u2026';
const RULE_TEXT = 'A graph of this kind needs a step.';

/** the S1b fixture `ctx.names` (test-spec.md, "Shared fixture of S1b"): seven items of category Item and three connections, a source note on every item;
 *  `extra` adds items (the second run of TC-GA-214 adds a 30-character and a 20-character name) */
export function ctxNames(extra = []) {
  const item = (id, name, more = {}) => ({ id, data: { type: 'Item', ...(name === undefined ? {} : { name }), source: 'S1b fixture', ...more } });
  const proposed = { run: 'b0', document: 'doc.md', sha256: `${'0'.repeat(63)}1`, passages: ['Proposed one is named here.'], original: { name: 'Proposed one' } };
  return {
    id: 'ctx.names', kind: 'context', context_graph_id: '', testbench_id: '', description: 'names, states and relations',
    categories: [{ id: 'Item', name: 'Item', fields: [{ name: 'name', label: 'name', input: 'text' }] }],
    relations: [{ name: 'reported it to', from: ['Item'], to: ['Item'] }, { name: 'r'.repeat(60), from: ['Item'], to: ['Item'] }],
    nodes: [item('n1', 'Jonathan Cefalu'), item('n2', 'a'.repeat(60)), item('n3', 'b'.repeat(50)), item('n4'), item('n5', '<img src=x onerror=alert(1)>'),
      item('n6', 'Proposed one', { proposed }), item('n7', 'Confirmed one'), ...extra],
    edges: [{ id: 'c1', from: 'n1', to: 'n6', data: { relation: 'reported it to', source: 'S1b fixture' } },
      { id: 'c2', from: 'n6', to: 'n7', data: { relation: 'r'.repeat(60), source: 'S1b fixture' } },
      { id: 'c3', from: 'n1', to: 'n7', data: { source: 'S1b fixture' } }],
  };
}

/** the IF-104 v4 JS mock with the fixture graphs `ids` of VIEW's and EDIT's stores, `ctx.names` (or `names`), and `limit` as the label limit of route 1;
 *  anna (owner) or, with login 'ben', the guest is logged in */
async function seededV4Mock(ids, { login = 'anna', names = ctxNames(), limit } = {}) {
  const mock = new GraphApiV4Mock();
  if (limit !== undefined) mock.limits.label_chars = limit;
  for (const v of [...fixtureVersions(), ...EDIT_VERSIONS]) if (ids.includes(v.graph.id)) mock.seed(structuredClone(v.graph), v.author);
  if (ids.includes('ctx.names')) mock.seed(structuredClone(names), 'anna');
  const answer = await mock.fetch('/api/login', { method: 'POST', body: JSON.stringify({ user: login, password: `pw-${login}` }), headers: { Origin: mock.origin } });
  if (answer.status !== 200) throw new Error('login to the mock failed');
  return mock;
}

/** answers the next request `method path` with `status` and `body` in front of the mock's routes (recorded like every request) */
function answerNext(mock, method, path, status, body) {
  const routes = mock.fetch;
  mock.fetch = async (input, init = {}) => {
    const url = new URL(String(input), mock.origin);
    if ((init.method ?? 'GET').toUpperCase() !== method || url.pathname !== path) return routes(input, init);
    mock.fetch = routes;
    mock.requests.push({ method, path, query: {}, body: init.body === undefined ? undefined : JSON.parse(init.body) });
    return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  };
}

const posts = (mock) => mock.requests.filter((r) => r.method === 'POST' && r.path === CREATE);
/** the element of a hook, failing naming the hook when the page does not have it */
function must(root, selector) {
  const el = root.querySelector(selector);
  assert.ok(el, `${selector} is not in the page (the S1b hook table of graph_ctxquality_page.test.mjs)`);
  return el;
}
const optionValues = (select) => select.querySelectorAll('option').map((o) => o.value ?? o.getAttribute('value'));
/** the owner chooses "New graph", types an ID and picks a kind (a field left alone when its value is undefined) */
async function fillForm(root, { id, kind }) {
  must(root, HOOK.button).click();
  await settle();
  must(root, HOOK.form);
  if (id !== undefined) await setField(root, HOOK.id, id);
  if (kind !== undefined) await setField(root, HOOK.kind, kind);
}
async function submit(root) { must(root, HOOK.create).click(); await settle(); }

test('TC-GA-213 REQ-GA-212 REQ-GA-213 REQ-GA-214 REQ-GA-223: New graph button and form: create, refusals said in the form, nothing for a guest', async () => {
  // Example: owner, "New graph", ID tester1 kind context -> one POST {"id": "tester1", "kind": "context"}, tester1 listed, selected, empty picture;
  // cp2.multi again -> "a graph with this ID exists", fields kept, cp2.multi still version 4; the strict rule -> its text, nothing created.
  // Given the owner on the page over the IF-104 v4 mock holding cp2.multi and ctx.one
  const mock = await seededV4Mock(['cp2.multi', 'ctx.one']);
  const { root, viewer, drawing } = await editorPageWith({ mock });
  await viewer.start();
  // Then the button is in the area of the graph list
  const button = must(root, `[data-area=graph-list] ${HOOK.button}`);
  assert.ok(button.textContent.includes('New graph'), button.textContent);
  // When the owner clicks it
  button.click();
  await settle();
  // Then the form is open and its kind choice lists exactly workflow and context
  must(root, HOOK.form);
  assert.deepEqual(optionValues(must(root, HOOK.kind)).filter((v) => v !== ''), ['workflow', 'context']);
  // When the owner submits with an empty ID
  await submit(root);
  // Then no request goes out and the form says that an ID is needed
  assert.equal(posts(mock).length, 0, 'a request was sent with an empty ID');
  assert.match(textOf(root, HOOK.message), /\bID\b.*\b(needed|required)\b|\b(needs?|requires?)\b.*\bID\b/i);
  // When the owner types tester1, chooses context and submits
  await setField(root, HOOK.id, 'tester1');
  await setField(root, HOOK.kind, 'context');
  await submit(root);
  // Then one POST goes out with exactly id and kind
  assert.deepEqual(posts(mock).map((r) => r.body), [{ id: 'tester1', kind: 'context' }]);
  // And the list holds tester1, it is the open graph and the picture is empty
  assert.ok(listed(root).includes('tester1'), `list: ${listed(root)}`);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('tester1'), 'tester1 is not the open graph');
  assert.deepEqual([drawing.last().data.nodes.length, drawing.last().data.edges.length], [0, 0]);
  // When the owner tries cp2.multi, kind workflow
  await fillForm(root, { id: 'cp2.multi', kind: 'workflow' });
  await submit(root);
  // Then the form says that a graph with this ID exists, ID and kind stay filled, and cp2.multi is as before
  assert.match(textOf(root, HOOK.message), /exists/i);
  assert.equal(must(root, HOOK.id).value, 'cp2.multi');
  assert.equal(must(root, HOOK.kind).value, 'workflow');
  assert.equal((await mockGet(mock, `/api/v2/graphs/cp2.multi`)).version, 4);
  assert.equal((await mockGet(mock, `/api/v2/graphs/cp2.multi/versions`)).length, 4);
  // When the owner submits and the backend refuses the new graph's rules (a kind strict forced into the request: the answer of the contract)
  await setField(root, HOOK.id, 'strict.one');
  await setField(root, HOOK.kind, 'context');
  answerNext(mock, 'POST', CREATE, 422, { error: 'rules_broken', rules: [{ rule: 'needs_a_step', parts: ['graph'], text: RULE_TEXT }] });
  await submit(root);
  // Then the form shows the rule's text and nothing was created
  assert.ok(textOf(root, HOOK.message).includes(RULE_TEXT), textOf(root, HOOK.message));
  assert.ok(!listed(root).includes('strict.one'));
  assert.equal((await mock.fetch('/api/v2/graphs/strict.one')).status, 404);
  // Given a guest on the same page and store
  const guest = await editorPageWith({ mock: await seededV4Mock(['cp2.multi', 'ctx.one'], { login: 'ben' }) });
  await guest.viewer.start();
  // Then no New graph button exists
  assert.equal(guest.root.querySelector(HOOK.button), null, 'the guest sees the New graph button');
});

/** the labels of the last picture: {nodes: {id: label}, edges: {id: label}} */
const labelsOf = (drawing) => ({
  nodes: Object.fromEntries(drawing.last().data.nodes.map((n) => [n.id, n.label])),
  edges: Object.fromEntries(drawing.last().data.edges.map((e) => [e.id, e.label])),
});
const shortened = (ch, limit) => ch.repeat(limit - 1) + ELLIPSIS;

test('TC-GA-214 REQ-GA-215 REQ-GA-216 REQ-GA-217 REQ-GA-218: the picture shows the name over the category, the relation on the connection; state and ID in the panel', async () => {
  // Example (limit 50): n1 "Jonathan Cefalu" over "Item"; n2 (60 a) 49 a and an ellipsis; n3 (50 b) in full; n4 "n4"; c1 "reported it to"; c2 49 r and an ellipsis; c3 no label.
  // Given the default limit (50 in route 1) and ctx.names open
  const mock = await seededV4Mock(['ctx.names', 'cp2.multi']);
  const { root, viewer, drawing } = await editorPageWith({ mock });
  await viewer.start();
  await viewer.open('ctx.names');
  const shown = labelsOf(drawing);
  // Then each item is labelled with its name over its category: shortened to 49 characters and an ellipsis (50 in all) above the limit, in full at it
  assert.equal(shown.nodes.n1, 'Jonathan Cefalu\nItem');
  assert.equal(shown.nodes.n2, `${shortened('a', 50)}\nItem`);
  assert.equal(shown.nodes.n3, `${'b'.repeat(50)}\nItem`);
  // And an item without a name shows its ID, and markup in a name stays text with no element or dialog made of it
  assert.equal(shown.nodes.n4, 'n4\nItem');
  assert.equal(shown.nodes.n5, '<img src=x onerror=alert(1)>\nItem');
  assert.equal(root.querySelector('img'), null);
  assert.equal(root.ownerDocument.body.querySelector('dialog[open]'), null);
  // And the connections carry their relation: in full, shortened to 49 characters and an ellipsis, none without a relation
  assert.equal(shown.edges.c1, 'reported it to');
  assert.equal(shown.edges.c2, shortened('r', 50));
  assert.ok(!shown.edges.c3, `c3 has a label: ${shown.edges.c3}`);
  // And the state is not in the label of the proposed item: its second line is the category alone
  assert.equal(shown.nodes.n6, 'Proposed one\nItem');
  assert.equal(shown.nodes.n6.split('\n')[1], 'Item');
  // When the owner selects n6 and n7
  await viewer.selectStep('n6');
  await settle();
  // Then the panel has its own State line, and the proposed item is outlined dashed, the confirmed one solid
  assert.equal(textOf(root, '[data-field=state]'), 'State: proposed');
  const outline = (id) => drawing.last().data.nodes.find((n) => n.id === id).shapeProperties?.borderDashes === true;
  assert.deepEqual([outline('n6'), outline('n7')], [true, false]);
  await viewer.selectStep('n7');
  await settle();
  assert.equal(textOf(root, '[data-field=state]'), 'State: confirmed');
  // When the owner selects n1 and c2
  await viewer.selectStep('n1');
  await settle();
  // Then the ID is in the panel as plain text, in no button or link
  const idLine = must(root, '[data-field=id]');
  assert.ok(idLine.textContent.includes('n1'), idLine.textContent);
  assert.equal(idLine.closest('button, a'), null);
  // And the panel of c2 shows all 60 characters of the relation
  await viewer.selectConnection('c2');
  await settle();
  assert.equal(fieldValue(root, 'relation'), 'r'.repeat(60));
  // And a workflow graph is labelled as before (the ID over the step kind and its marks, as VIEW draws it today) and its connections carry no label
  await viewer.open('cp2.multi');
  const flow = labelsOf(drawing);
  assert.deepEqual(flow.nodes, { 'var.in': 'var.in\ndata', 'step.write': 'step.write\nprocessing · untrusted', 'var.out': 'var.out\ndata' });
  assert.deepEqual(Object.values(flow.edges).filter(Boolean), []);

  // Given the backend's limit 20 (route 1 answers limits.label_chars 20) and ctx.names with a 30-character and a 20-character item
  const extra = [{ id: 'n8', data: { type: 'Item', name: 'c'.repeat(30), source: 'S1b fixture' } }, { id: 'n9', data: { type: 'Item', name: 'd'.repeat(20), source: 'S1b fixture' } }];
  const small = await editorPageWith({ mock: await seededV4Mock(['ctx.names'], { names: ctxNames(extra), limit: 20 }) });
  await small.viewer.start();
  await small.viewer.open('ctx.names');
  const low = labelsOf(small.drawing);
  // Then a 30-character name shows 19 characters and an ellipsis, a name of exactly 20 shows in full, and a connection label follows the same limit
  assert.equal(low.nodes.n8, `${shortened('c', 20)}\nItem`);
  assert.equal(low.nodes.n9, `${'d'.repeat(20)}\nItem`);
  assert.equal(low.nodes.n2, `${shortened('a', 20)}\nItem`);
  assert.equal(low.edges.c2, shortened('r', 20));
  assert.equal(low.edges.c1, 'reported it to');
});
