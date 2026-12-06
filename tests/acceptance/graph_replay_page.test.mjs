// Page checks of the replay part (G-V4.REPLAY, level page, stage 1): TC-GA-076 to 078, 080 to 094, 096, 099, 102 to 104 of
// specs/mia/goals/G-V4.REPLAY/test-spec.md, under TR-REPLAY-001 (exact values), 002 (the sequences), 003 and 008 (the faults and their wrapper),
// 007 (the page on the IF-104 v3 JS mock) and 014. The real page modules (graph_app/viewer.js, editor.js, replay.js, playback.js) run on the fake
// DOM over the unchanged v3 JS mock, only through its routes; the checks read the hooks of page-interface-note.md, visible text, the controller's
// state() and what the page hands to the drawing, never pixels or colours (TR-VIEW-005). Graph states are compared by the mock's `canonical`.
// Run with: node --test tests/acceptance/graph_replay_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { canonical } from '../helpers/mocks/if_104_v3_graph_api.mjs';
import { mockGet, fieldValue } from '../helpers/graph_view_page.mjs';
import { answerConfirm } from '../helpers/graph_edit_page.mjs';
import { withFaults, F4_MESSAGE } from '../helpers/replay_faults.mjs';
import {
  OWNER, MULTI, replayMock, keepSequence, readVersion, seeded, openedAt, settle, part, hook, enabled, press, choose, options, line, listed,
  entryOf, highlighted, holdsParts, saysIdentical, marks, drawnIds, idsOf,
} from '../helpers/replay_page.mjs';

const W = (t) => ({ type: 'transform', toolbox_id: t });
/** version 4 of cp2.multi (TR-REPLAY-002): var.in -> step.write (t4) -> var.out, e1, e2, "a small workflow" */
const V4 = () => seeded(4);
/** the states of sequence A, computed by hand from version 4 (TR-REPLAY-002): after entry 1 the tool is t5, after 2 e2 is gone, after 3 the
 *  description is "a checked workflow" (checked once against apply_change, specs/mia/amendments/A-250-note.md) */
function stateA(after) {
  const g = V4();
  if (after >= 1) g.nodes.find((n) => n.id === 'step.write').data = W('t5');
  if (after >= 2) g.edges = g.edges.filter((e) => e.id !== 'e2');
  if (after >= 3) g.description = 'a checked workflow';
  return g;
}
const same = (a, b) => canonical(a) === canonical(b);
/** the controller's state (page-interface-note.md section 2); fails naming it when createReplay returned no state() */
function state(replay) {
  assert.equal(typeof replay?.state, 'function', 'the replay controller has no state() (page-interface-note.md section 2)');
  return replay.state();
}
const missing = (text, parts) => assert.deepEqual(holdsParts(text, parts), [], `the line ${JSON.stringify(text)} lacks named parts`);

// ---- group CL: the change list

test('TC-GA-076 REQ-GA-091 REQ-GA-092: the entries of the shown version, under one line with who, when and from which version', async () => {
  // Example: version 5 of sequence A -> [data-record-head=5] "... owner ... <time of version 5> ... from version 4", entries 5.1, 5.2, 5.3;
  // version 4 (before the record) -> no entry. With F5 (entries answered 3, 1, 2) the list is still 5.1, 5.2, 5.3.
  for (const fault of [null, 'F5']) {
    // Given sequence A kept by owner on the JS mock (with F5: route 7 answering version 5's entries in the order 3, 1, 2), the history open
    const mock = await replayMock();
    await keepSequence(mock, 'A');
    const faults = fault ? withFaults(mock, [fault]) : null;
    const { root, viewer } = await openedAt(mock);
    // When the owner shows version 5
    await viewer.showVersion(5);
    await settle();
    // Then the replay part lists entries 1, 2, 3 in this order, under one line for version 5
    assert.deepEqual(listed(root), [['recordHead', '5'], ['entry', '5.1'], ['entry', '5.2'], ['entry', '5.3']], fault ?? 'no fault');
    // And that line names owner, version 5's time as the status bar writes it and "from version 4"
    const time = (await mockGet(mock, `${MULTI}/versions`)).find((v) => v.version === 5).time;
    missing(hook(root, '[data-record-head="5"]').textContent, [OWNER, time, 'from version 4']);
    // When the owner shows version 4, kept before the record existed
    await viewer.showVersion(4);
    await settle();
    // Then no entry is listed
    assert.equal(listed(root).filter(([k]) => k === 'entry').length, 0);
    if (faults) assert.ok(faults.fired.F5 >= 1, 'F5 never fired (TR-REPLAY-008)');
  }
});

