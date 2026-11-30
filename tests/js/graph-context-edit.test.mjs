// Editing a context graph in the working copy (graph_app/edit-model.js, G-V4.CONTEXT T-05, REQ-GA-046 to 051). Pure functions: the graph
// handed in is never touched. Behaviour of round 06 (prototype/g-v4 079eb7e9, profileFor, relationsBetween, setHeader, copyDefinitions),
// rewritten test-first. Run: node --test tests/js/graph-context-edit.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { workingCopy, profileFor, relationsBetween, connectionFields, headerText, setHeader, copyDefinitions } from '../../graph_app/edit-model.js';

const SOURCE = { name: 'source', label: 'source note', input: 'text', required: true, message: 'Every item needs a source note.' };
const RELATION = { name: 'relation', label: 'relation', input: 'choice', list: 'relations', required: true };
const PROFILE = { editable: true, types_from: 'header', node_types: [], node_fields: [SOURCE], connection_fields: [RELATION, SOURCE] };
const FIXED = { editable: true, node_types: [{ type: 'data', name: 'data step', fields: [{ name: 'as', input: 'text' }] }], connection_fields: [] };
const graph = () => ({
  id: 'g', kind: 'context', description: 'd',
  categories: [{ id: 'claim', name: 'Claim', fields: [{ name: 'text', input: 'text' }, { name: 'confidence', input: 'number', above: 0 }] },
    { id: 'topic', name: 'topic', fields: [] }],
  relations: [{ name: 'about', from: ['claim'], to: ['topic'] }],
  budget: 800,
  nodes: [{ id: 'c', data: { type: 'claim', source: 'me' } }, { id: 't', data: { type: 'topic', source: 'me' } }],
  edges: [],
});
const other = () => ({
  id: 'o', kind: 'context',
  categories: [{ id: 'topic', name: 'topic', fields: [] }, { id: 'person', name: 'Person', fields: [] }],
  relations: [{ name: 'knows', from: ['person'], to: ['topic'] }, { name: 'about', from: ['person'], to: ['topic'] }],
  nodes: [], edges: [],
});

test('REQ-GA-049: the working copy of a profile with types from the header also holds the header fields the graph has', () => {
  // Example: context graph -> description, nodes, edges, categories, relations, budget; the same graph under a fixed profile -> no header.
  // Given a context graph without budget
  const g = graph();
  delete g.budget;
  // When its working copy is made for the header profile and for a fixed profile
  // Then only the first holds the header fields, and only those the graph has
  assert.deepEqual(Object.keys(workingCopy(g, PROFILE)), ['description', 'nodes', 'edges', 'categories', 'relations']);
  assert.deepEqual(Object.keys(workingCopy(g, FIXED)), ['description', 'nodes', 'edges']);
});

test('REQ-GA-046, 047: the step types are the categories in header order, with their fields, then the source note; text fields are multi-line', () => {
  // Example: claim, topic -> types claim "Claim" {type: claim}, topic; claim fields text (multi-line), confidence, source (multi-line).
  // Given the context profile and a working copy
  // When the profile for that working copy is made
  const p = profileFor(PROFILE, graph());
  // Then the types are the categories in header order with their names and start content
  assert.deepEqual(p.node_types.map((t) => [t.type, t.name, t.start]), [['claim', 'Claim', { type: 'claim' }], ['topic', 'topic', { type: 'topic' }]]);
  // And a type's fields are its category's, then the profile's node fields, the text fields multi-line (D-659)
  assert.deepEqual(p.node_types[0].fields.map((f) => [f.name, Boolean(f.multiline)]), [['text', true], ['confidence', false], ['source', true]]);
  assert.deepEqual(p.connection_fields.map((f) => [f.name, Boolean(f.multiline)]), [['relation', false], ['source', true]]);
  // And the graph handed in and the profile are unchanged; a fixed profile is returned as it is
  assert.equal(PROFILE.node_types.length, 0);
  assert.equal(profileFor(FIXED, graph()), FIXED);
});

