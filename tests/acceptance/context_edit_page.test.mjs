// Node checks of editing a context graph in the graph app (G-V4.CONTEXT, stage 1): TC-GA-042 to 049 of specs/mia/goals/G-V4.CONTEXT/test-spec.md,
// under TR-CONTEXT-001 (exact values), 002 (ctx.lookup and ctx.other of round 06) and 005 (the real page modules on the IF-104 v3 JS mock, whose
// `context` entry is TC-API-069's). Written in Plan step 4 part 2 (amendment A-230); the page functions and hooks they use are listed in
// specs/mia/amendments/A-230-note.md, section "Page interface" (an addition to specs/mia/goals/G-V4.EDIT/page-interface-note.md). The checks read
// DOM text and attributes, the editor controller's state() and what the page hands to the drawing, never pixels (as EDIT's TR-EDIT-004).
// TC-GA-043 also carries TD-120's page check (D-656): a refusal of the record check named by route 8 is shown and withholds Keep.
// Run with: node --test tests/acceptance/context_edit_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { fixtureVersions, textOf, offered } from '../helpers/graph_view_page.mjs';
import { setField } from '../helpers/graph_edit_page.mjs';
import { CATEGORIES, RELATIONS, lookup, other, headerOf, contextPage, settle } from '../helpers/context_edit_page.mjs';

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
/** the values of the options of a select, the empty one left out */
const values = (root, selector) => root.querySelectorAll(`${selector} option`).map((o) => o.value).filter((v) => v !== '');
/** fails naming a function of the A-230 interface the page does not have yet */
function need(object, name) {
  assert.equal(typeof object[name], 'function', `${name} is not there (A-230 note, section "Page interface")`);
}
/** the answer of route 8 for `graph`, asked from the mock directly (not through the page) */
async function checkAnswer(mock, id, graph) {
  const answer = await mock.fetch(`/api/v2/graphs/${id}/check`, { method: 'POST', body: JSON.stringify({ graph }), headers: { Origin: mock.origin } });
  return answer.json();
}

test('TC-GA-042 REQ-GA-046: the kinds of a new step are the categories of the working copy\'s header, in header order', async () => {
  // Example: ctx.lookup -> claim, source, topic; copy person from ctx.other -> claim, source, topic, person; undo -> claim, source, topic;
  // cp2.multi (workflow) -> data, transform, master and no header part.
  // Given the page on the v3 JS mock with ctx.lookup open for editing and ctx.other in the list, as the owner
  const { root, viewer, editor } = await contextPage();
  await editor.edit();
  // When the owner opens the choice of a new step's kind
  const kinds = () => root.querySelectorAll('select[data-add-type] option').map((o) => [o.value, o.textContent]);
  // Then it offers the categories of ctx.lookup's header in header order, each by its name
  assert.deepEqual(kinds(), [['claim', 'claim'], ['source', 'source'], ['topic', 'topic']]);
  // When the owner copies the category person from ctx.other
  need(editor, 'copyDefinitions');
  await editor.copyDefinitions('ctx.other', ['person'], []);
  // Then person is offered too, after the others
  assert.deepEqual(kinds().map(([value]) => value), ['claim', 'source', 'topic', 'person']);
  // When the owner undoes the copy
  await editor.undo();
  // Then person is no longer offered
  assert.deepEqual(kinds().map(([value]) => value), ['claim', 'source', 'topic']);
  // And a workflow graph keeps the fixed types of its profile and has no header part (EDIT's seven parts, REQ-GA-079)
  await editor.discard();
  await viewer.open('cp2.multi');
  await settle();
  await editor.edit();
  assert.deepEqual(kinds().map(([value]) => value), ['data', 'transform', 'master']);
  assert.equal(root.querySelector('[data-part=header]'), null);
});

