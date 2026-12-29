// The working copy and its entries (graph_app/edit-model.js, G-V4.EDIT T-04, REQ-GA-056 to 060, 065). Pure functions: the graph handed in
// is never touched. Run: node --test tests/js/graph-edit-model.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { profileOf, workingCopy, addStep, removeStep, removeConnection, addConnection, changeData, fieldText, fieldValue } from '../../graph_app/edit-model.js';

const PROFILE = {
  editable: true,
  node_types: [{ type: 'data', name: 'data step', start: { type: 'data' }, fields: [{ name: 'value', label: 'value (JSON)', input: 'json' }] },
    { type: 'transform', name: 'processing step', start: { type: 'transform', toolbox_id: '' }, fields: [] }],
  connection_fields: [{ name: 'role', label: 'role', input: 'choice', options: ['', 'order'] }, { name: 'as', label: 'name', input: 'text' }],
};
const KINDS = { kinds: { workflow: PROFILE, context: { editable: false, reason: 'later' } }, unknown_reason: 'unknown kind' };
const graph = () => ({
  id: 'g', description: 'd', kind: 'workflow',
  nodes: [{ id: 'a', data: { type: 'data', value: 1 } }, { id: 'b', data: { type: 'transform', toolbox_id: 't' } }, { id: 'c', data: { type: 'data' } }],
  edges: [{ id: 'e1', from: 'a', to: 'b', data: {} }, { id: 'e2', from: 'b', to: 'c', data: { role: 'order' } }],
});

test('REQ-GA-056: the working copy holds description, steps and connections only, as a copy', () => {
  // Example: {id, kind, description, nodes, edges} -> {description, nodes, edges}; changing the copy leaves the graph as it was.
  // Given a stored graph
  const stored = graph();
  // When its working copy is made and changed
  const copy = workingCopy(stored);
  copy.nodes[0].data.value = 2;
  // Then the copy has the three parts and the stored graph is unchanged
  assert.deepEqual(Object.keys(copy), ['description', 'nodes', 'edges']);
  assert.equal(stored.nodes[0].data.value, 1);
});

test('REQ-GA-056: the profile of a kind; a kind not editable or unknown has none', () => {
  // Example: workflow -> editable with its profile; context -> not editable, reason "later"; plan -> not editable, "unknown kind".
  // Given the kinds answer
  // When the profile of three kinds is asked
  // Then only the editable kind gives a profile, the others their reason
  assert.deepEqual(profileOf(KINDS, 'workflow'), { editable: true, reason: null, profile: PROFILE });
  assert.deepEqual(profileOf(KINDS, 'context'), { editable: false, reason: 'later', profile: null });
  assert.deepEqual(profileOf(KINDS, 'plan'), { editable: false, reason: 'unknown kind', profile: null });
  assert.equal(profileOf(KINDS, undefined).editable, true, 'a graph without kind is a workflow graph');
});

test('REQ-GA-057: an added step gets a free ID and the start content of its type, as one add_step entry', () => {
  // Example: add transform twice -> transform.1, transform.2, each {type: transform, toolbox_id: ""}; entry add_step with after the content.
  // Given a graph that already uses transform.1
  const g = graph();
  g.nodes.push({ id: 'transform.1', data: { type: 'transform', toolbox_id: '' } });
  // When a transform is added twice
  const one = addStep(g, 'transform', PROFILE);
  const two = addStep(one.graph, 'transform', PROFILE);
  // Then the IDs are new and distinct, the content is the start content (a copy), the entries are add_step
  assert.deepEqual([one.id, two.id], ['transform.2', 'transform.3']);
  assert.deepEqual(two.graph.nodes.at(-1), { id: 'transform.3', data: { type: 'transform', toolbox_id: '' } });
  assert.notEqual(two.graph.nodes.at(-1).data, PROFILE.node_types[1].start);
  assert.deepEqual(one.entries, [{ op: 'add_step', target: 'transform.2', before: null, after: { type: 'transform', toolbox_id: '' }, reason: null }]);
  assert.equal(g.nodes.length, 4, 'the graph handed in is unchanged');
  // And a type the profile does not have adds nothing
  assert.equal(addStep(g, 'nothing', PROFILE), null);
});