test('TC-GA-077 REQ-GA-093 REQ-GA-094: what each change did and why', async () => {
  // Example: 5.1 `changed step step.write: toolbox_id: "t4" → "t5"` with `fix the tool`; 5.2 `removed connection e2: step.write → var.out`
  // and 5.3 `changed the description: "a small workflow" → "a checked workflow"`, each with `no reason given` (5.3's reason "   " is kept as none).
  // Given sequence A, version 5 shown
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root } = await openedAt(mock, 5);
  // When the list is read
  const entries = ['5.1', '5.2', '5.3'].map((id) => entryOf(root, id));
  // Then each entry reads its operation in words, its target and the values before and after, and its reason or "no reason given"
  assert.deepEqual(entries.map(({ text, reason }) => [text, reason]), [
    ['changed step step.write: toolbox_id: "t4" → "t5"', 'fix the tool'],
    ['removed connection e2: step.write → var.out', 'no reason given'],
    ['changed the description: "a small workflow" → "a checked workflow"', 'no reason given'],
  ]);
});

test('TC-GA-078 REQ-GA-095: how a version came about, in words', async () => {
  // Example: sequence K: v5 derived -> "the entries were worked out from the difference of the two versions"; v6 -> "restores version 1";
  // v4 -> "kept before the record of changes existed"; v7 (editor) -> no [data-record-kind].
  // Given sequence K: version 5 a derived save, 6 a restore of version 1, 7 an editor list of one change
  const mock = await replayMock();
  await keepSequence(mock, 'K');
  const { root, viewer } = await openedAt(mock);
  const kindOf = async (version) => {
    await viewer.showVersion(version);
    await settle();
    return hook(root, `[data-record-head="${version}"]`).querySelector('[data-record-kind]')?.textContent ?? null;
  };
  // When the owner shows versions 4, 5, 6 and 7 one after the other
  const words = [];
  for (const version of [4, 5, 6, 7]) words.push(await kindOf(version));
  // Then 4, 5 and 6 carry the words of their kind of record, whole; 7, kept through the editor, carries none
  assert.deepEqual(words, ['kept before the record of changes existed', 'the entries were worked out from the difference of the two versions',
    'restores version 1', null]);
});

// ---- group PB: playback, step by step

test('TC-GA-080 REQ-GA-097 REQ-GA-098: a playback starts at the start version and steps both ways', async () => {
  // Example: From 4, To 5, Start -> graph = version 4, line "3 steps ... version 5"; Forward x3 -> stateA(1), stateA(2), stateA(3); Back -> stateA(2).
  // Given sequence A; From 4 and To 5 chosen
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root, replay, drawing } = await openedAt(mock, 5);
  await choose(root, 4, 5);
  // When the owner starts
  await press(root, '#replay-start');
  // Then the played graph is version 4's content and the line says 3 steps lead to version 5
  assert.ok(same(state(replay).graph, V4()), 'the start is not version 4');
  assert.deepEqual(drawnIds(drawing), idsOf(V4()));
  missing(line(root), ['3', 'version 5']);
  // When the owner steps forward three times, Then after each the played graph is the graph after that entry
  for (const after of [1, 2, 3]) {
    await press(root, '#replay-forward');
    assert.ok(same(state(replay).graph, stateA(after)), `not the graph after entry ${after}`);
    // the connection e2 removed by entry 2 stays drawn (marked removed) until the next step (REQ-GA-100, D-702)
    assert.deepEqual(drawnIds(drawing), idsOf(stateA(after === 2 ? 1 : after)), `drawing after entry ${after}`);
  }
  // When the owner steps back once, Then it is the graph after entry 2 again
  await press(root, '#replay-back');
  assert.ok(same(state(replay).graph, stateA(2)), 'Back did not give the graph after entry 2');
});

test('TC-GA-081 REQ-GA-099: no step beyond the ends', async () => {
  // Example: Start -> Back disabled, Forward enabled; three Forwards -> Forward disabled, Back enabled.
  // Given sequence A; From 4 and To 5
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root } = await openedAt(mock, 5);
  await choose(root, 4, 5);
  // When the owner starts
  await press(root, '#replay-start');
  // Then Back is disabled and Forward enabled
  assert.deepEqual([enabled(root, '#replay-back'), enabled(root, '#replay-forward')], [false, true]);
  // When the owner steps forward to the end
  await press(root, '#replay-forward', 3);
  // Then Forward is disabled and Back enabled, both still in the replay part
  assert.deepEqual([enabled(root, '#replay-back'), enabled(root, '#replay-forward')], [true, false]);
  assert.ok(part(root).contains(hook(root, '#replay-back')) && part(root).contains(hook(root, '#replay-forward')));
});