test('TC-GA-043 REQ-GA-047 HR-008: the source note is a required field of every step and connection; an item without one is named; a record refusal withholds Keep', async () => {
  // Example: c.boil -> fields text, confidence, source ("source note (where this comes from)"); cleared -> "Every item needs a source note.", the note
  // stays; e1 -> relation, source; a new claim and a connection without a note -> [data-rule=source_note] names both, Keep disabled;
  // cp2.multi with a new processing step (tool "") -> [data-refused=schema_break] "toolbox_id", no [data-rules-ok], Keep disabled (TD-120, D-656).
  // Given ctx.lookup open for editing
  const { root, viewer, editor } = await contextPage();
  await editor.edit();
  const formFields = () => root.querySelectorAll('[data-part=form] [data-form-field]').map((f) => f.getAttribute('data-form-field'));
  // When the owner selects the claim c.boil
  await viewer.selectStep('c.boil');
  await settle();
  // Then its form has the claim's fields and then the source note, labelled as the profile says, holding the stored note
  assert.deepEqual(formFields(), ['text', 'confidence', 'source']);
  // And every text field of a context graph's form is multi-line (a textarea, D-659), the number field an input
  const tagOf = (name) => root.querySelector(`[data-part=form] [data-form-field="${name}"]`)?.tagName;
  assert.deepEqual(['text', 'confidence', 'source'].map(tagOf), ['TEXTAREA', 'INPUT', 'TEXTAREA']);
  const note = root.querySelector('[data-part=form] [data-form-field="source"]');
  assert.equal(labelOf(note), 'source note (where this comes from)');
  assert.equal(note.value, 'owner, 2026-11-28');
  // When the owner clears the note
  const kept = editor.state().working;
  await setField(root, 'source', '');
  // Then the field's message is shown beside it, and the working copy keeps the note (a value that does not fit is not applied, REQ-GA-074)
  assert.equal(textOf(root, '[data-form-error="source"]').trim(), 'Every item needs a source note.');
  assert.deepEqual(editor.state().working, kept);
  // When the owner selects the connection e1 and clears its note
  await viewer.selectConnection('e1');
  await settle();
  assert.deepEqual(formFields(), ['relation', 'source']);
  assert.deepEqual(['relation', 'source'].map(tagOf), ['SELECT', 'TEXTAREA']);
  await setField(root, 'source', '');
  // Then the same message is shown, and nothing changed
  assert.equal(textOf(root, '[data-form-error="source"]').trim(), 'Every item needs a source note.');
  assert.deepEqual(editor.state().working, kept);
  // When the owner adds a claim (its start content is its category only) and connects it to t.water by about, leaving the note empty
  const id = await editor.addStep('claim');
  assert.deepEqual(editor.state().working.nodes.at(-1), { id, data: { type: 'claim' } });
  await editor.connect(id, 't.water');
  await settle();
  await setField(root, '[data-connect-field="relation"]', 'about');
  root.querySelector('#connect-add').click();
  await settle();
  const edge = editor.state().working.edges.at(-1);
  assert.deepEqual([edge.from, edge.to, edge.data], [id, 't.water', { relation: 'about' }]);
  // Then the rule source_note names the new step and the new connection, and Keep is disabled
  const rule = textOf(root, '[data-rule="source_note"]');
  for (const part of [id, edge.id]) assert.ok(rule.includes(part), `${part} not named in "${rule}"`);
  assert.equal(offered(root, '#edit-keep'), false);

  // Given cp2.multi (a workflow graph) open for editing on a page of its own (TD-120's target, D-656)
  const wf = await contextPage('cp2.multi');
  await wf.editor.edit();
  // When the owner adds a processing step, whose start content has the tool ""
  await wf.editor.addStep('transform');
  // Then route 8 answers no broken rule and the record check's refusal (the mock's side of golden 17, so this check can fail)
  assert.deepEqual(await checkAnswer(wf.mock, 'cp2.multi', wf.editor.state().working),
    { rules: [], refused: { rule: 'schema_break', detail: 'toolbox_id' } });
  // And the side panel names the refusal with its rule and detail, does not say that no rule is broken, and withholds Keep with its note
  assert.ok(wf.root.querySelector('[data-part=rules] [data-refused="schema_break"]'), 'no [data-refused="schema_break"] in the rules part');
  assert.ok(textOf(wf.root, '[data-refused="schema_break"]').includes('toolbox_id'));
  assert.equal(wf.root.querySelector('[data-rules-ok]'), null);
  assert.equal(offered(wf.root, '#edit-keep'), false);
  assert.equal(textOf(wf.root, '[data-keep-note]').trim(), 'Fix the rules above to keep');
});