test('REQ-GA-046: a header whose categories are not a list gives no types (the rule header names it)', () => {
  // Example: categories "x" -> no types; a category entry without id is left out.
  // Given working copies with a malformed header
  // When the profile is made
  // Then it offers no type for what is not a category
  assert.deepEqual(profileFor(PROFILE, { ...graph(), categories: 'x' }).node_types, []);
  assert.deepEqual(profileFor(PROFILE, { ...graph(), categories: [null, { name: 'n' }, { id: 'a' }] }).node_types.map((t) => t.type), ['a']);
});

test('REQ-GA-048: only the relations whose from lists the first end\'s category and whose to lists the second\'s', () => {
  // Example: c -> t: about; t -> c: none; an unknown step: none.
  // Given the working copy
  // When the relations between two steps are asked
  // Then only those the ends allow are given
  assert.deepEqual(relationsBetween(graph(), 'c', 't'), ['about']);
  assert.deepEqual(relationsBetween(graph(), 't', 'c'), []);
  assert.deepEqual(relationsBetween(graph(), 'x', 't'), []);
  assert.deepEqual(relationsBetween({ ...graph(), relations: 'x' }, 'c', 't'), []);
});

test('REQ-GA-048: a field with the list "relations" chooses from the relations the ends allow, after an empty one', () => {
  // Example: c -> t: relation options ['', 'about'], no list key; the source field unchanged.
  // Given the connection fields of the context profile
  // When they are made for the ends c and t
  const [relation, source] = connectionFields(profileFor(PROFILE, graph()), graph(), 'c', 't');
  // Then the relation is a choice of the allowed relations and the source note is as before
  assert.deepEqual(relation.options, ['', 'about']);
  assert.equal(relation.list, undefined);
  assert.equal(source.name, 'source');
});

test('REQ-GA-049: the header text holds the header fields the working copy has; a changed field gives one change_header entry', () => {
  // Example: budget 800 -> 0: entry change_header budget 800 -> 0; categories removed: before the list, after null; the same text: no change.
  // Given a working copy
  const g = graph();
  const header = JSON.parse(headerText(g));
  assert.deepEqual(header, { categories: g.categories, relations: g.relations, budget: 800 });
  // When the budget is set to 0
  const changed = setHeader(g, JSON.stringify({ ...header, budget: 0 }));
  // Then the copy has budget 0 and one entry, the graph handed in is unchanged
  assert.equal(changed.graph.budget, 0);
  assert.deepEqual(changed.entries, [{ op: 'change_header', target: 'budget', before: 800, after: 0, reason: null }]);
  assert.equal(g.budget, 800);
  // When the categories are left out of the text
  const removed = setHeader(g, JSON.stringify({ relations: g.relations, budget: 800 }));
  // Then the categories are gone with one entry
  assert.equal('categories' in removed.graph, false);
  assert.deepEqual(removed.entries.map((e) => [e.target, e.after]), [['categories', null]]);
  // And the same text in another key order changes nothing
  assert.equal(setHeader(g, JSON.stringify({ budget: 800, relations: g.relations, categories: g.categories })), null);
});

test('REQ-GA-050: header text that is not JSON, not an object, or holds another key is refused with a message', () => {
  // Example: '{"budget": 5,' -> not JSON; '[1]' and 'null' -> not an object; {"budget": 5, "padding": ..} -> names padding.
  // Given a working copy
  // When texts that are not an object of the three fields are set
  // Then each gives an error and no graph
  for (const text of ['{"budget": 5,', '[1]', 'null', '{"budget": 5, "padding": "x"}', '']) {
    const answer = setHeader(graph(), text);
    assert.ok(answer.error, text);
    assert.equal(answer.graph, undefined, text);
  }
  assert.match(setHeader(graph(), '{"budget": 5, "padding": "x"}').error, /padding/);
});

