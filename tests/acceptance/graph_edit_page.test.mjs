// Node checks of the graph editor page (G-V4.EDIT, stage 1): TC-GA-052, 053, 055, 056, 057, 059, 061 to 065, 074, 075 of
// specs/mia/goals/G-V4.EDIT/test-spec.md, under TR-EDIT-001, 002, 004, 009 (TC-GA-074 and 075 added by amendment A-213, D-681, D-682). The real page modules (graph_app/viewer.js, editor.js, api.js;
// page-interface-note.md, D-668) run on the fake DOM over the IF-104 v3 JS mock, only through its routes; the checks read DOM text, attributes,
// the editor controller's state() and what the page hands to the drawing, never pixels (TR-EDIT-004). Only the rules step_identity,
// connection_endpoints and cycle are used (D-669). Changed by A-230 (G-V4.CONTEXT, D-655): context graphs are editable after CONTEXT's merge, so
// TC-GA-065 and TC-GA-075 show a kind the editor cannot change on `demo.one`, a graph of a kind in the registry without a profile (REQ-API-071).
// Changed by A-270 (G-V4.EDITPLUS, joint amendment of G-V4): TC-GA-057 expects the arrangement save that follows a successful Keep (REQ-GA-043
// changed, REQ-GA-143); TC-GA-075 adds the live store that does not answer (REQ-GA-017 changed), through EDITPLUS's answer helper (TR-EDITPLUS-003).
// Run with: node --test tests/acceptance/graph_edit_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { ruleReport } from '../helpers/mocks/if_104_v2_graph_api.mjs';
import { NO_PROFILE, UNKNOWN_REASON } from '../helpers/mocks/if_104_v3_graph_api.mjs';
import { fixtureVersions, mockGet, textOf, offered } from '../helpers/graph_view_page.mjs';
import { seededV3Mock, editorPageWith, answerConfirm, setField, settle, TOOLBOX_074 } from '../helpers/graph_edit_page.mjs';
import { DEMO_GRAPH, FORBIDDEN_WORDS, withDemoKind } from '../helpers/edit_demo_kind.mjs';
import { answers, LIVE_AWAY } from '../helpers/editplus_page.mjs';

const MULTI = '/api/v2/graphs/cp2.multi';
const STORED_STEPS = ['var.in', 'step.write', 'var.out'];
/** version 4 of cp2.multi as stored (var.in -> step.write (t4) -> var.out, connections e1, e2) */
const multiV4 = () => structuredClone(fixtureVersions().filter((v) => v.graph.id === 'cp2.multi').at(-1).graph);

/** requests that change something: neither a GET, nor a check, nor the mock's login */
const writes = (mock) => mock.requests.filter((r) => r.method !== 'GET' && r.path !== '/api/login' && !r.path.endsWith('/check'));
/** the number of check requests (route 8) the mock received */
const checks = (mock) => mock.requests.filter((r) => r.method === 'POST' && r.path.endsWith('/check')).length;
/** an element is in the page and not hidden */
const shown = (root, selector) => {
  const el = root.querySelector(selector);
  return Boolean(el) && el.hidden !== true && el.getAttribute('hidden') === null;
};
/** the text of the label around a form field, without the field's own text (a select's options) */
const labelOf = (field) => field.closest('label').textContent.replace(field.textContent, '').trim();
/** the IDs of the working copy's steps and connections */
const idsOf = (graph) => ({ nodes: graph.nodes.map((n) => n.id), edges: graph.edges.map((e) => e.id) });

/** the page with `open` opened from a mock seeded with `ids` (anna, the owner); `setup(mock)` runs before the page reads anything */
async function opened(ids, open, setup = () => {}) {
  const mock = await seededV3Mock(ids);
  setup(mock);
  const page = await editorPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open(open);
  return page;
}