test('TC-GA-044 REQ-GA-048: only the relations whose ends allow the two steps are offered; none, with a sentence, for a pair no relation allows', async () => {
  // Example: new claim -> t.water: about; s.book -> c.boil: supports; t.water -> c.boil: nothing, "No relation of this graph allows this connection."
  // Given ctx.lookup open for editing, with a new claim step
  const { root, editor } = await contextPage();
  await editor.edit();
  const id = await editor.addStep('claim');
  const relations = () => values(root, '[data-connect-field="relation"]');
  // When the owner connects the claim to the topic t.water
  await editor.connect(id, 't.water');
  await settle();
  // Then only about is offered (claim to topic), and no sentence says that none fits
  assert.deepEqual(relations(), ['about']);
  assert.equal(textOf(root, '[data-connect-note]').trim(), '');
  // When the owner connects the source s.book to the claim c.boil
  await editor.connect('s.book', 'c.boil');
  await settle();
  // Then only supports is offered
  assert.deepEqual(relations(), ['supports']);
  // When the owner connects the topic t.water to the claim c.boil, which no relation of the graph allows
  await editor.connect('t.water', 'c.boil');
  await settle();
  // Then no relation is offered and the form says why
  assert.deepEqual(relations(), []);
  assert.equal(textOf(root, '[data-connect-note]').trim(), 'No relation of this graph allows this connection.');
});

test('TC-GA-045 REQ-GA-049: the header is edited as JSON text in the working copy, with the live rule check and undo', async () => {
  // Example: the text shows {categories, relations, budget 800}; budget 0 -> working budget 0, entry change_header budget 800 -> 0,
  // [data-rule=budget], Keep disabled; undo -> budget 800, no entry, [data-rules-ok], Keep enabled.
  // Given ctx.lookup open for editing
  const { root, editor } = await contextPage();
  await editor.edit();
  // When the owner opens the header text
  const text = () => root.querySelector('[data-part=header] textarea[data-header-text]');
  assert.ok(text(), 'no textarea[data-header-text] in [data-part=header] (A-230 note, section "Page interface")');
  // Then it holds the categories, relations and budget of ctx.lookup as JSON
  assert.deepEqual(JSON.parse(text().value), headerOf(lookup()));
  // When the owner sets the budget to 0 in the text
  await setField(root, 'textarea[data-header-text]', JSON.stringify({ ...headerOf(lookup()), budget: 0 }));
  // Then the working copy has budget 0, with one change_header entry, and the rule budget is shown while Keep is disabled
  assert.equal(editor.state().working.budget, 0);
  assert.deepEqual(editor.state().entries, [{ op: 'change_header', target: 'budget', before: 800, after: 0, reason: null }]);
  assert.ok(textOf(root, '[data-rule="budget"]').includes('budget'), 'the rule budget is not shown');
  assert.equal(offered(root, '#edit-keep'), false);
  // When the owner undoes
  await editor.undo();
  // Then the budget is 800 again in the working copy and in the text, no rule is broken and Keep is enabled
  assert.equal(editor.state().working.budget, 800);
  assert.deepEqual(editor.state().entries, []);
  assert.equal(JSON.parse(text().value).budget, 800);
  assert.ok(root.querySelector('[data-rules-ok]'), 'no [data-rules-ok] after undo');
  assert.equal(offered(root, '#edit-keep'), true);
});

test('TC-GA-046 REQ-GA-050: header text that is not a JSON object of the three fields is named beside the text and changes nothing', async () => {
  // Example: '{"budget": 5,' -> a message, working copy, entries, undo and rule report as before, no check sent; '[1]' -> the same; 1 MB of
  // JSON with a fourth key -> the same, without hanging (edge input).
  // Given ctx.lookup open for editing
  const { root, mock, editor } = await contextPage();
  await editor.edit();
  const snapshot = () => ({ state: editor.state(), rules: textOf(root, '[data-part=rules]'), checks: checks(mock) });
  const before = snapshot();
  for (const typed of ['{"budget": 5,', '[1]', `{"budget": 5, "padding": "${'x'.repeat(1000000)}"}`]) {
    // When the owner enters the text
    await setField(root, 'textarea[data-header-text]', typed);
    // Then a message is shown beside the text
    assert.ok(textOf(root, '[data-header-error]').trim(), `no message for ${typed.slice(0, 20)}`);
    // And the working copy, its entries, undo and the rule report are as before, and no check was sent
    assert.deepEqual(snapshot(), before, typed.slice(0, 20));
  }
});

