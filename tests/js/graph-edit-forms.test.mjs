// The forms of the editor from a profile (graph_app/edit-model.js, G-V4.EDIT T-05): the checks of a typed value, the need_one_of group, the
// other-fields text and the options of a choice. The profile here is made up, so nothing of a real kind is assumed (HR-001).
// Run: node --test tests/js/graph-edit-forms.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { fieldValue, groupProblem, otherFields, withOtherFields, choiceOptions, changeData } from '../../graph_app/edit-model.js';

const NAME = { name: 'name', label: 'name', input: 'text', required: true, message: 'A box needs a name.' };
const PLAIN = { name: 'tag', label: 'tag', input: 'text', required: true };
const COUNT = { name: 'limit.count', label: 'count', input: 'number', above: 0, whole: true };
const SPAN = { name: 'limit.span', label: 'span', input: 'number', above: 0 };
const BAG = { name: 'bag', label: 'bag', input: 'json', object: true };
const BOX = { type: 'box', fields: [NAME, COUNT, SPAN, BAG], need_one_of: [{ fields: ['limit.count', 'limit.span'], message: 'A box needs a limit.' }] };

test('REQ-GA-074: a typed value that does not fit its field is refused with the reason, the message when the profile gives one', () => {
  // Example: name "" -> "A box needs a name."; tag "" -> names "needed"; count -1 -> "above 0"; count 1.5 -> "whole"; span 0.5 taken;
  // bag [1] -> "object"; bag {"a":1} taken.
  // Given the content of a box
  const data = { type: 'box', name: 'b', limit: { count: 2 } };
  // When values are typed
  // Then the ones that do not fit are refused with their reason and the others taken
  assert.equal(fieldValue(NAME, data, '').error, 'A box needs a name.');
  assert.ok(fieldValue(PLAIN, data, ' ').error.includes('needed'));
  assert.ok(fieldValue(COUNT, data, '-1').error.includes('above 0'));
  assert.ok(fieldValue(COUNT, data, '1.5').error.includes('whole'));
  assert.ok(fieldValue(COUNT, data, '1e309').error);
  assert.deepEqual(fieldValue(SPAN, data, '0.5').data.limit, { count: 2, span: 0.5 });
  assert.ok(fieldValue(BAG, data, '[1]').error.includes('object'));
  assert.deepEqual(fieldValue(BAG, data, '{"a":1}').data.bag, { a: 1 });
});

test('REQ-GA-074: a content without any field of a need_one_of group is refused with the group\'s message, only for a field of that group', () => {
  // Example: both limits gone after count was cleared -> "A box needs a limit."; span left -> none; name typed -> not asked.
  // Given the type box and contents with and without a limit
  const none = { type: 'box', name: 'b', limit: {} };
  const some = { type: 'box', name: 'b', limit: { span: 1 } };
  // When the group is asked after a field was typed
  // Then only a content without any of the group's fields, after a field of the group, is refused
  assert.equal(groupProblem(BOX, none, 'limit.count'), 'A box needs a limit.');
  assert.equal(groupProblem(BOX, some, 'limit.count'), null);
  assert.equal(groupProblem(BOX, none, 'name'), null);
  assert.equal(groupProblem({ type: 'x', fields: [] }, none, 'limit.count'), null);
});

test('REQ-GA-073: the keys no field names are the other fields; typed back, they are merged with the form\'s fields', () => {
  // Example: {type, name, limit: {count: 2}, note} -> other {type, note}; typed {type, note: y} -> {type, name, limit: {count: 2}, note: y};
  // typed {type: other} -> type changed, form fields kept; "{" -> "not JSON"; "[1]" -> "object".
  // Given a box with a key no field names
  const data = { type: 'box', name: 'b', limit: { count: 2, extra: true }, note: 'x' };
  // When its other fields are shown and typed back
  // Then the named paths are left out (a nested key no field names stays) and typed text replaces only the other fields
  assert.deepEqual(otherFields(BOX.fields, data), { type: 'box', limit: { extra: true }, note: 'x' });
  assert.deepEqual(otherFields(BOX.fields, { type: 'box', limit: { count: 2 } }), { type: 'box' });
  assert.deepEqual(withOtherFields(BOX.fields, data, '{"type": "box", "note": "y"}').data, { type: 'box', name: 'b', limit: { count: 2 }, note: 'y' });
  assert.equal(withOtherFields(BOX.fields, data, '{"type": "crate", "limit": {"extra": true}, "note": "x"}').data.type, 'crate');
  assert.ok(withOtherFields(BOX.fields, data, '{"note":').error.includes('not JSON'));
  assert.ok(withOtherFields(BOX.fields, data, '[1]').error.includes('object'));
  assert.equal(data.note, 'x');
});

test('REQ-GA-075: a choice offers its fixed options, or the entries of its list that match every key of its filter, with trust and lifecycle', () => {
  // Example: options ['', 'a'] -> '', a; list "shelf" filter {big: true} over p (big), q (small) -> '', "p (sure, new)"; stored "gone" kept.
  // Given a fixed choice, a choice from a list, and the list's answer
  const fixed = { name: 'c', input: 'choice', options: ['', 'a'] };
  const listed = { name: 'id', input: 'choice', list: 'shelf', filter: { big: true } };
  const lists = { shelf: [{ id: 'p', trust: 'sure', lifecycle: 'new', big: true }, { id: 'q', trust: 'sure', lifecycle: 'old', big: false }] };
  // When the options are asked with a stored value
  // Then the matching ones come in order, and a stored value outside them stays choosable
  assert.deepEqual(choiceOptions(fixed, lists, 'a'), [{ value: '', text: '' }, { value: 'a', text: 'a' }]);
  assert.deepEqual(choiceOptions(listed, lists, ''), [{ value: '', text: '' }, { value: 'p', text: 'p (sure, new)' }]);
  assert.deepEqual(choiceOptions(listed, lists, 'gone').map((o) => o.value), ['', 'p', 'gone']);
  assert.deepEqual(choiceOptions(listed, {}, '').map((o) => o.value), ['']);
});

test('REQ-GA-073: the same content with its keys in another order is no change', () => {
  // Example: {a: 1, b: {c: 2}} set to {b: {c: 2}, a: 1} -> null.
  // Given a graph with one step
  const graph = { description: null, nodes: [{ id: 's', data: { type: 'box', b: { c: 2, d: 3 }, a: 1 } }], edges: [] };
  // When its content is set to the same keys in another order
  // Then nothing changes
  assert.equal(changeData(graph, 'step', 's', { a: 1, b: { d: 3, c: 2 }, type: 'box' }), null);
});