test('REQ-GA-051: categories and relations of another graph are added at the end; one the header has by ID or name is named', () => {
  // Example: person (by its name "Person"), topic; knows, about -> person and knows added, topic and about named; two entries.
  // Given a working copy and another context graph
  const g = graph();
  // When person, topic, knows and about are copied
  const copied = copyDefinitions(g, other(), ['Person', 'topic'], ['knows', 'about']);
  // Then person and knows are added at the end as the other graph defines them
  assert.deepEqual(copied.graph.categories, [...g.categories, other().categories[1]]);
  assert.deepEqual(copied.graph.relations, [...g.relations, other().relations[0]]);
  // And topic and about are named as present, with one entry per changed field
  assert.deepEqual(copied.present, ['topic', 'about']);
  assert.deepEqual(copied.entries.map((e) => [e.op, e.target, e.before, e.after]),
    [['change_header', 'categories', g.categories, copied.graph.categories], ['change_header', 'relations', g.relations, copied.graph.relations]]);
  assert.deepEqual(g.categories.length, 2, 'the working copy handed in is unchanged');
});

test('REQ-GA-051: a category whose name the header has under another ID is present; what the other graph lacks is named; nothing new: no entries', () => {
  // Example: the other graph's claim2 named "Claim" -> present; "ghost" -> missing; no entries.
  // Given another graph with a category named like one here, under another ID
  const source = { ...other(), categories: [{ id: 'claim2', name: 'Claim', fields: [] }] };
  // When it and an unknown one are copied
  const copied = copyDefinitions(graph(), source, ['claim2', 'ghost'], []);
  // Then nothing is added, claim2 is named present and ghost missing
  assert.deepEqual(copied.entries, []);
  assert.deepEqual(copied.present, ['claim2']);
  assert.deepEqual(copied.missing, ['ghost']);
});

test('D-856, REQ-GA-051: copying a relation brings the categories it needs along, named in the answer; the copy creates nothing broken', () => {
  // Example: knows (person -> topic) copied alone into a header with topic -> knows and person added; brought ['person']; topic not again.
  // Given a working copy without the category person and another graph whose relation knows needs it
  const g = graph();
  // When only the relation knows is copied
  const copied = copyDefinitions(g, other(), [], ['knows']);
  // Then person comes along at the end of the categories, as the other graph defines it, and is named
  assert.deepEqual(copied.graph.categories, [...g.categories, other().categories[1]]);
  assert.deepEqual(copied.graph.relations, [...g.relations, other().relations[0]]);
  assert.deepEqual(copied.brought, ['person']);
  // And every end of every relation is a category of the header
  const ids = new Set(copied.graph.categories.map((c) => c.id));
  assert.ok(copied.graph.relations.every((r) => [...r.from, ...r.to].every((id) => ids.has(id))));
  // And a category asked for by name is not brought twice, and nothing is brought when the relation is not copied
  assert.deepEqual(copyDefinitions(g, other(), ['Person'], ['knows']).brought, []);
  assert.deepEqual(copyDefinitions(g, other(), [], ['about', 'ghost']).brought, []);
});

test('D-858, REQ-GA-051: a copied relation does not bring a category whose name the header has under another ID; the clash is named', () => {
  // Example: header has people named "Person"; knows (person -> topic) copied -> person not added, clashes [{id person, name Person, as people}].
  // Given a working copy with a category named "Person" under the ID people, and another graph whose relation knows needs person ("Person")
  const g = graph();
  const working = { ...g, categories: [...g.categories, { id: 'people', name: 'Person', fields: [] }] };
  // When only the relation knows is copied
  const copied = copyDefinitions(working, other(), [], ['knows']);
  // Then no category is added and nothing is brought
  assert.deepEqual(copied.graph.categories, working.categories);
  assert.deepEqual(copied.brought, []);
  // And the clash is named with the category's ID, its name and the ID the header has it under
  assert.deepEqual(copied.clashes, [{ id: 'person', name: 'Person', as: 'people' }]);
  // And the relation itself is still copied (it waits for the owner), as the only changed field
  assert.deepEqual(copied.graph.relations, [...g.relations, other().relations[0]]);
  assert.deepEqual(copied.entries.map((e) => e.target), ['relations']);
  // And without a clash the answer names none
  assert.deepEqual(copyDefinitions(g, other(), [], ['knows']).clashes, []);
});
