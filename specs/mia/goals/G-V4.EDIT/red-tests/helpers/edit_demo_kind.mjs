// The made-up kind `demo` of TR-EDIT-009 (G-V4.EDIT, protected): a kind that exists nowhere in the program, so a page that edits it knows no kind
// itself (round 05 finding 2). DEMO is copied unchanged from `const DEMO` of proto_checks/cp21.test.mjs at prototype/g-v4 commit 808e486c.

/** the kinds entry of `demo` as the kinds answer gives it (cp21.test.mjs at 808e486c) */
export const DEMO = {
  editable: true, rules: [], runs: false,
  node_types: [{ type: 'note', name: 'note', start: { type: 'note', title: '' },
    fields: [{ name: 'title', label: 'title', input: 'text', required: true, message: 'A note needs a title.' },
             { name: 'weight.count', label: 'weight', input: 'number', above: 0, whole: true },
             { name: 'colour', label: 'colour', input: 'choice', options: ['', 'red', 'blue'] }] }],
  connection_fields: [{ name: 'relation', label: 'relation', input: 'choice', options: ['', 'cites', 'contradicts'] }],
};

/** the words of the workflow kind that must not appear in the side panel of a `demo` graph (TR-EDIT-009) */
export const FORBIDDEN_WORDS = ['processing', 'loop-controlling', 'data step', 'tool', 'toolbox', 'transform', 'master'];

/** a `demo` graph of two notes and no connection, for the JS mock's `seed` */
export const DEMO_GRAPH = {
  id: 'demo.one', kind: 'demo', description: 'a graph of a kind the page has never seen',
  nodes: [{ id: 'n1', data: { type: 'note', title: 'first' } }, { id: 'n2', data: { type: 'note', title: 'second' } }],
  edges: [],
};

/** the IF-104 v3 JS mock with `demo` in its registry (rules, runs) and its profile (the rest of DEMO); returns the mock */
export function withDemoKind(mock) {
  const { rules, runs, ...profile } = structuredClone(DEMO);
  mock.registry.demo = { rules, runs };
  mock.profiles.demo = profile;
  return mock;
}