test('TC-GA-082 REQ-GA-100: the changed part is marked, a removed one stays drawn for one step', async () => {
  // Example: sequence E: after 1 [step var.note added]; after 2 [connection e1 changed]; after 3 [step var.note removed] (still drawn);
  // after 4 var.note not drawn, [step step.write changed]. Each mark's word is in its label, as in the comparison.
  // Given sequence E; From 4, To 5, started
  const mock = await replayMock();
  await keepSequence(mock, 'E');
  const { root, drawing } = await openedAt(mock, 5);
  await choose(root, 4, 5);
  await press(root, '#replay-start');
  const expected = [[['step', 'var.note', 'added']], [['connection', 'e1', 'changed']], [['step', 'var.note', 'removed']], [['step', 'step.write', 'changed']]];
  for (const [i, want] of expected.entries()) {
    // When the owner steps forward
    await press(root, '#replay-forward');
    // Then exactly that step or connection carries the mark of the change, its word in its label
    const got = marks(drawing);
    assert.deepEqual(got.map(([kind, id, word]) => [kind, id, word]), want, `after entry ${i + 1}`);
    for (const [, id, word, label] of got) assert.ok(String(label ?? '').includes(word), `${id}'s label lacks "${word}"`);
  }
  // And after the fourth entry var.note is no longer drawn
  assert.ok(!drawing.last().data.nodes.some((n) => n.id === 'var.note'), 'var.note still drawn one step after its removal');
});

test('TC-GA-083 REQ-GA-101: a change of the description is named in the line', async () => {
  // Example: sequence A, third entry -> the line names description, "a small workflow" and "a checked workflow"; no mark.
  // Given sequence A; From 4 and To 5, started
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root, drawing } = await openedAt(mock, 5);
  await choose(root, 4, 5);
  await press(root, '#replay-start');
  // When the owner steps to the third entry
  await press(root, '#replay-forward', 3);
  // Then the line names the description with its value before and after
  missing(line(root), ['description', 'a small workflow', 'a checked workflow']);
  // And no step or connection carries a mark
  assert.deepEqual(marks(drawing), []);
});

test('TC-GA-084 REQ-GA-102: End goes to the last step and stays in the playback; another version leaves it', async () => {
  // Example: version 5 shown, play 4 -> 5 to step 2, End -> mode playback, step 3 of 3, graph = version 5, Forward and End disabled, Back enabled;
  // Back -> step 2 (End enabled); Start -> step 0; Forward x2, Compare -> End disabled, version 3 chosen -> version 3 (mode record, no mark).
  // Given sequence A; version 5 shown
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root, replay, viewer, drawing } = await openedAt(mock, 5);
  const v5 = (await readVersion(mock, 5)).graph;
  const v3 = (await readVersion(mock, 3)).graph;
  // When the owner plays 4 to 5 up to step 2 and presses End
  await choose(root, 4, 5);
  await press(root, '#replay-start');
  await press(root, '#replay-forward', 2);
  await press(root, '#replay-end');
  // Then the playback is still running at its last step, the played graph and the picture are version 5's, Forward is off and Back on
  assert.deepEqual([state(replay).mode, state(replay).step, state(replay).steps.length], ['playback', 3, 3]);
  assert.ok(same(state(replay).graph, v5), 'the last step is not version 5');
  assert.deepEqual(drawnIds(drawing), idsOf(v5));
  assert.deepEqual([enabled(root, '#replay-back'), enabled(root, '#replay-forward')], [true, false]);
  // And End is disabled at the last step, like Forward (D-848)
  assert.equal(enabled(root, '#replay-end'), false, 'End offered at the last step');
  // When the owner steps back once
  await press(root, '#replay-back');
  // Then the playback is at step 2 and End is offered again
  assert.deepEqual([state(replay).mode, state(replay).step], ['playback', 2]);
  assert.equal(enabled(root, '#replay-end'), true, 'End not offered in a playback before its last step');
  // When the owner starts again
  await press(root, '#replay-start');
  // Then it begins at step 0
  assert.deepEqual([state(replay).mode, state(replay).step], ['playback', 0]);
  // When the owner steps forward twice
  await press(root, '#replay-forward', 2);
  // And compares
  await press(root, '#replay-compare');
  // Then End is disabled in the comparison
  assert.deepEqual([state(replay).mode, enabled(root, '#replay-end')], ['comparison', false]);
  // When the owner shows version 3 in the history
  await viewer.showVersion(3);
  await settle();
  // Then the picture is version 3, with no mark, and no playback is running
  assert.deepEqual(drawnIds(drawing), idsOf(v3));
  assert.deepEqual(marks(drawing), []);
  assert.equal(state(replay).mode, 'record');
});

