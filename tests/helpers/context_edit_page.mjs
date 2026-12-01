// Stand-ins of the page checks of G-V4.CONTEXT (TC-GA-042 to 049; protected, amendment A-230). EDIT's helper stays in force and is reused: the
// page runs on the fake DOM over the IF-104 v3 JS mock (only through its routes), whose `context` entry is the answer of TC-API-069
// (TR-CONTEXT-005), with the editor added by createEditor and VIEW's recording drawing extended by the connecting drag.
//
// LOOKUP and OTHER are `ctx.lookup` and `ctx.other` of proto_checks/cp26_check_fixtures.py at prototype/g-v4 commit 079eb7e9 (round 06, validated
// by the owner, D-645; TR-CONTEXT-002), written as JavaScript; tests/helpers/context_graphs.py holds the same graphs for the Python checks.
// A change of either is a change of this protected helper.
import { seededV3Mock, editorPageWith, settle } from './graph_edit_page.mjs';

export { settle };

// ---------------------------------------------------------------- FIXTURE: cp26_check_fixtures.py at 079eb7e9, as JavaScript
export const CATEGORIES = [
  { id: 'claim', name: 'claim', fields: [{ name: 'text', label: 'the claim', input: 'text', required: true },
    { name: 'confidence', label: 'how sure (0 to 1)', input: 'number', above: 0 }] },
  { id: 'source', name: 'source', fields: [{ name: 'ref', label: 'where it is', input: 'text', required: true },
    { name: 'medium', label: 'medium', input: 'choice', options: ['book', 'web', 'note'], required: true }] },
  { id: 'topic', name: 'topic', fields: [{ name: 'title', label: 'title', input: 'text', required: true }] },
];
export const RELATIONS = [{ name: 'supports', from: ['source'], to: ['claim'] }, { name: 'about', from: ['claim'], to: ['topic'] }];

/** the context graph of the lookup skill in small: two claims, a source, a topic; every item with its source note */
export function lookup(gid = 'ctx.lookup') {
  return {
    id: gid, kind: 'context', context_graph_id: '', testbench_id: '', description: 'what the lookup skill reads',
    categories: structuredClone(CATEGORIES), relations: structuredClone(RELATIONS), budget: 800,
    nodes: [{ id: 'c.boil', data: { type: 'claim', text: 'water boils at 100 C at sea level', confidence: 0.9, source: 'owner, 2026-11-28' } },
      { id: 'c.freeze', data: { type: 'claim', text: 'water freezes at 0 C', source: 'owner, 2026-11-28' } },
      { id: 's.book', data: { type: 'source', ref: 'Physics for all, p. 12', medium: 'book', source: "owner's shelf" } },
      { id: 't.water', data: { type: 'topic', title: 'water', source: 'owner' } }],
    edges: [{ id: 'e1', from: 's.book', to: 'c.boil', data: { relation: 'supports', source: 'owner' } },
      { id: 'e2', from: 'c.boil', to: 't.water', data: { relation: 'about', source: 'owner' } },
      { id: 'e3', from: 'c.freeze', to: 't.water', data: { relation: 'about', source: 'owner' } }],
  };
}

/** a second context graph with its own categories: one shared definition (topic), one of its own (person), one relation */
export function other(gid = 'ctx.other') {
  return {
    id: gid, kind: 'context', context_graph_id: '', testbench_id: '', description: 'a second graph to copy from',
    categories: [structuredClone(CATEGORIES[2]),
      { id: 'person', name: 'person', fields: [{ name: 'name', label: 'name', input: 'text', required: true }] }],
    relations: [{ name: 'knows_about', from: ['person'], to: ['topic'] }],
    nodes: [{ id: 'p.ada', data: { type: 'person', name: 'Ada', source: 'owner' } },
      { id: 't.math', data: { type: 'topic', title: 'mathematics', source: 'owner' } }],
    edges: [{ id: 'e1', from: 'p.ada', to: 't.math', data: { relation: 'knows_about', source: 'owner' } }],
  };
}
// ---------------------------------------------------------------- FIXTURE end

/** the header fields of a graph or working copy, as the header text shows them (REQ-GA-049) */
export const headerOf = (g) => ({ categories: g.categories, relations: g.relations, budget: g.budget });

/** the page with `open` opened from the v3 JS mock seeded with cp2.multi, ctx.lookup and ctx.other (anna, the owner); `setup(mock)` runs first */
export async function contextPage(open = 'ctx.lookup', setup = () => {}) {
  const mock = await seededV3Mock(['cp2.multi']);
  mock.seed(lookup(), 'anna');
  mock.seed(other(), 'anna');
  setup(mock);
  const page = await editorPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open(open);
  await settle();
  return page;
}
