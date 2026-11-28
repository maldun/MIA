// PROTOTYPE round 06 CP28 checks (node --test): the editor's page model with a context graph whose types come from its own header (D-632 to D-634)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { profileFor, profileOf, relationsBetween, headerOf, nodeTypes, typeName, addStep, formFor, applyForm, addConnection } from '../graph_app_v2/edit-model.js';
import { renderConnectionEditor } from '../graph_app_v2/edit-panel.js';

const ANSWER = JSON.parse(readFileSync(new URL('./kinds_answer.json', import.meta.url)));
const G = JSON.parse(readFileSync(new URL('./ctx_lookup.json', import.meta.url)));     // cp26_check_fixtures.lookup(), written by this round

test('the node types of a context graph are its categories, each with its fields and the source note', () => {
  const { editable, profile } = profileFor(ANSWER, G);
  assert.equal(editable, true);
  assert.deepEqual(nodeTypes(profile), [{ type: 'claim', name: 'claim' }, { type: 'source', name: 'source' }, { type: 'topic', name: 'topic' }]);
  assert.deepEqual(formFor(G.nodes[0], profile).fields.map((f) => f.name), ['text', 'confidence', 'source']);
  assert.equal(typeName(profile, 'claim'), 'claim');
  assert.equal(typeName(profile, 'place'), 'unknown');
});

test('another context graph gets its own types: nothing of the first graph leaks', () => {
  const other = { ...G, categories: [{ id: 'person', name: 'person', fields: [{ name: 'name', label: 'name', input: 'text', required: true }] }], relations: [] };
  assert.deepEqual(nodeTypes(profileFor(ANSWER, other).profile), [{ type: 'person', name: 'person' }]);
  assert.deepEqual(nodeTypes(profileFor(ANSWER, { ...G, categories: undefined }).profile), []);
});

test('a workflow graph is unchanged by profileFor (the fixed types of its kind)', () => {
  assert.deepEqual(profileFor(ANSWER, { kind: undefined, nodes: [], edges: [] }), profileOf(ANSWER, undefined));
});

test('a new step of a category starts with its type; the form refuses an empty required field and a missing source note', () => {
  const { profile } = profileFor(ANSWER, G);
  const r = addStep(G, 'c.new', 'claim', profile);
  assert.equal(r.error, null);
  const step = r.graph.nodes.at(-1);
  assert.deepEqual(step.data, { type: 'claim' });
  const bad = applyForm(step, { text: '', confidence: '', source: '' }, '', profile);
  assert.ok(bad.errors.text && bad.errors.source, JSON.stringify(bad.errors));
  assert.equal(bad.errors.source, 'Every item needs a source note.');
  const ok = applyForm(step, { text: 'ice floats', confidence: '0.8', source: 'owner' }, '', profile);
  assert.deepEqual(ok, { data: { type: 'claim', text: 'ice floats', confidence: 0.8, source: 'owner' }, errors: {} });
  assert.ok(applyForm(step, { text: 'x', confidence: '-1', source: 's' }, '', profile).errors.confidence);
  const choice = applyForm(G.nodes[2], { ref: 'p. 3', medium: 'radio', source: 's' }, '', profile);
  assert.match(choice.errors.medium, /One of: book, web, note/);
});

test('a field the category does not name stays and is edited as "other" text (a category is open)', () => {
  const { profile } = profileFor(ANSWER, G);
  const step = { id: 'c', data: { type: 'claim', text: 't', source: 's', remark: 'free' } };
  assert.deepEqual(JSON.parse(formFor(step, profile).other), { remark: 'free' });
});

test('the relations offered are those the graph allows between the two steps, by their categories', () => {
  assert.deepEqual(relationsBetween(G, 's.book', 'c.boil'), ['supports']);
  assert.deepEqual(relationsBetween(G, 'c.boil', 't.water'), ['about']);
  assert.deepEqual(relationsBetween(G, 't.water', 'c.boil'), []);
});

test('a new connection carries its relation and source note; a relation outside the list is refused', () => {
  const { profile } = profileFor(ANSWER, G);
  const r = addConnection(G, 'c.freeze', 't.water', { relation: 'about', source: 'owner' }, profile);
  assert.equal(r.error, null);
  assert.deepEqual(r.graph.edges.at(-1).data, { relation: 'about', source: 'owner' });
  assert.match(addConnection(G, 'c.freeze', 't.water', { relation: 'cites', source: 'owner' }, profile).error, /relation: One of: supports, about/);
});

test('the header travels with the working copy (check and keep send it)', () => {
  assert.deepEqual(Object.keys(headerOf(G)), ['categories', 'relations', 'budget']);
  assert.deepEqual(headerOf({ nodes: [], edges: [] }), {});
});

test('the connection form shows the relation as a choice and the source note as text', () => {
  const { profile } = profileFor(ANSWER, G);
  const doc = fakeDoc();
  const box = doc.createElement('div');
  const r = renderConnectionEditor(doc, box, G.edges[0], { profile, onApply: () => {}, onRemove: () => {} });
  assert.deepEqual(Object.keys(r.inputs), ['relation', 'source']);
  assert.equal(r.inputs.relation.value, 'supports');
  assert.equal(r.inputs.source.value, 'owner');
});

// a minimal document for the panel (as the round 05 checks use)
function fakeDoc() {
  const make = (tag) => {
    const node = { tagName: tag.toUpperCase(), children: [], attributes: {}, value: '', textContent: '', hidden: false, dataset: {}, listeners: {},
      append(...c) { this.children.push(...c); }, replaceChildren(...c) { this.children = c; }, setAttribute(k, v) { this.attributes[k] = v; },
      addEventListener(t, f) { this.listeners[t] = f; }, get options() { return this.children; } };
    return node;
  };
  return { createElement: make, createTextNode: (t) => ({ textContent: t }) };
}
