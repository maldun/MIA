// Unit tests of graph_app/change-list.js (G-V4.REPLAY T-01, REQ-GA-091 to 096): a record of route 7 in, the words of its head and entries out.
// Run with: node --test tests/js/graph-change-list.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { entryText, reasonText, recordHead, recordKindWords, entriesInOrder } from '../../graph_app/change-list.js';

test('a changed step names only the fields that differ, as field: before → after', () => {
  // Example: toolbox_id x.one -> x.two, type unchanged -> 'changed step a: toolbox_id: "x.one" → "x.two"'
  // Given a change_step entry whose type stays and whose toolbox_id changes
  const entry = { op: 'change_step', target: 'a', before: { type: 'transform', toolbox_id: 'x.one' }, after: { type: 'transform', toolbox_id: 'x.two' } };
  // When its words are made, Then only toolbox_id is named
  assert.equal(entryText(entry), 'changed step a: toolbox_id: "x.one" → "x.two"');
});

test('a changed step lists several differing fields, a field that appears or goes shows (nothing)', () => {
  // Example: value 1 -> 2, note added -> 'changed step a: note: (nothing) → "n"; value: 1 → 2'
  // Given a change_step entry with one changed and one added field
  const entry = { op: 'change_step', target: 'a', before: { type: 'data', value: 1 }, after: { type: 'data', value: 2, note: 'n' } };
  // When its words are made, Then both fields are named in the order of their names
  assert.equal(entryText(entry), 'changed step a: note: (nothing) → "n"; value: 1 → 2');
});

test('an added step shows its value after, a removed step its value before and the connections it took', () => {
  // Example: 'added step var.note (data): value: "n"'; 'removed step var.tmp (data): value: "t"; with 2 connections'
  // Given an add_step and a remove_step entry that took two connections
  const added = { op: 'add_step', target: 'var.note', before: null, after: { type: 'data', value: 'n' } };
  const removed = { op: 'remove_step', target: 'var.tmp', before: { type: 'data', value: 't' }, after: null,
    connections: [{ id: 'e7', from: 'a', to: 'var.tmp' }, { id: 'e8', from: 'var.tmp', to: 'b' }] };
  // When their words are made, Then each names its type and value, the removed one also its two connections
  assert.equal(entryText(added), 'added step var.note (data): value: "n"');
  assert.equal(entryText(removed), 'removed step var.tmp (data): value: "t"; with 2 connections');
});

test('connections name their ends; a changed connection names what differs', () => {
  // Example: 'removed connection e1: a → b'; 'added connection e3: a → c'; 'changed connection e1: a → b became a → c; role: "x" → "y"'
  // Given a removed, an added and a changed connection
  const removed = { op: 'remove_connection', target: 'e1', before: { from: 'a', to: 'b', data: {} }, after: null };
  const added = { op: 'add_connection', target: 'e3', before: null, after: { from: 'a', to: 'c', data: {} } };
  const changed = { op: 'change_connection', target: 'e1', before: { from: 'a', to: 'b', data: { role: 'x' } }, after: { from: 'a', to: 'c', data: { role: 'y' } } };
  // When their words are made, Then each names its ends and a change names both ends and the field
  assert.equal(entryText(removed), 'removed connection e1: a → b');
  assert.equal(entryText(added), 'added connection e3: a → c');
  assert.equal(entryText(changed), 'changed connection e1: a → b became a → c; role: "x" → "y"');
});

test('a header change names its field, a restore its version', () => {
  // Example: 'changed the description: "old" → "new"'; 'changed the categories: null → ["claim"]'; 'restored the content of version 1'
  // Given two change_header entries and a restore entry
  const description = { op: 'change_header', target: 'description', before: 'old', after: 'new' };
  const categories = { op: 'change_header', target: 'categories', before: null, after: ['claim'] };
  const restore = { op: 'restore', target: 1, before: null, after: null };
  // When their words are made, Then each names its field or version
  assert.equal(entryText(description), 'changed the description: "old" → "new"');
  assert.equal(entryText(categories), 'changed the categories: null → ["claim"]');
  assert.equal(entryText(restore), 'restored the content of version 1');
});

test('a reason is shown as it is, an empty or blank one as "no reason given"', () => {
  // Example: 'fix the tool' -> 'fix the tool'; null, '', '   ' -> 'no reason given'
  // Given entries with a reason, none and blank ones; When their reasons are read, Then
  assert.equal(reasonText({ reason: 'fix the tool' }), 'fix the tool');
  for (const reason of [null, undefined, '', '   ']) assert.equal(reasonText({ reason }), 'no reason given');
});

test('the head names account, time and start version; the kind words only when the record is not an editor record', () => {
  // Example: editor v5 from 4 -> 'version 5 · kept by owner · T · from version 4', no words; derived/restore/before_the_record -> their words
  // Given records of the four kinds
  const editor = { version: 5, kind: 'editor', from_version: 4, author: 'owner', time: 'T', entries: [] };
  const derived = { ...editor, kind: 'derived' };
  const restore = { ...editor, kind: 'restore', entries: [{ n: 1, op: 'restore', target: 1 }] };
  const before = { version: 4, kind: 'before_the_record', author: 'anna', time: 'S', entries: [] };
  // When the heads and words are made, Then
  assert.equal(recordHead(editor), 'version 5 · kept by owner · T · from version 4');
  assert.equal(recordHead(before), 'version 4 · kept by anna · S');
  assert.deepEqual([editor, derived, restore, before].map(recordKindWords), [null,
    'the entries were worked out from the difference of the two versions', 'restores version 1', 'kept before the record of changes existed']);
});

test('the entries come in the order of their n, whatever order route 7 gave', () => {
  // Example: n 3, 1, 2 -> 1, 2, 3
  // Given a record whose entries came as 3, 1, 2; When they are ordered, Then 1, 2, 3, and the record is unchanged
  const record = { entries: [{ n: 3 }, { n: 1 }, { n: 2 }] };
  assert.deepEqual(entriesInOrder(record).map((e) => e.n), [1, 2, 3]);
  assert.deepEqual(record.entries.map((e) => e.n), [3, 1, 2]);
});