test('TC-GA-047 REQ-GA-051: categories and relations are copied from another context graph into the working copy; what is there is named', async () => {
  // Example: copy person, topic and knows_about from ctx.other -> person and knows_about added, "topic" named, two change_header entries,
  // ctx.other read and nothing written; undo -> the header of ctx.lookup; the same copy of person through the side panel -> person added.
  // Given ctx.lookup open for editing, ctx.other in the list
  const { root, mock, editor } = await contextPage();
  await editor.edit();
  // Then the copy offers the other context graphs of the list (not ctx.lookup itself, no workflow graph)
  assert.deepEqual(values(root, '[data-part=header] select[data-copy-from]'), ['ctx.other']);
  // When the owner copies the categories person and topic and the relation knows_about from ctx.other
  need(editor, 'copyDefinitions');
  await editor.copyDefinitions('ctx.other', ['person', 'topic'], ['knows_about']);
  // Then person and knows_about are added at the end, as ctx.other defines them, and topic is not added again
  const working = editor.state().working;
  assert.deepEqual(working.categories, [...CATEGORIES, other().categories[1]]);
  assert.deepEqual(working.relations, [...RELATIONS, other().relations[0]]);
  // And topic is named as already present, person is not
  const message = textOf(root, '[data-copy-message]');
  assert.ok(message.includes('topic') && !message.includes('person'), message);
  // And the copy is one change with one change_header entry per changed field
  assert.deepEqual(editor.state().entries.map((e) => [e.op, e.target]), [['change_header', 'categories'], ['change_header', 'relations']]);
  // And ctx.other was read through route 4, and nothing was written
  assert.ok(mock.requests.some((r) => r.method === 'GET' && r.path === '/api/v2/graphs/ctx.other'), 'ctx.other was not read');
  assert.deepEqual(writes(mock), []);
  // When the owner undoes
  await editor.undo();
  // Then the header is ctx.lookup's again and nothing is listed as changed
  assert.deepEqual(headerOf(editor.state().working), headerOf(lookup()));
  assert.deepEqual(editor.state().entries, []);
  // When the owner copies person through the side panel's controls
  await setField(root, 'select[data-copy-from]', 'ctx.other');
  await setField(root, 'input[data-copy-categories]', 'person');
  await setField(root, 'input[data-copy-relations]', '');
  root.querySelector('#copy-add').click();
  await settle();
  // Then person is added
  assert.deepEqual(editor.state().working.categories.map((c) => c.id), ['claim', 'source', 'topic', 'person']);
});

test('TC-GA-048 REQ-GA-052: each step of a context graph is drawn with its category\'s shape and colour from the page-side table and labelled with its name', async () => {
  // Example (as changed by A-403 and A-348, REQ-GA-215): table topic ellipse colour-a, claim box colour-b, default dot colour-z -> t.water ellipse colour-a
  // "water\ntopic" (no name: its title), c.boil box colour-b "c.boil\nclaim" (neither name nor title: its ID), s.book dot colour-z "s.book\nsource", and the person step p.ada
  // (not in the table, name "Ada") dot colour-z, labelled "Ada\nperson".
  const { pictureOf } = await import('../../graph_app/adapter.js');
  const { LOOK } = await import('../../graph_app/context-look.js');
  // Given a look table giving topic an ellipse in one colour and claim a box in another, and ctx.lookup with an added step of category person
  const table = { categories: { topic: { shape: 'ellipse', color: 'colour-a' }, claim: { shape: 'box', color: 'colour-b' } },
    default: { shape: 'dot', color: 'colour-z' } };
  const graph = lookup();
  graph.nodes.push({ id: 'p.ada', data: { type: 'person', name: 'Ada', source: 'owner' } });
  // When the picture of the graph is made with that table
  const picture = pictureOf({ graph, look: table });
  // Then each step has its category's shape and colour, its name (else its title, else its ID) over the category's name; person and source get the table's default
  assert.deepEqual(Object.fromEntries(picture.nodes.map((n) => [n.id, [n.shape, n.color, n.label]])), {
    'c.boil': ['box', 'colour-b', 'c.boil\nclaim'], 'c.freeze': ['box', 'colour-b', 'c.freeze\nclaim'],
    's.book': ['dot', 'colour-z', 's.book\nsource'], 't.water': ['ellipse', 'colour-a', 'water\ntopic'],
    'p.ada': ['dot', 'colour-z', 'Ada\nperson'],
  });
  // And a workflow graph is drawn as before, whatever the table says (VIEW's shapes)
  const multi = fixtureVersions().filter((v) => v.graph.id === 'cp2.multi').at(-1).graph;
  assert.deepEqual(pictureOf({ graph: multi, look: table }).nodes, pictureOf({ graph: multi }).nodes);
  // When the page draws ctx.lookup
  const { drawing } = await contextPage();
  // Then it uses the page's own table: a default look with a shape and a colour, and per step its category's look
  assert.ok(LOOK?.default?.shape && LOOK?.default?.color, 'graph_app/context-look.js LOOK has no default shape and colour');
  const lookOf = (type) => LOOK.categories?.[type] ?? LOOK.default;
  const typeOf = Object.fromEntries(lookup().nodes.map((n) => [n.id, n.data.type]));
  for (const n of drawing.last().data.nodes) assert.deepEqual([n.shape, n.color], [lookOf(typeOf[n.id]).shape, lookOf(typeOf[n.id]).color], n.id);
});