test('REQ-GA-058: a removed step takes every connection that ends at it, one entry each before the step', () => {
  // Example: remove b (e1 a->b, e2 b->c) -> remove_connection e1, remove_connection e2, remove_step b; a and c stay.
  // Given the graph
  // When step b is removed
  const { graph: after, entries } = removeStep(graph(), 'b');
  // Then b, e1 and e2 are gone, and the entries name them in this order with what they held
  assert.deepEqual(after.nodes.map((n) => n.id), ['a', 'c']);
  assert.deepEqual(after.edges, []);
  assert.deepEqual(entries, [
    { op: 'remove_connection', target: 'e1', before: { from: 'a', to: 'b', data: {} }, after: null, reason: null },
    { op: 'remove_connection', target: 'e2', before: { from: 'b', to: 'c', data: { role: 'order' } }, after: null, reason: null },
    { op: 'remove_step', target: 'b', before: { type: 'transform', toolbox_id: 't' }, after: null, reason: null },
  ]);
});

test('REQ-GA-058: a removed connection leaves both its steps', () => {
  // Example: remove e2 -> steps a, b, c; connections e1; one entry remove_connection e2.
  // Given the graph
  // When connection e2 is removed
  const { graph: after, entries } = removeConnection(graph(), 'e2');
  // Then all steps stay and one entry is made
  assert.deepEqual([after.nodes.length, after.edges.map((e) => e.id)], [3, ['e1']]);
  assert.deepEqual(entries.map((e) => [e.op, e.target]), [['remove_connection', 'e2']]);
  // And an ID that is not there removes nothing
  assert.equal(removeConnection(graph(), 'e9'), null);
  assert.equal(removeStep(graph(), 'x'), null);
});

test('REQ-GA-059, REQ-GA-060: an added connection gets a free ID and only the fields that are filled', () => {
  // Example: a -> c with role order and name "" -> e3 {from: a, to: c, data: {role: order}}; entry add_connection with after {from, to, data}.
  // Given the graph with connections e1 and e2
  // When a connection a -> c is added with role order and an empty name
  const { graph: after, entries, id } = addConnection(graph(), 'a', 'c', { role: 'order', as: '' });
  // Then it is e3 with role order only
  assert.equal(id, 'e3');
  assert.deepEqual(after.edges.at(-1), { id: 'e3', from: 'a', to: 'c', data: { role: 'order' } });
  assert.deepEqual(entries, [{ op: 'add_connection', target: 'e3', before: null, after: { from: 'a', to: 'c', data: { role: 'order' } }, reason: null }]);
});

test('REQ-GA-061: changed content of a step or connection is one change entry; the same content is none', () => {
  // Example: a value 1 -> 2 gives change_step a {before value 1, after value 2}; e1 data {} -> {role: order} gives change_connection e1.
  // Given the graph
  // When a's content and e1's data are changed, and b's content set to what it holds
  const step = changeData(graph(), 'step', 'a', { type: 'data', value: 2 });
  const edge = changeData(graph(), 'connection', 'e1', { role: 'order' });
  // Then each gives one entry with before and after, and the unchanged content none
  assert.deepEqual(step.entries, [{ op: 'change_step', target: 'a', before: { type: 'data', value: 1 }, after: { type: 'data', value: 2 }, reason: null }]);
  assert.deepEqual(edge.entries, [{ op: 'change_connection', target: 'e1', before: { from: 'a', to: 'b', data: {} },
    after: { from: 'a', to: 'b', data: { role: 'order' } }, reason: null }]);
  assert.deepEqual(edge.graph.edges[0].data, { role: 'order' });
  assert.equal(changeData(graph(), 'step', 'b', { type: 'transform', toolbox_id: 't' }), null);
});

test('REQ-GA-060: a field shows its value as text and takes typed text back at its path', () => {
  // Example: json value 1 -> "1"; typed "\"y\"" -> "y"; "{" -> not JSON; number "2" -> 2, "x" -> refused; text and choice as typed; "" removes the key.
  // Given fields of each input
  const json = { name: 'value', input: 'json' };
  const number = { name: 'stop.max', input: 'number' };
  const text = { name: 'as', input: 'text' };
  // When values are shown and typed
  // Then each comes back as its input says, at its path, the content handed in unchanged
  const data = { type: 'data', value: 1, stop: { max: 3 } };
  assert.deepEqual([fieldText(json, data), fieldText(number, data), fieldText(text, data)], ['1', '3', '']);
  assert.deepEqual(fieldValue(json, data, '"y"'), { data: { type: 'data', value: 'y', stop: { max: 3 } } });
  assert.ok(fieldValue(json, data, '{').error.includes('not JSON'));
  assert.deepEqual(fieldValue(number, data, '2').data.stop, { max: 2 });
  assert.ok(fieldValue(number, data, 'x').error);
  assert.deepEqual(fieldValue(text, {}, 'feeds'), { data: { as: 'feeds' } });
  assert.deepEqual(fieldValue(json, data, ''), { data: { type: 'data', stop: { max: 3 } } });
  assert.equal(data.value, 1);
});