// ---- group SJ: span and jumps

test('TC-GA-085 REQ-GA-103: choosing a span', async () => {
  // Example: sequence B, version 5 shown -> From 4, To 5; To offers 5, 6, 7; From offers 1 to 4; version 1 shown -> From = To = 1, Start disabled.
  // Given sequence B (versions 5, 6, 7 after the four seeded ones); version 5 shown
  const mock = await replayMock();
  await keepSequence(mock, 'B');
  const { root, viewer } = await openedAt(mock, 5);
  // When the owner looks at From and To
  // Then From 4 and To 5 are chosen; To offers only versions later than From, From only versions earlier than To
  assert.deepEqual([hook(root, 'select[data-replay-from]').value, hook(root, 'select[data-replay-to]').value].map(String), ['4', '5']);
  assert.deepEqual(options(root, 'select[data-replay-to]'), [5, 6, 7]);
  assert.deepEqual(options(root, 'select[data-replay-from]'), [1, 2, 3, 4]);
  // When the owner shows version 1
  await viewer.showVersion(1);
  await settle();
  // Then From and To are both 1 and Start is disabled
  assert.deepEqual([hook(root, 'select[data-replay-from]').value, hook(root, 'select[data-replay-to]').value].map(String), ['1', '1']);
  assert.equal(enabled(root, '#replay-start'), false);
});

test('TC-GA-086 REQ-GA-104 REQ-GA-105: the records of a span chained, each version named', async () => {
  // Example: sequence B, 4 -> 7: steps 5.1, 5.2, 6.1, 7.1, 7.2, 7.3; lines after steps 2, 3, 6 name versions 5, 6, 7; list: head 5, 5.1, 5.2, head 6, ...
  // Given sequence B (2, 1 and 3 editor entries); From 4, To 7, started
  const mock = await replayMock();
  await keepSequence(mock, 'B');
  const { root, replay } = await openedAt(mock, 7);
  await choose(root, 4, 7);
  await press(root, '#replay-start');
  // Then the span has 6 steps, the entries of version 5, then 6, then 7, each in its order
  assert.deepEqual(state(replay).steps.map((s) => `${s.kind} ${s.version}.${s.n}`),
    ['entry 5.1', 'entry 5.2', 'entry 6.1', 'entry 7.1', 'entry 7.2', 'entry 7.3']);
  // When the owner steps forward to the end, Then after steps 2, 3 and 6 the line names versions 5, 6 and 7
  const named = {};
  for (let step = 1; step <= 6; step += 1) {
    await press(root, '#replay-forward');
    named[step] = line(root);
  }
  missing(named[2], ['version 5']);
  missing(named[3], ['version 6']);
  missing(named[6], ['version 7']);
  // And the list shows three version lines, each above its entries
  assert.deepEqual(listed(root), [['recordHead', '5'], ['entry', '5.1'], ['entry', '5.2'], ['recordHead', '6'], ['entry', '6.1'],
    ['recordHead', '7'], ['entry', '7.1'], ['entry', '7.2'], ['entry', '7.3']]);
});

test('TC-GA-087 REQ-GA-106: a version before the record and a restore are named jumps', async () => {
  // Example: sequence C, 1 -> 6: jumps to 2, 3, 4 ("before the record"), entries 5.1 to 5.3, jump to 6 naming versions 6 and 1; each jump = that version.
  // Given sequence C (versions 1 to 4 before the record, 5 sequence A's entries, 6 a restore of version 1); From 1, To 6
  const mock = await replayMock();
  await keepSequence(mock, 'C');
  const { root, replay } = await openedAt(mock, 6);
  await choose(root, 1, 6);
  await press(root, '#replay-start');
  // Then the span has 7 steps: three jumps, the three entries of version 5, one jump to version 6
  assert.deepEqual(state(replay).steps.map((s) => (s.kind === 'jump' ? `jump ${s.version} ${s.jump}` : `entry ${s.version}.${s.n}`)),
    ['jump 2 before_the_record', 'jump 3 before_the_record', 'jump 4 before_the_record', 'entry 5.1', 'entry 5.2', 'entry 5.3', 'jump 6 restore']);
  // When the owner steps through them, Then after each jump the played graph is that kept version and the line names the jump
  for (let step = 1; step <= 7; step += 1) {
    await press(root, '#replay-forward');
    const at = state(replay).steps[step - 1];
    if (at.kind !== 'jump') continue;
    assert.ok(same(state(replay).graph, (await readVersion(mock, at.version)).graph), `after the jump to version ${at.version}`);
    missing(line(root), at.version === 6 ? ['version 6', 'version 1'] : [`version ${at.version}`, 'before the record']);
  }
});