test('TC-GA-049 REQ-GA-053: a context graph shows a legend of the categories drawn; a workflow graph a legend of its step types (D-658)', async () => {
  // Example: ctx.lookup -> [data-legend-item] claim, source, topic with LOOK's shape and colour, no "data step", "processing", "loop-controlling";
  // cp2.multi (steps data and transform) -> [data-legend-item] data "data" ellipse, transform "processing" box, no category; swarm.one -> no legend.
  const { LOOK } = await import('../../graph_app/context-look.js');
  const { kindOf } = await import('../../graph_app/step-marks.js');
  const lookOf = (type) => LOOK.categories?.[type] ?? LOOK.default;
  // Given ctx.lookup shown
  const { root, viewer } = await contextPage();
  // Then the picture area holds a legend with one item per category of its steps, in header order, with its name, shape and colour
  assert.ok(root.querySelector('[data-area=picture] [data-legend]'), 'no [data-legend] in the picture area (A-230 note, section "Page interface")');
  const items = root.querySelectorAll('[data-legend-item]').map((i) => [i.getAttribute('data-legend-item'), i.textContent.trim(), i.getAttribute('data-shape'), i.getAttribute('data-color')]);
  assert.deepEqual(items, ['claim', 'source', 'topic'].map((c) => [c, c, lookOf(c).shape, lookOf(c).color]));
  // And it says nothing of workflow steps
  const words = textOf(root, '[data-legend]').toLowerCase();
  for (const word of ['data step', 'processing', 'loop-controlling']) assert.ok(!words.includes(word), `"${word}" in the legend`);
  // When the owner opens the workflow graph cp2.multi (steps of the types data and transform)
  await viewer.open('cp2.multi');
  await settle();
  // Then the legend lists the workflow step types its steps use, in the order data, transform, master, each with VIEW's shape and word of
  // that type (graph_app/step-marks.js kindOf, REQ-GA-026: data ellipse "data", transform box "processing", master hexagon "loop-controlling")
  assert.ok(shown(root, '[data-area=picture] [data-legend]'), 'no workflow legend in the picture area');
  const workflowItems = root.querySelectorAll('[data-legend-item]').map((i) => [i.getAttribute('data-legend-item'), i.textContent.trim(), i.getAttribute('data-shape')]);
  assert.deepEqual(workflowItems, [['data', 'data', 'ellipse'], ['transform', 'processing', 'box']]);
  assert.deepEqual(workflowItems, ['data', 'transform'].map((t) => { const k = kindOf({ data: { type: t } }, true); return [t, k.kind, k.shape]; }));
  // And no category is named in it
  for (const c of ['claim', 'source', 'topic']) assert.ok(!textOf(root, '[data-legend]').includes(c), `"${c}" in the workflow legend`);
  // When the owner opens swarm.one, a graph of another kind
  const other = await contextPage('cp2.multi', (mock) => {
    mock.seed({ id: 'swarm.one', kind: 'swarm', description: 'a graph of another kind', nodes: [{ id: 'a1', data: { type: 'agent' } }], edges: [] }, 'anna');
  });
  await other.viewer.open('swarm.one');
  await settle();
  // Then no legend is shown (REQ-GA-028: one neutral shape, nothing to explain)
  assert.equal(shown(other.root, '[data-legend]'), false);
});