/** `demo.one` (two versions) of the kind `demo`, which the mock's registry knows without a profile: not editable with REQ-API-071's reason (A-230) */
function withProfilelessDemo(mock) {
  mock.registry.demo = { rules: [], runs: false };
  mock.seed(structuredClone(DEMO_GRAPH), 'anna');
  mock.seed({ ...structuredClone(DEMO_GRAPH), description: 'a graph of a kind the page has never seen, second version' }, 'anna');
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

// TC-GA-062 and 063 need a loop-controlling step, a data step with an extra key and a processing step; no fixture graph has all three
// together with a plain connection e1, so the checks seed this graph of their own (workflow kind, one version by anna)
const FORMS = {
  id: 'forms.one', description: 'the forms of TC-GA-062',
  nodes: [
    { id: 'loop.m', data: { type: 'master', toolbox_id: 'control.loop', stop: { max_repetitions: 3 } } },
    { id: 'var.d', data: { type: 'data', value: 1, note: 'x' } },
    { id: 'step.t', data: { type: 'transform', toolbox_id: 'a.one' } },
  ],
  edges: [{ id: 'e1', from: 'var.d', to: 'loop.m', data: {} }, { id: 'e2', from: 'loop.m', to: 'step.t', data: {} }],
};

test('TC-GA-052 REQ-GA-056: Edit opens a clean working copy; after Discard the next graph starts with empty editing inputs', async () => {
  // Example: cp2.multi v4, Edit -> side panel, [data-rules-ok], no [data-change]; name "feeds" typed, Discard, sample.code, Edit -> all inputs ''.
  // Given cp2.multi at version 4 open, as the owner
  const { root, viewer, editor } = await opened(['cp2.multi', 'sample.code'], 'cp2.multi');
  // When the owner chooses Edit
  await editor.edit();
  // Then the side panel is open with an empty rule report and no change listed
  assert.ok(root.querySelector('[data-area=side-panel]'), 'no side panel');
  assert.ok(root.querySelector('[data-rules-ok]'), 'no [data-rules-ok]');
  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
  assert.equal(root.querySelectorAll('[data-change]').length, 0);
  assert.equal(editor.state().editing, true);
  assert.deepEqual(editor.state().entries, []);
  // When the owner types a connection name, discards (nothing changed, so nothing asks), opens sample.code and chooses Edit again
  await setField(root, '[data-connect-field="as"]', 'feeds');
  const left = editor.discard();
  await settle();
  assert.equal(root.ownerDocument.body.querySelector('dialog[data-confirm]')?.open ?? false, false, 'Discard asked without a change');
  await left;
  assert.equal(root.querySelector('[data-area=side-panel]'), null);
  await viewer.open('sample.code');
  await editor.edit();
  // Then every editing input of the side panel is empty, the connection fields too, with no rule and no change
  const panel = root.querySelector('[data-area=side-panel]');
  for (const input of panel.querySelectorAll('input,textarea')) assert.equal(input.value, '', `${input.tagName} not empty`);
  for (const field of panel.querySelectorAll('[data-connect-field]')) assert.equal(field.value, '', `${field.dataset.connectField} not empty`);
  assert.ok(root.querySelector('[data-rules-ok]'));
  assert.equal(root.querySelectorAll('[data-change]').length, 0);
});

test('TC-GA-053 REQ-GA-057 REQ-GA-058: added steps get free IDs and the start content; a removed step takes its connections; nothing is saved', async () => {
  // Example: two transforms added -> two new distinct IDs, each {type: transform, toolbox_id: ""}, both drawn; remove step.write ->
  // entries remove_connection e1, remove_connection e2, remove_step step.write; removing e2 elsewhere keeps var.in, step.write, var.out.
  // Given cp2.multi at version 4 in edit mode
  const { mock, editor, drawing } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  // When the owner adds two processing steps
  const first = await editor.addStep('transform');
  const second = await editor.addStep('transform');
  // Then they have two different IDs not used before, each with the start content of golden 9, and both are handed to the drawing
  assert.notEqual(first, second);
  for (const id of [first, second]) {
    assert.ok(!STORED_STEPS.includes(id), `${id} was used before`);
    assert.deepEqual(editor.state().working.nodes.find((n) => n.id === id).data, { type: 'transform', toolbox_id: '' });
    assert.ok(drawing.last().data.nodes.some((n) => n.id === id), `${id} not drawn`);
  }
  // When the owner removes step.write (connections e1 and e2 end at it)
  await editor.removeStep('step.write');
  // Then the working copy lacks step.write, e1 and e2, and the removal is three entries: its two connections, then the step
  assert.deepEqual(idsOf(editor.state().working), { nodes: ['var.in', 'var.out', first, second], edges: [] });
  assert.deepEqual(editor.state().entries.slice(2).map((e) => [e.op, e.target]),
    [['remove_connection', 'e1'], ['remove_connection', 'e2'], ['remove_step', 'step.write']]);
  // And removing one connection keeps both its steps (a second page: after the step's removal cp2.multi has no connection left)
  const other = await opened(['cp2.multi'], 'cp2.multi');
  await other.editor.edit();
  await other.editor.removeConnection('e2');
  assert.deepEqual(idsOf(other.editor.state().working), { nodes: STORED_STEPS, edges: ['e1'] });
  // And nothing was saved: no write request, the version list still ends at 4
  assert.deepEqual(writes(mock), []);
  assert.deepEqual(writes(other.mock), []);
  assert.equal((await mockGet(mock, `${MULTI}/versions`)).length, 4);
});

test('TC-GA-055 REQ-GA-061 REQ-GA-062: a broken rule is shown with its text and parts and blocks Keep until it is undone', async () => {
  // Example: var.out -> step.write closes a cycle: one check, [data-rule=cycle] naming "the connections form a cycle", step.write, var.out;
  // Keep disabled with "Fix the rules above to keep"; Undo: one check, [data-rules-ok], Keep enabled.
  // Given cp2.multi at version 4 in edit mode; the mock's check answers the rules step_identity, connection_endpoints and cycle
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  // Then before any change Keep is disabled: there is nothing to keep
  assert.ok(root.querySelector('#edit-keep'), 'no Keep');
  assert.equal(offered(root, '#edit-keep'), false);
  // When the owner adds a connection from var.out back to step.write
  const before = checks(mock);
  await editor.connect('var.out', 'step.write');
  root.querySelector('#connect-add').click();
  await settle();
  // Then one check was sent and the rule cycle is shown with its text and the steps involved, as the mock's rule set reports it
  assert.equal(checks(mock), before + 1);
  const [cycle] = ruleReport(editor.state().working);
  assert.equal(cycle.rule, 'cycle');
  assert.equal(root.querySelectorAll('[data-rule]').length, 1);
  const shownRule = textOf(root, '[data-rule="cycle"]');
  for (const part of [cycle.text, ...cycle.parts]) assert.ok(shownRule.includes(part), `${part} in ${shownRule}`);
  // And Keep is disabled with the words "Fix the rules above to keep"
  assert.equal(offered(root, '#edit-keep'), false);
  assert.equal(textOf(root, '[data-keep-note]').trim(), 'Fix the rules above to keep');
  // When the owner undoes the connection
  await editor.undo();
  // Then one more check was sent, no rule is shown and Keep is enabled
  assert.equal(checks(mock), before + 2);
  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
  assert.ok(root.querySelector('[data-rules-ok]'));
  assert.equal(offered(root, '#edit-keep'), true);
});

test('TC-GA-056 REQ-GA-063 REQ-GA-081: Undo and Redo go one change at a time and are disabled when there is nothing to undo or redo', async () => {
  // Example: changes add data step A, remove e2, add transform C; Undo, Undo, Redo -> A and no e2 in working copy and drawing, two entries;
  // a fourth change disables Redo; fifty Undos with three changes give back version 4 without an error.
  // Given cp2.multi at version 4 in edit mode
  const { root, mock, editor, drawing } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  // Then Undo and Redo are disabled
  assert.ok(root.querySelector('#edit-undo') && root.querySelector('#edit-redo'), 'no Undo or Redo in the actions row');
  assert.equal(offered(root, '#edit-undo'), false);
  assert.equal(offered(root, '#edit-redo'), false);
  // When the owner makes three changes, undoes two and redoes one
  const a = await editor.addStep('data');
  await editor.removeConnection('e2');
  const c = await editor.addStep('transform');
  await editor.undo();
  await editor.undo();
  await editor.redo();
  // Then the working copy and the drawing show changes one and two only, and two entries are listed
  const working = editor.state().working;
  assert.deepEqual(idsOf(working), { nodes: [...STORED_STEPS, a], edges: ['e1'] });
  assert.ok(!working.nodes.some((n) => n.id === c));
  assert.deepEqual(idsOf(drawing.last().data), idsOf(working));
  assert.deepEqual(editor.state().entries.map((e) => [e.op, e.target]), [['add_step', a], ['remove_connection', 'e2']]);
  assert.equal(root.querySelectorAll('[data-change]').length, 2);
  // And only reads and checks were sent
  assert.deepEqual(writes(mock), []);
  // When the owner makes a fourth change
  await editor.addStep('data');
  // Then Redo is disabled and Undo enabled
  assert.equal(offered(root, '#edit-redo'), false);
  assert.equal(editor.state().canRedo, false);
  assert.equal(offered(root, '#edit-undo'), true);
  // And Undo pressed fifty times with three changes undoes three and ignores the rest: version 4 again, nothing to undo
  for (let i = 0; i < 50; i += 1) await editor.undo();
  const v4 = multiV4();
  assert.deepEqual(editor.state().working.nodes, v4.nodes);
  assert.deepEqual(editor.state().working.edges, v4.edges);
  assert.deepEqual(editor.state().entries, []);
  assert.equal(editor.state().canUndo, false);
  assert.equal(offered(root, '#edit-undo'), false);
});

test('TC-GA-057 REQ-GA-065 REQ-GA-043: Keep sends one save with the opened version and the entries, then the arrangement; the page writes only on Keep and Restore', async () => {
  // Example: add data step A, remove e2 with reason "not needed", Keep -> one PUT {expected_version: 4, changes: [add_step A,
  // remove_connection e2 "not needed"]}, then one PUT .../arrangement, version 5 shown, edit mode left; Restore 2 -> one POST restore
  // {version: 2}; nothing else written (A-270).
  // Given cp2.multi at version 4 in edit mode
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  // When the owner makes two changes, types a reason for the second and keeps
  const a = await editor.addStep('data');
  await editor.removeConnection('e2');
  await setField(root, 'input[data-reason="2"]', 'not needed');
  await editor.keep();
  // Then one save was sent with expected version 4 and the two entries, the second with its reason
  const saves = mock.requests.filter((r) => r.method === 'PUT' && r.path === MULTI);
  assert.equal(saves.length, 1);
  assert.equal(saves[0].body.expected_version, 4);
  assert.deepEqual(saves[0].body.changes.map((e) => [e.op, e.target, e.reason || null]),
    [['add_step', a, null], ['remove_connection', 'e2', 'not needed']]);
  // And version 5 is shown as current, outside edit mode
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'));
  assert.equal(editor.state().editing, false);
  assert.equal(root.querySelector('[data-area=side-panel]'), null);
  // And right after the save exactly one arrangement save of cp2.multi was sent (REQ-GA-043 changed, REQ-GA-143; A-270)
  const arranged = mock.requests.filter((r) => r.method === 'PUT' && r.path === `${MULTI}/arrangement`);
  assert.equal(arranged.length, 1);
  assert.deepEqual(writes(mock), [...saves, ...arranged]);
  // When the owner restores version 2
  await editor.restore(2);
  // Then one restore of version 2 was sent
  const restores = mock.requests.filter((r) => r.method === 'POST' && r.path === `${MULTI}/restore`);
  assert.equal(restores.length, 1);
  assert.equal(restores[0].body.version, 2);
  // And over the whole check only reads, checks, that save, that arrangement save and that restore were sent
  assert.deepEqual(writes(mock), [...saves, ...arranged, ...restores]);
});

test('TC-GA-059 REQ-GA-066 REQ-GA-067: a conflict or a refused keep or restore is said and loses nothing', async () => {
  // Example: keep -> 409 conflict current 5: "version 5" said, state() deep-equal; keep -> 422 rules_broken cycle: "cycle" and its text said,
  // working copy unchanged; restore -> 422 not_editable: its reason said, no version written.
  // Given cp2.multi at version 4 in edit mode with two changes
  const { root, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  await editor.addStep('data');
  await editor.removeConnection('e2');
  const before = structuredClone(editor.state());
  // And meanwhile ben keeps version 5 (the mock then answers the keep with 409 conflict, current 5)
  mock.seed({ ...multiV4(), description: 'changed in another page' }, 'ben');
  // When the owner keeps
  await editor.keep();
  // Then the side panel says the graph changed to version 5; working copy, entries and undo are exactly as before
  assert.ok(textOf(root, '[data-edit-message]').includes('version 5'), textOf(root, '[data-edit-message]'));
  assert.deepEqual(editor.state(), before);
  // When the owner keeps again and the save is refused with the broken rule cycle (a scripted answer of route 9: the page never keeps a
  // working copy whose last check named a rule, so only a scripted answer reaches this refusal)
  const cyclic = multiV4();
  cyclic.edges.push({ id: 'e3', from: 'var.out', to: 'step.write', data: {} });
  const refusal = ruleReport(cyclic);
  answerNext(mock, 'PUT', MULTI, 422, { error: 'rules_broken', rules: refusal });
  await editor.keep();
  // Then cycle and its text are named in the side panel, and the working copy is unchanged
  const panel = textOf(root, '[data-area=side-panel]');
  assert.ok(panel.includes('cycle') && panel.includes(refusal[0].text), panel);
  assert.deepEqual(editor.state().working, before.working);
  // When the owner discards (Yes), the kind is no longer editable in the store, and the owner restores version 2
  const left = editor.discard();
  await settle();
  await answerConfirm(root, true);
  await left;
  const reason = 'Editing workflow graphs is paused for this check.';
  mock.profiles.workflow = { editable: false, reason, node_types: [], connection_fields: [] };
  await editor.restore(2);
  // Then the reason is named, and no version was written
  assert.ok(root.textContent.includes(reason), 'the reason of the refused restore is not shown');
  assert.equal((await mockGet(mock, `${MULTI}/versions`)).length, 5);
});

test('TC-GA-061 REQ-GA-070 REQ-GA-071: Restore beside each older version and for the version shown, never in edit mode', async () => {
  // Example: history of cp2.multi -> button[data-restore] 3, 2, 1, none at 4; version 2 shown -> "Restore this version", version 4 -> none;
  // Restore beside 2 -> one POST restore {version: 2}, version 5 current; in edit mode no Restore.
  // Given cp2.multi (versions 1 to 4) outside edit mode
  const { root, viewer, mock, editor } = await opened(['cp2.multi'], 'cp2.multi');
  // When the owner opens the history
  await viewer.openHistory();
  // Then Restore is offered beside versions 3, 2 and 1, newest first, and not beside 4
  assert.deepEqual(root.querySelectorAll('button[data-restore]').map((b) => b.dataset.restore), ['3', '2', '1']);
  assert.equal(root.querySelector('[data-version="4"] button[data-restore]'), null);
  // When version 2 is shown, then version 4
  await viewer.showVersion(2);
  const onTwo = shown(root, '#restore-shown') && offered(root, '#restore-shown');
  const onTwoText = textOf(root, '#restore-shown').trim();
  await viewer.showVersion(4);
  // Then on version 2 the actions row offers "Restore this version", on version 4 it does not
  assert.equal(onTwo, true);
  assert.equal(onTwoText, 'Restore this version');
  assert.equal(shown(root, '#restore-shown'), false);
  // When the owner chooses Restore beside version 2 in the history
  root.querySelector('button[data-restore="2"]').click();
  await settle();
  // Then one restore of version 2 was sent and version 5 is the current version
  const restores = mock.requests.filter((r) => r.method === 'POST' && r.path === `${MULTI}/restore`);
  assert.equal(restores.length, 1);
  assert.equal(restores[0].body.version, 2);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'));
  // And in edit mode no Restore is offered, neither in the history nor in the actions row
  await editor.edit();
  await viewer.openHistory();
  assert.equal(root.querySelectorAll('button[data-restore]').length, 0);
  assert.equal(shown(root, '#restore-shown'), false);
});

test('TC-GA-062 REQ-GA-072 REQ-GA-073 REQ-GA-076: step and connection forms come from the profile; other fields are one JSON text', async () => {
  // Example: loop.m (master, max_repetitions 3) -> toolbox_id a select, "stop after repetitions" 3, "stop after seconds" empty; var.d
  // {type: data, value: 1, note: x} -> value 1 in the form, other fields {type: data, note: x}; note -> y changes only note; type -> transform
  // gives the toolbox_id choice; e1 -> role '' (select), name '' (input); role order -> e1 data {role: order} only.
  // Given the check's own graph forms.one in edit mode (FORMS above: loop.m, var.d, step.t, connections e1, e2)
  const { root, viewer, editor } = await opened([], 'forms.one', (mock) => mock.seed(structuredClone(FORMS), 'anna'));
  await editor.edit();
  // When the owner selects the loop-controlling step
  await viewer.selectStep('loop.m');
  await settle();
  // Then its tool is a choice and its two stop limits are number fields with the stored values and golden 9's labels
  const tool = root.querySelector('[data-form-field="toolbox_id"]');
  assert.equal(tool.tagName, 'SELECT');
  assert.equal(labelOf(tool), 'tool (toolbox entry)');
  const repetitions = root.querySelector('[data-form-field="stop.max_repetitions"]');
  const seconds = root.querySelector('[data-form-field="stop.max_seconds"]');
  assert.deepEqual([repetitions.tagName, String(repetitions.value), labelOf(repetitions)], ['INPUT', '3', 'stop after repetitions']);
  assert.deepEqual([seconds.tagName, String(seconds.value), labelOf(seconds)], ['INPUT', '', 'stop after seconds']);
  // When the owner selects the data step
  await viewer.selectStep('var.d');
  await settle();
  // Then value is in the form and type and note are the other-fields text (D-662: type is shown there)
  const value = root.querySelector('[data-form-field="value"]');
  assert.deepEqual([value.tagName, JSON.parse(value.value)], ['TEXTAREA', 1]);
  assert.deepEqual(JSON.parse(root.querySelector('textarea[data-other-fields]').value), { type: 'data', note: 'x' });
  // When note is changed to "y" in the other-fields text
  const others = editor.state().working.nodes.filter((n) => n.id !== 'var.d');
  await setField(root, 'textarea[data-other-fields]', JSON.stringify({ type: 'data', note: 'y' }));
  // Then only note changed in the working copy
  assert.deepEqual(editor.state().working.nodes.find((n) => n.id === 'var.d').data, { type: 'data', value: 1, note: 'y' });
  assert.deepEqual(editor.state().working.nodes.filter((n) => n.id !== 'var.d'), others);
  // When type is changed to "transform" there
  await setField(root, 'textarea[data-other-fields]', JSON.stringify({ type: 'transform', note: 'y' }));
  // Then the form of a processing step is shown: its tool choice, no value field
  const changedTool = root.querySelector('[data-form-field="toolbox_id"]');
  assert.ok(changedTool && changedTool.tagName === 'SELECT', 'no tool choice after the type changed');
  assert.equal(labelOf(changedTool), 'tool (toolbox entry)');
  assert.equal(root.querySelector('[data-form-field="value"]'), null);
  // When the owner selects connection e1
  await viewer.selectConnection('e1');
  await settle();
  // Then role is a choice and name a text field, both empty as stored, with the profile's labels
  const role = root.querySelector('[data-form-field="role"]');
  const name = root.querySelector('[data-form-field="as"]');
  assert.deepEqual([role.tagName, role.value, labelOf(role)], ['SELECT', '', 'role']);
  assert.deepEqual([name.tagName, name.value, labelOf(name)], ['INPUT', '', 'name']);
  // When role is set to order
  await setField(root, 'role', 'order');
  // Then only data.role of e1 changed
  assert.deepEqual(editor.state().working.edges, [{ id: 'e1', from: 'var.d', to: 'loop.m', data: { role: 'order' } }, FORMS.edges[1]]);
});

test('TC-GA-063 REQ-GA-074 REQ-GA-075: a value that does not fit is refused beside its field; the tool choice offers the matching toolbox entries', async () => {
  // Example: toolbox a.one, b.two (retired), control.loop, control.wait, z.last -> step.t offers "a.one (trusted, tested)", "z.last (trusted,
  // draft)", loop.m "control.loop (trusted, tested)", "control.wait (trusted, draft)"; max seconds -1 -> "above 0"; both limits cleared ->
  // the group's message; other fields '{"note":' -> "not JSON"; the working copy unchanged after each.
  // Given forms.one (FORMS above) in edit mode, and the toolbox of TC-API-074 in the mock
  const { root, viewer, editor } = await opened([], 'forms.one', (mock) => {
    mock.seed(structuredClone(FORMS), 'anna');
    mock.toolboxEntries = structuredClone(TOOLBOX_074);
  });
  await editor.edit();
  const tools = () => root.querySelectorAll('[data-form-field="toolbox_id"] option').filter((o) => o.value !== '');
  // When the owner opens the tool choice of the processing step, then of the loop-controlling step
  await viewer.selectStep('step.t');
  await settle();
  const processing = tools().map((o) => [o.value, o.textContent.trim()]);
  await viewer.selectStep('loop.m');
  await settle();
  const controlling = tools().map((o) => [o.value, o.textContent.trim()]);
  // Then the processing step offers the two ordinary tools, the loop-controlling step the two controllers, each with trust and lifecycle
  assert.deepEqual(processing, [['a.one', 'a.one (trusted, tested)'], ['z.last', 'z.last (trusted, draft)']]);
  assert.deepEqual(controlling, [['control.loop', 'control.loop (trusted, tested)'], ['control.wait', 'control.wait (trusted, draft)']]);
  const kept = structuredClone(editor.state().working);
  // When the owner types -1 as max seconds
  await setField(root, 'stop.max_seconds', '-1');
  // Then the field is named with "above 0", and the working copy is unchanged
  assert.ok(textOf(root, '[data-form-error="stop.max_seconds"]').includes('above 0'), textOf(root, '[data-form-error="stop.max_seconds"]'));
  assert.deepEqual(editor.state().working, kept);
  // When max seconds is emptied again and max repetitions is cleared, so both limits are empty
  await setField(root, 'stop.max_seconds', '');
  await setField(root, 'stop.max_repetitions', '');
  // Then the group's message is shown, and the working copy is unchanged
  assert.equal(textOf(root, '[data-form-error=need_one_of]').trim(), 'A loop-controlling step needs a limit: repetitions or seconds.');
  assert.deepEqual(editor.state().working, kept);
  // And 1e309 and NaN as max repetitions are refused naming the field; " 2 " is refused or taken as 2 (edge inputs)
  for (const typed of ['1e309', 'NaN']) {
    await setField(root, 'stop.max_repetitions', typed);
    assert.ok(textOf(root, '[data-form-error="stop.max_repetitions"]').trim().length > 0, `${typed} not refused`);
    assert.deepEqual(editor.state().working, kept, `${typed} changed the working copy`);
  }
  await setField(root, 'stop.max_repetitions', ' 2 ');
  const loop = editor.state().working.nodes.find((n) => n.id === 'loop.m').data;
  const refused = textOf(root, '[data-form-error="stop.max_repetitions"]').trim().length > 0;
  assert.ok(refused ? JSON.stringify(editor.state().working) === JSON.stringify(kept) : loop.stop.max_repetitions === 2, '" 2 " neither refused nor taken as 2');
  // When the owner types broken JSON as the data step's other fields
  await viewer.selectStep('var.d');
  await settle();
  const beforeJson = structuredClone(editor.state().working);
  await setField(root, 'textarea[data-other-fields]', '{"note":');
  // Then "not JSON" is named, and the working copy is unchanged
  assert.ok(textOf(root, '[data-form-error=other]').includes('not JSON'), textOf(root, '[data-form-error=other]'));
  assert.deepEqual(editor.state().working, beforeJson);
  // And an other-fields text of 1 MB is refused or taken, and the page answers on its normal path (edge input, no bound)
  const long = 'x'.repeat(1_000_000);
  await setField(root, 'textarea[data-other-fields]', JSON.stringify({ type: 'data', note: long }));
  const note = editor.state().working.nodes.find((n) => n.id === 'var.d').data.note;
  assert.ok(note === long || textOf(root, '[data-form-error=other]').trim().length > 0, '1 MB neither taken nor refused');
});

test('TC-GA-064 REQ-GA-077: a kind the page has never seen is edited from its profile alone, without a word of the workflow kind', async () => {
  // Example: kind demo (note: title required, weight.count whole above 0, colour choice; relation choice) -> add note {type: note, title: ""},
  // fill title "third", weight 2, colour blue; title "" -> "A note needs a title."; n1 -> new note with relation cites; no forbidden word.
  // Given the JS mock with the kind demo of TR-EDIT-009 and the graph demo.one (notes n1, n2), opened in edit mode
  const { root, viewer, editor, drawing } = await opened([], 'demo.one', (mock) => {
    withDemoKind(mock);
    mock.seed(structuredClone(DEMO_GRAPH), 'anna');
  });
  await editor.edit();
  // When the owner adds a step of the only offered type and fills its form
  assert.deepEqual(root.querySelectorAll('select[data-add-type] option').map((o) => [o.value, o.textContent.trim()]), [['note', 'note']]);
  const id = await editor.addStep('note');
  assert.deepEqual(editor.state().working.nodes.find((n) => n.id === id).data, { type: 'note', title: '' });
  assert.ok(drawing.last().data.nodes.some((n) => n.id === id), `${id} not drawn`);
  await viewer.selectStep(id);
  await settle();
  await setField(root, 'title', 'third');
  await setField(root, 'weight.count', '2');
  await setField(root, 'colour', 'blue');
  // Then the step holds the typed values at the paths of its fields
  const filled = { type: 'note', title: 'third', weight: { count: 2 }, colour: 'blue' };
  assert.deepEqual(editor.state().working.nodes.find((n) => n.id === id).data, filled);
  // When the required title is emptied
  await setField(root, 'title', '');
  // Then it is refused with the profile's message, and the step keeps its values
  assert.equal(textOf(root, '[data-form-error="title"]').trim(), 'A note needs a title.');
  assert.deepEqual(editor.state().working.nodes.find((n) => n.id === id).data, filled);
  // When the owner connects n1 to the new note with the relation cites
  await editor.connect('n1', id);
  assert.deepEqual([root.querySelector('[data-connect=from]').value, root.querySelector('[data-connect=to]').value], ['n1', id]);
  await setField(root, '[data-connect-field="relation"]', 'cites');
  root.querySelector('#connect-add').click();
  await settle();
  // Then the connection is in the working copy with that relation
  assert.deepEqual(editor.state().working.edges.map((e) => [e.from, e.to, e.data]), [['n1', id, { relation: 'cites' }]]);
  // And the side panel, with the note's form shown, holds no word of the workflow kind
  await viewer.selectStep(id);
  await settle();
  const panel = textOf(root, '[data-area=side-panel]').toLowerCase();
  for (const word of FORBIDDEN_WORDS) assert.ok(!panel.includes(word), `"${word}" in the side panel`);
});

test('TC-GA-065 REQ-GA-078: a graph whose kind is not editable or unknown is shown read-only with its kind and reason', async () => {
  // Example: demo.one -> [data-kind-note] "demo" + "The editor has no description of this kind of graph.", Edit disabled, no Restore;
  // odd.plan -> "plan" + "The program does not know this kind of graph.", Edit disabled, no Restore.
  // Given the JS mock with demo.one (kind demo, in the registry without a profile, two versions; A-230) and odd.plan (kind plan, not in the
  // kinds answer, two versions)
  const { root, viewer } = await opened(['odd.plan'], 'odd.plan', withProfilelessDemo);
  for (const [id, kind, reason] of [['demo.one', 'demo', NO_PROFILE], ['odd.plan', 'plan', UNKNOWN_REASON]]) {
    // When the owner opens it, its history and its older version 1
    await viewer.open(id);
    await settle();
    // Then its kind and why it cannot be edited are shown beside a disabled Edit
    const note = textOf(root, '[data-kind-note]');
    assert.ok(note.includes(kind) && note.includes(reason), `${id}: ${note}`);
    assert.ok(root.querySelector('#edit-start'), `${id}: no Edit`);
    assert.equal(offered(root, '#edit-start'), false, `${id}: Edit offered`);
    // And no Restore is offered, neither in the history nor for the older version shown
    await viewer.openHistory();
    assert.equal(root.querySelectorAll('button[data-restore]').length, 0, `${id}: Restore in the history`);
    await viewer.showVersion(1);
    assert.equal(shown(root, '#restore-shown'), false, `${id}: Restore this version`);
  }
});

/** holds the answer of the next check request (route 8) until `release()` is called; the request is recorded when it is answered */
function holdNextCheck(mock) {
  const routes = mock.fetch;
  let release;
  const gate = new Promise((resolve) => { release = resolve; });
  mock.fetch = async (input, init = {}) => {
    const url = new URL(String(input), mock.origin);
    if ((init.method ?? 'GET').toUpperCase() !== 'POST' || !url.pathname.endsWith('/check')) return routes(input, init);
    mock.fetch = routes;
    await gate;
    return routes(input, init);
  };
  return () => release();
}

test('TC-GA-074 REQ-GA-090: Edit checks the stored graph once, so the side panel shows its real rule report from the start', async () => {
  // Example: sample.broken (connection e2 ends at the missing step var.gone): Edit -> one check; while it has not answered no "No rule is broken.";
  // then [data-rule=connection_endpoints] with its text and parts, no [data-rules-ok], Keep disabled with "Fix the rules above to keep";
  // cp2.multi (breaks no rule): Edit -> one check, [data-rules-ok].
  // Given sample.broken at version 1 open, as the owner; the mock's check answers the rules step_identity, connection_endpoints and cycle
  const { root, mock, viewer, editor } = await opened(['sample.broken', 'cp2.multi'], 'sample.broken');
  const stored = fixtureVersions().filter((v) => v.graph.id === 'sample.broken').at(-1).graph;
  const report = ruleReport(stored);
  // (the stored version breaks exactly connection_endpoints, as the mock's rule set reports it, so the check below can fail)
  assert.deepEqual(report.map((r) => r.rule), ['connection_endpoints']);
  // When the owner chooses Edit, while the check route holds its answer
  const before = checks(mock);
  const release = holdNextCheck(mock);
  const editing = editor.edit();
  await settle();
  // Then the side panel does not say "No rule is broken." before a check has answered
  assert.ok(!root.querySelector('[data-rules-ok]'), '"No rule is broken." shown before any check answered');
  // When the check answers
  release();
  await editing;
  // Then exactly one check was sent at the start of the session, with nothing changed
  assert.equal(checks(mock), before + 1);
  assert.equal(editor.state().editing, true);
  assert.deepEqual(editor.state().entries, []);
  // And the side panel names connection_endpoints with its text and parts, and not "No rule is broken."
  assert.equal(root.querySelectorAll('[data-rule]').length, 1);
  const shownRule = textOf(root, '[data-rule="connection_endpoints"]');
  for (const part of [report[0].text, ...report[0].parts]) assert.ok(shownRule.includes(part), `${part} in ${shownRule}`);
  assert.ok(!root.querySelector('[data-rules-ok]'), '"No rule is broken." shown beside a broken rule');
  // And Keep is disabled with the words "Fix the rules above to keep"
  assert.equal(offered(root, '#edit-keep'), false);
  assert.equal(textOf(root, '[data-keep-note]').trim(), 'Fix the rules above to keep');
  // When the owner discards (nothing changed, so nothing asks), opens cp2.multi and chooses Edit
  await editor.discard();
  await viewer.open('cp2.multi');
  const beforeMulti = checks(mock);
  await editor.edit();
  // Then one check was sent and the side panel says that no rule is broken
  assert.equal(checks(mock), beforeMulti + 1);
  assert.equal(root.querySelectorAll('[data-rule]').length, 0);
  assert.ok(root.querySelector('[data-rules-ok]'), 'no [data-rules-ok] for a graph that breaks no rule');
  // And only reads and checks were sent
  assert.deepEqual(writes(mock), []);
});

/** the edit-state words of REQ-GA-017 (changed) that the status bar's text holds; exactly one is expected */
const EDIT_STATES = ['editing', 'editable', 'read-only'];
const statesIn = (root) => EDIT_STATES.filter((word) => textOf(root, '[data-area=status-bar]').includes(word));

test('TC-GA-075 REQ-GA-017: the status bar says editing during a session, editable where Edit is offered, read-only elsewhere', async () => {
  // Example: anna on cp2.multi v4 -> "... · version 4 · ... · editable"; Edit -> "editing"; a change -> "editing"; Discard (Yes) -> "editable";
  // Edit, a change, Keep -> version 5, "editable"; version 2 shown -> "read-only"; demo.one (not editable) -> "read-only"; ben on cp2.multi -> "read-only";
  // route 2 answering live_reachable false -> "read-only" on cp2.multi v4 (A-270).
  // Given cp2.multi at version 4 and demo.one (a kind without a profile, A-230, A-270) open from the mock, as the owner
  const { root, viewer, editor } = await opened(['cp2.multi'], 'cp2.multi', withProfilelessDemo);
  // Then before Edit the status bar names version 4 and says editable, not read-only
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 4'));
  assert.deepEqual(statesIn(root), ['editable']);
  // When the owner chooses Edit
  await editor.edit();
  // Then the status bar says editing
  assert.deepEqual(statesIn(root), ['editing']);
  // When the owner makes a change
  await editor.addStep('data');
  // Then it still says editing
  assert.deepEqual(statesIn(root), ['editing']);
  // When the owner discards and answers Yes
  const left = editor.discard();
  await settle();
  await answerConfirm(root, true);
  await left;
  // Then version 4 is shown again and the status bar says editable
  assert.equal(editor.state().editing, false);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 4'));
  assert.deepEqual(statesIn(root), ['editable']);
  // When the owner edits again, makes a change and keeps
  await editor.edit();
  await editor.addStep('data');
  await editor.keep();
  // Then version 5 is shown outside edit mode and the status bar says editable
  assert.equal(editor.state().editing, false);
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'));
  assert.deepEqual(statesIn(root), ['editable']);
  // When the owner shows the older version 2
  await viewer.openHistory();
  await viewer.showVersion(2);
  // Then the status bar says read-only (Edit is offered only on the current version)
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 2'));
  assert.deepEqual(statesIn(root), ['read-only']);
  // When the owner opens demo.one, whose kind is not editable
  await viewer.open('demo.one');
  await settle();
  // Then the status bar says read-only
  assert.deepEqual(statesIn(root), ['read-only']);
  // When the second account ben opens cp2.multi
  const other = await editorPageWith({ mock: await seededV3Mock(['cp2.multi'], { login: 'ben' }) });
  await other.viewer.start();
  await other.viewer.open('cp2.multi');
  await settle();
  // Then its status bar says read-only
  assert.deepEqual(statesIn(other.root), ['read-only']);
  // When the owner opens cp2.multi at version 4 while route 2 answers that the live store does not answer (EDITPLUS's answer helper, A-270)
  const awayMock = await seededV3Mock(['cp2.multi']);
  const away = answers(awayMock).on('GET', '/api/v2/store', { status: 200, body: LIVE_AWAY }, { times: Infinity });
  const third = await editorPageWith({ mock: awayMock });
  await third.viewer.start();
  await third.viewer.open('cp2.multi');
  await settle();
  // Then its status bar says read-only
  assert.ok(away.given >= 1, 'the changed answer of route 2 was not given');
  assert.ok(textOf(third.root, '[data-area=status-bar]').includes('version 4'));
  assert.deepEqual(statesIn(third.root), ['read-only']);
});