test('TC-GA-088 REQ-GA-107: a jump is one step, both ways', async () => {
  // Example: sequence C, 5 -> 6: 1 step; Forward -> version 6 (= version 1's content); Back -> version 5; Back disabled at the start, Forward at the end.
  // Given sequence C; From 5, To 6
  const mock = await replayMock();
  await keepSequence(mock, 'C');
  const { root, replay } = await openedAt(mock, 6);
  await choose(root, 5, 6);
  // When the owner starts, steps forward and back
  await press(root, '#replay-start');
  assert.equal(state(replay).steps.length, 1);
  assert.equal(enabled(root, '#replay-back'), false);
  await press(root, '#replay-forward');
  // Then forward shows version 6, the content of version 1, and Forward is disabled
  assert.ok(same(state(replay).graph, (await readVersion(mock, 1)).graph), 'Forward did not give version 6 (= version 1)');
  assert.equal(enabled(root, '#replay-forward'), false);
  // And back shows version 5 again
  await press(root, '#replay-back');
  assert.ok(same(state(replay).graph, (await readVersion(mock, 5)).graph), 'Back did not give version 5');
});

// ---- group BC: the check against the kept versions

test('TC-GA-089 REQ-GA-108: an entry is applied only where it fits', async () => {
  // Example: version 4: change_step z (missing), add_step var.in (exists), change_step var.in from {"type":"data","value":"stale"},
  // change_header categories (no header field of a workflow graph) -> each throws; version 4 unchanged after each.
  // Given the playback module and version 4 of cp2.multi
  let applyEntry;
  try {
    ({ applyEntry } = await import('../../graph_app/playback.js'));
  } catch (err) {
    assert.fail(`graph_app/playback.js with applyEntry is not written yet (page-interface-note.md section 1): ${err.message}`);
  }
  assert.equal(typeof applyEntry, 'function', 'graph_app/playback.js exports no applyEntry (page-interface-note.md section 1)');
  const v4 = V4();
  const entries = [
    { n: 1, op: 'change_step', target: 'z', before: { type: 'data' }, after: { type: 'data', value: 1 }, reason: null },
    { n: 2, op: 'add_step', target: 'var.in', before: null, after: { type: 'data' }, reason: null },
    { n: 3, op: 'change_step', target: 'var.in', before: { type: 'data', value: 'stale' }, after: { type: 'data', value: 'z' }, reason: null },
    { n: 4, op: 'change_header', target: 'categories', before: null, after: ['claim'], reason: null },
  ];
  for (const entry of entries) {
    // When it is given an entry that does not fit
    // Then it refuses it and the graph stays as it was
    assert.throws(() => applyEntry(v4, entry), undefined, `${entry.op} ${entry.target} was applied`);
    assert.deepEqual(v4, V4(), `${entry.op} ${entry.target} changed the graph it was given`);
  }
});

test('TC-GA-090 REQ-GA-109: a change that does not fit is named and the span goes on', async () => {
  // Example: sequence B with F1 (6.2 change_step var.in from a stale before): steps 5.1, 5.2, 6.1, jump 6 (mismatch: version 6, entry 2,
  // change_step, var.in), 7.1 to 7.3; version 7 reached identical; one jump at version 6.
  // Given sequence B with fault F1 on version 6's record; From 4, To 7
  const mock = await replayMock();
  await keepSequence(mock, 'B');
  const faults = withFaults(mock, ['F1']);
  const { root, replay } = await openedAt(mock, 7);
  await choose(root, 4, 7);
  // When the owner plays 4 to 7
  await press(root, '#replay-start');
  const steps = state(replay).steps;
  // Then step 3 applies version 6's entry 1 and step 4 is a jump to version 6, named as a mismatch
  assert.deepEqual(steps.map((s) => (s.kind === 'jump' ? `jump ${s.version} ${s.jump}` : `entry ${s.version}.${s.n}`)),
    ['entry 5.1', 'entry 5.2', 'entry 6.1', 'jump 6 mismatch', 'entry 7.1', 'entry 7.2', 'entry 7.3']);
  await press(root, '#replay-forward', 4);
  missing(line(root), ['version 6', 'entry 2', 'change_step', 'var.in']);
  assert.ok(same(state(replay).graph, (await readVersion(mock, 6)).graph), 'the jump did not give version 6');
  // And the three entries of version 7 follow and version 7 is reached identical
  await press(root, '#replay-forward', 3);
  assert.ok(saysIdentical(line(root)), `the end is not said identical: ${line(root)}`);
  missing(line(root), ['version 7']);
  // And version 6 gets no second jump
  assert.equal(steps.filter((s) => s.kind === 'jump' && s.version === 6).length, 1);
  assert.ok(faults.fired.F1 >= 1, 'F1 never fired (TR-REPLAY-008)');
});

