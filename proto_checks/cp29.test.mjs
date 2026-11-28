// PROTOTYPE round 06 CP29 checks (node --test): the header of a context graph in the working copy, and the copy of categories (D-632)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { setHeader, copyDefinitions, headerOf, profileFor, nodeTypes } from '../graph_app_v2/edit-model.js';

const G = JSON.parse(readFileSync(new URL('./ctx_lookup.json', import.meta.url)));
const ANSWER = JSON.parse(readFileSync(new URL('./kinds_answer.json', import.meta.url)));
const OTHER = { kind: 'context', nodes: [], edges: [],
  categories: [G.categories[2], { id: 'person', name: 'person', fields: [{ name: 'name', label: 'name', input: 'text', required: true }] }],
  relations: [{ name: 'knows_about', from: ['person'], to: ['topic'] }] };

test('the header typed as JSON replaces categories, relations and budget of the working copy; a key left out is removed', () => {
  const r = setHeader(G, JSON.stringify({ categories: G.categories.slice(0, 1), relations: [] }));
  assert.equal(r.error, null);
  assert.deepEqual(headerOf(r.graph), { categories: G.categories.slice(0, 1), relations: [] });
  assert.deepEqual(G.categories.length, 3, 'the graph given is not changed');
  assert.deepEqual(nodeTypes(profileFor(ANSWER, r.graph).profile), [{ type: 'claim', name: 'claim' }], 'the edit bar offers the new types');
});

test('the header text is refused when it is not a JSON object of the three keys', () => {
  assert.equal(setHeader(G, '{').error, 'This is not valid JSON.');
  assert.equal(setHeader(G, '[]').error, 'This must be a JSON object.');
  assert.match(setHeader(G, '{"nodes": []}').error, /not nodes/);
  assert.equal(setHeader(G, '{"categories": 3}').error, 'categories must be a list.');
});

test('categories and relations are copied from another graph and belong to this one afterwards', () => {
  const r = copyDefinitions(G, OTHER, ['person'], ['knows_about']);
  assert.equal(r.error, null);
  assert.deepEqual(r.graph.categories.map((c) => c.id), ['claim', 'source', 'topic', 'person']);
  assert.deepEqual(r.graph.relations.map((x) => x.name), ['supports', 'about', 'knows_about']);
  r.graph.categories[3].fields[0].label = 'changed here';
  assert.equal(OTHER.categories[1].fields[0].label, 'name', 'a later change here does not reach the other graph');
});

test('a category that is the same here is left as it is; a different one with the same ID is refused', () => {
  assert.equal(copyDefinitions(G, OTHER, ['topic']).graph.categories.length, 3);
  const clash = { ...OTHER, categories: [{ ...G.categories[2], name: 'subject' }] };
  assert.match(copyDefinitions(G, clash, ['topic']).error, /different category "topic"/);
});

test('a relation is copied only with all its categories; an unknown name is refused', () => {
  assert.match(copyDefinitions(G, OTHER, [], ['knows_about']).error, /needs the categories person: copy them too/);
  assert.match(copyDefinitions(G, OTHER, ['ghost']).error, /no category "ghost"/);
  assert.match(copyDefinitions(G, OTHER, [], ['nope']).error, /no relation "nope"/);
});