test('TC-GA-091 REQ-GA-110 REQ-GA-111: each version checked, a differing one named and the span goes on', async () => {
  // Example: sequence B, 4 -> 7: versions 5, 6, 7 said identical; with F2 (version 6's record without entries): step 3 a jump to version 6
  // named "not identical", then 7.1 to 7.3, version 7 identical.
  // Given sequence B; From 4, To 7
  const mock = await replayMock();
  await keepSequence(mock, 'B');
  const { root } = await openedAt(mock, 7);
  await choose(root, 4, 7);
  await press(root, '#replay-start');
  // When the owner plays to the end, Then at versions 5, 6 and 7 the line says identical
  const lines = [];
  for (let step = 1; step <= 6; step += 1) {
    await press(root, '#replay-forward');
    lines.push(line(root));
  }
  for (const [step, version] of [[2, 5], [3, 6], [6, 7]]) {
    assert.ok(saysIdentical(lines[step - 1]), `version ${version} not said identical: ${lines[step - 1]}`);
    missing(lines[step - 1], [`version ${version}`]);
  }
  // Given the same with F2: version 6's record answered with no entries, though version 6 changed the description
  const faulty = await replayMock();
  await keepSequence(faulty, 'B');
  const faults = withFaults(faulty, ['F2']);
  const second = await openedAt(faulty, 7);
  await choose(second.root, 4, 7);
  await press(second.root, '#replay-start');
  // Then version 6 is said not identical and the next step is a jump to version 6 as kept, named as differing
  assert.deepEqual(state(second.replay).steps.map((s) => (s.kind === 'jump' ? `jump ${s.version} ${s.jump}` : `entry ${s.version}.${s.n}`)),
    ['entry 5.1', 'entry 5.2', 'jump 6 differs', 'entry 7.1', 'entry 7.2', 'entry 7.3']);
  await press(second.root, '#replay-forward', 3);
  missing(line(second.root), ['version 6', 'not identical']);
  assert.ok(same(state(second.replay).graph, (await readVersion(faulty, 6)).graph), 'the jump did not give version 6');
  // And version 7 is reached identical after its entries
  await press(second.root, '#replay-forward', 3);
  assert.ok(saysIdentical(line(second.root)), `version 7 not said identical: ${line(second.root)}`);
  assert.ok(faults.fired.F2 >= 1, 'F2 never fired (TR-REPLAY-008)');
});

test('TC-GA-092 REQ-GA-112: a route that fails is said', async () => {
  // Example: F3 (route 7 -> 500 internal): [data-replay-error] "... not loaded ... internal", Forward disabled, picture unchanged;
  // F4 (route 4 ?version=6 without an answer): Start -> "... not loaded ... NetworkError ...", Forward disabled, picture unchanged.
  for (const [fault, reason] of [['F3', 'internal'], ['F4', F4_MESSAGE]]) {
    // Given sequence B and the fault; a fresh page with version 7 shown
    const mock = await replayMock();
    await keepSequence(mock, 'B');
    const faults = withFaults(mock, [fault]);
    const { root, drawing } = await openedAt(mock, 7);
    const shows = drawing.shows.length;
    const before = drawing.last().data;
    // When the owner shows the record and starts the span 4 to 7
    await choose(root, 4, 7);
    await press(root, '#replay-start');
    // Then the replay part says the record was not loaded and why
    const said = hook(root, '[data-replay-error]').textContent;
    assert.ok(said.includes('not loaded') && said.includes(reason), `${fault}: ${JSON.stringify(said)}`);
    // And Forward is disabled and the picture is the one shown before
    assert.equal(enabled(root, '#replay-forward'), false, fault);
    assert.equal(drawing.shows.length, shows, `${fault}: the picture was drawn again`);
    assert.deepEqual(drawing.last().data, before);
    assert.ok(faults.fired[fault] >= 1, `${fault} never fired (TR-REPLAY-008)`);
  }
});

// ---- group CM: the comparison

/** sequence D kept, versions 3 and 6 compared */
async function compared(name = 'D') {
  const mock = await replayMock();
  await keepSequence(mock, name);
  const page = await openedAt(mock, 6);
  await choose(page.root, 3, 6);
  await press(page.root, '#replay-compare');
  return page;
}

test('TC-GA-093 REQ-GA-113 REQ-GA-114: the comparison lists the net difference with old and new content', async () => {
  // Example: sequence D, 3 vs 6: "removed connection e2: step.write → var.out"; "added step var.note" with its type data;
  // "changed step step.write: toolbox_id: "t3" → "t5""; "changed the description: "a small workflow" → "a compared workflow""; no var.tmp.
  // Given sequence D (var.tmp added in version 5 and gone in 6)
  // When the owner compares 3 and 6
  const { root } = await compared('D');
  // Then four lines in the order of derive, each with its old and new content
  const lines = hook(root, '[data-replay-list]').querySelectorAll('[data-difference]').map((el) => el.querySelector('[data-entry-text]')?.textContent ?? el.textContent);
  assert.equal(lines.length, 4, JSON.stringify(lines));
  assert.equal(lines[0], 'removed connection e2: step.write → var.out');
  missing(lines[1], ['added step var.note', 'data']);
  assert.equal(lines[2], 'changed step step.write: toolbox_id: "t3" → "t5"');
  assert.equal(lines[3], 'changed the description: "a small workflow" → "a compared workflow"');
  // And var.tmp is not listed
  assert.ok(!lines.some((l) => l.includes('var.tmp')), 'var.tmp listed');
});

test('TC-GA-094 REQ-GA-115 REQ-GA-116: both versions in one picture, three marks with words', async () => {
  // Example: picture = version 6's steps (var.in, step.write, var.out, var.note) and connections (e1) plus e2;
  // marks: var.note added, e2 removed, step.write changed; nothing else.
  // Given sequence D; 3 and 6 compared
  const { drawing, mock } = await compared('D');
  const v6 = (await readVersion(mock, 6)).graph;
  // Then the picture holds every step and connection of version 6 and the removed e2
  assert.deepEqual(drawnIds(drawing), { nodes: idsOf(v6).nodes, edges: [...idsOf(v6).edges, 'e2'].sort() });
  // And var.note carries "added", e2 "removed", step.write "changed", each word in its label, and nothing else a mark
  const got = marks(drawing);
  assert.deepEqual(got.map(([kind, id, word]) => [kind, id, word]).sort(),
    [['connection', 'e2', 'removed'], ['step', 'step.write', 'changed'], ['step', 'var.note', 'added']]);
  for (const [, id, word, label] of got) assert.ok(String(label ?? '').includes(word), `${id}'s label lacks "${word}"`);
});

test('TC-GA-096 REQ-GA-117: two identical versions do not differ', async () => {
  // Example: sequence C, 1 vs 6 (6 restores 1) -> "Version 1 and version 6 do not differ."; no line; no mark.
  // Given sequence C
  const mock = await replayMock();
  await keepSequence(mock, 'C');
  const { root, drawing } = await openedAt(mock, 6);
  // When the owner compares 1 and 6
  await choose(root, 1, 6);
  await press(root, '#replay-compare');
  // Then the replay part says so, the list is empty and nothing is marked
  assert.equal(line(root), 'Version 1 and version 6 do not differ.');
  assert.equal(hook(root, '[data-replay-list]').querySelectorAll('[data-difference]').length, 0);
  assert.deepEqual(marks(drawing), []);
});

// ---- group LY: the left column

test('TC-GA-099 REQ-GA-120: the left column follows the picture', async () => {
  // Example: sequence A, 4 -> 5, Forward, step.write selected -> toolbox ID t5; Back -> t4; sequence E at step 3 with var.note selected,
  // Forward -> "Nothing selected." and no field.
  // Given sequence A; From 4, To 5; started and stepped once; step.write selected
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root, viewer } = await openedAt(mock, 5);
  await choose(root, 4, 5);
  await press(root, '#replay-start');
  await press(root, '#replay-forward');
  await viewer.selectStep('step.write');
  await settle();
  // Then the left column shows the tool after the change
  assert.equal(fieldValue(root, 'toolbox_id'), 't5');
  // When the owner steps back, Then it shows the tool before
  await press(root, '#replay-back');
  assert.equal(fieldValue(root, 'toolbox_id'), 't4');
  // Given sequence E at step 3 (var.note drawn, marked removed) with var.note selected
  const other = await replayMock();
  await keepSequence(other, 'E');
  const e = await openedAt(other, 5);
  await choose(e.root, 4, 5);
  await press(e.root, '#replay-start');
  await press(e.root, '#replay-forward', 3);
  await e.viewer.selectStep('var.note');
  await settle();
  assert.match(e.root.querySelector('[data-area=left-column]').textContent, /var\.note/);
  // When the owner steps forward and var.note is gone
  await press(e.root, '#replay-forward');
  // Then the column says nothing is selected
  assert.ok(e.root.querySelector('[data-area=left-column]').querySelectorAll('p').some((p) => p.textContent === 'Nothing selected.'), 'no "Nothing selected."');
  assert.equal(e.root.querySelectorAll('[data-area=left-column] [data-field]').length, 0);
});

// ---- group RO: nothing alters the record

const CONTROLS = ['#replay-start', '#replay-back', '#replay-forward', '#replay-end', '#replay-compare'];
const CHOICES = ['data-replay-from', 'data-replay-to'];

test('TC-GA-102 REQ-GA-125: no control alters a change', async () => {
  // Example: in each state [data-replay] holds the buttons #replay-start, -back, -forward, -end, -compare and the selects From and To, nothing else;
  // no input, textarea, link or [contenteditable] in the list.
  // Given sequence A
  const mock = await replayMock();
  await keepSequence(mock, 'A');
  const { root } = await openedAt(mock, 5);
  const states = {};
  // When the replay part is read with a record shown, a playback at step 2 and a comparison shown
  const read = (name) => {
    const p = part(root);
    states[name] = {
      buttons: p.querySelectorAll('button').map((b) => `#${b.id}`).sort(),
      selects: p.querySelectorAll('select').map((s) => CHOICES.find((c) => s.getAttribute(c) !== null) ?? 'other').sort(),
      editable: p.querySelectorAll('input,textarea,a,[contenteditable]').length,
    };
  };
  read('record');
  await choose(root, 4, 5);
  await press(root, '#replay-start');
  await press(root, '#replay-forward', 2);
  read('playback');
  await press(root, '#replay-end');
  await press(root, '#replay-compare');
  read('comparison');
  // Then in each state its only controls are Start, Back, Forward, End, Compare, From and To, and nothing in it can be edited
  for (const [name, got] of Object.entries(states)) {
    assert.deepEqual(got, { buttons: [...CONTROLS].sort(), selects: [...CHOICES].sort(), editable: 0 }, name);
  }
});

test('TC-GA-103 REQ-GA-126: the replay part only reads', async () => {
  // Example: sequence C, requests cleared after opening; records shown, 1 -> 6 forward to the end and back, End, Compare 1 and 6 ->
  // every request a GET of route 4 (/graphs/cp2.multi[?version=]), 5 (/versions), 6 (/arrangement) or 7 (/changes).
  // Given sequence C; the mock's list of requests emptied after the graph is open
  const mock = await replayMock();
  await keepSequence(mock, 'C');
  const { root, viewer } = await openedAt(mock);
  mock.requests.length = 0;
  // When the owner shows the records, plays 1 to 6 to the end and back to the start, ends and compares 1 and 6
  for (const v of [5, 6]) await viewer.showVersion(v);
  await settle();
  await choose(root, 1, 6);
  await press(root, '#replay-start');
  await press(root, '#replay-forward', 7);
  await press(root, '#replay-back', 7);
  await press(root, '#replay-end');
  await choose(root, 1, 6);
  await press(root, '#replay-compare');
  // Then every request is a read of the graph, its versions, its arrangement or its record
  assert.ok(mock.requests.length > 0, 'no request at all');
  const others = mock.requests.filter((r) => r.method !== 'GET' || !/^\/api\/v2\/graphs\/cp2\.multi(\/(versions|arrangement|changes))?$/.test(r.path));
  assert.deepEqual(others, []);
});

test('TC-GA-104 REQ-GA-127: no playback while editing', async () => {
  // Example: version 4 current, Edit -> #replay-start and #replay-compare disabled; one change, Discard (Yes) -> both enabled.
  // Given cp2.multi at version 4 on the JS mock, the owner, From 3 and To 4 chosen
  const mock = await replayMock();
  const { root, editor } = await openedAt(mock, 4);
  await choose(root, 3, 4);
  assert.deepEqual([enabled(root, '#replay-start'), enabled(root, '#replay-compare')], [true, true], 'not offered before Edit');
  // When the owner chooses Edit and makes one change
  await editor.edit();
  await editor.removeConnection('e2');
  await settle();
  // Then Start and Compare are disabled
  assert.deepEqual([enabled(root, '#replay-start'), enabled(root, '#replay-compare')], [false, false]);
  // When the owner discards (Yes)
  const left = editor.discard();
  await settle();
  await answerConfirm(root, true);
  await left;
  await settle();
  // Then both are enabled again
  assert.deepEqual([enabled(root, '#replay-start'), enabled(root, '#replay-compare')], [true, true]);
});
