// Node checks of G-V4.EDITPLUS's page (stage 1): TC-GA-140 to 151 and 153 to 162, 164 of specs/mia/goals/G-V4.EDITPLUS/test-spec.md, under
// TR-EDITPLUS-001, 002, 003, 006 (amendment A-270). The real page modules (graph_app/viewer.js, editor.js, api.js, drawing.js) run on the fake
// DOM over the IF-104 v3 JS mock, through its routes and EDITPLUS's answer helper (tests/helpers/editplus_page.mjs) only; the checks read DOM
// text, attributes, requests and what the page hands to the drawing (TC-GA-162: the drawing options and the hexagon's strokes), never pixels.
// The hooks are those of specs/mia/goals/G-V4.EDITPLUS/page-interface-note.md; until the page has them, each check fails naming the first
// hook or behaviour it misses. Accounts: anna is the owner (`owner` of the requirements), ben the second account (`guest`).
// TC-GA-145 needs G-V4.REPLAY's replay part and is skipped with its reason until then (TR-EDITPLUS-010).
// Run with: node --test tests/acceptance/graph_editplus_page.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { NO_PROFILE } from '../helpers/mocks/if_104_v3_graph_api.mjs';
import { fixtureVersions, mockGet, textOf, fieldValue, HOSTILE } from '../helpers/graph_view_page.mjs';
import { seededV3Mock, editorPageWith, answerConfirm, setField, settle } from '../helpers/graph_edit_page.mjs';
import {
  GOLDEN, LIVE_AWAY, LIVE_AWAY_SENTENCE, withDemoOne, answers, fakeClock, SAVE, COPY_FORM, COPY_TARGET, COPY_NAME, COPY_BUTTON, COPY_MESSAGE,
  LIVE_NOTICE, TRY_AGAIN, present, usable, need, bandLines, bandText, targets,
} from '../helpers/editplus_page.mjs';

const MULTI = '/api/v2/graphs/cp2.multi';
const STORE = '/api/v2/store';
const STORED_STEPS = ['var.in', 'step.write', 'var.out'];
const NEAR = 1;      // px: route 11 rounds to whole numbers (REQ-API-044), a place read from the drawing may differ by that (TR-EDITPLUS-001)

/** requests that change something: neither a GET, nor a check, nor the mock's login */
const writes = (mock) => mock.requests.filter((r) => r.method !== 'GET' && r.path !== '/api/login' && !r.path.endsWith('/check'));
const pairs = (requests) => requests.map((r) => [r.method, r.path]);
/** the edit-state word of the status bar (REQ-GA-017 changed); exactly one is expected */
const statesIn = (root) => ['editing', 'editable', 'read-only'].filter((w) => textOf(root, '[data-area=status-bar]').includes(w));
/** a place within NEAR px of another */
const near = (got, want, what) => assert.ok(got && Math.abs(got.x - want.x) <= NEAR && Math.abs(got.y - want.y) <= NEAR, `${what}: ${JSON.stringify(got)} vs ${JSON.stringify(want)}`);
/** clicks the element of `selector` (it must be there) and lets the page handle it */
async function press(root, selector) {
  need(root, selector).click();
  await settle();
}

/** the page with `open` opened from a mock seeded with `ids`, as `login` (true: anna, the owner; 'ben': the second account); `setup(mock)` runs
 *  before the page reads anything */
async function opened(ids, open, setup = () => {}, login = true) {
  const mock = await seededV3Mock(ids, { login });
  setup(mock);
  const page = await editorPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open(open);
  await settle();
  return page;
}

// ---- group AR: the arrangement saved

test('TC-GA-140 REQ-GA-140: "Save arrangement" for the owner on the current version, while editing and on a kind the editor cannot change; none for another account', async () => {
  // Example: anna on cp2.multi v4 -> [data-area=actions-row] #arrangement-save "Save arrangement"; after Edit still; on demo.one too;
  // ben on cp2.multi v4 -> no such button.
  // Given the golden graphs and demo.one (kind demo, no profile) on the mock; the owner on cp2.multi version 4
  const { root, viewer, editor } = await opened(GOLDEN, 'cp2.multi', withDemoOne);
  // Then the actions row offers "Save arrangement"
  const offeredOn = (what) => {
    assert.equal(need(root, SAVE).textContent.trim(), 'Save arrangement', what);
    assert.equal(usable(root, SAVE), true, `not offered ${what}`);
  };
  offeredOn('on cp2.multi version 4');
  // When the owner chooses Edit
  await editor.edit();
  // Then it is still offered
  offeredOn('while editing');
  // When the owner discards (nothing changed, so nothing asks) and opens demo.one, whose kind the editor cannot change
  await editor.discard();
  await viewer.open('demo.one');
  await settle();
  // Then it is offered there too (route 11 stays open for such a graph, D-611 (3))
  offeredOn('on demo.one');
  // When the second account ben shows cp2.multi version 4
  const other = await opened(GOLDEN, 'cp2.multi', () => {}, 'ben');
  // Then there is no such button
  assert.equal(present(other.root, SAVE), false, 'Save arrangement offered to another account');
});

test('TC-GA-141 REQ-GA-141: one press sends the places of all drawn steps in one route 11 request; no version is written', async () => {
  // Example: var.in dragged to (120, -40) -> exactly one PUT /api/v2/graphs/cp2.multi/arrangement, positions {var.in: (120, -40), step.write and
  // var.out at their drawn places}; versions 1 to 4 before and after.
  // Given cp2.multi version 4 as the owner, var.in dragged to (120, -40), the other two where the solver put them
  const { root, mock, drawing } = await opened(['cp2.multi'], 'cp2.multi');
  drawing.drag('var.in', 120, -40);
  const drawn = structuredClone(drawing.places);
  const versionsBefore = (await mockGet(mock, `${MULTI}/versions`)).map((v) => v.version).sort();
  mock.requests.length = 0;
  // When the owner presses "Save arrangement"
  await press(root, SAVE);
  // Then exactly one arrangement request was sent, and nothing else that changes anything
  const sent = mock.requests.filter((r) => r.method === 'PUT' && r.path === `${MULTI}/arrangement`);
  assert.equal(sent.length, 1);
  assert.deepEqual(writes(mock), sent);
  // And it holds the places of exactly the three drawn steps: var.in where it was dropped, the solver's places for the other two
  const { positions } = sent[0].body;
  assert.deepEqual(Object.keys(positions).sort(), ['step.write', 'var.in', 'var.out']);
  assert.deepEqual(positions['var.in'], { x: 120, y: -40 });
  for (const id of ['step.write', 'var.out']) near(positions[id], drawn[id], id);
  // And the version list is the same before and after
  assert.deepEqual((await mockGet(mock, `${MULTI}/versions`)).map((v) => v.version).sort(), versionsBefore);
});

test('TC-GA-142 REQ-GA-142: the save is said in one band line with the number of places', async () => {
  // Example: route 11 answered {"version": 1, "saved": 3} -> the band holds exactly "Arrangement saved: 3 places.".
  // Given as TC-GA-141; route 11 answers that 3 places were saved
  const { root, mock, drawing } = await opened(['cp2.multi'], 'cp2.multi');
  drawing.drag('var.in', 120, -40);
  const saved = answers(mock).on('PUT', `${MULTI}/arrangement`, { status: 200, body: { version: 1, saved: 3 } });
  // When the owner presses "Save arrangement"
  await press(root, SAVE);
  // Then the band holds exactly one line, the save with its number of places
  assert.equal(saved.given, 1, 'the changed answer of route 11 was not given');
  assert.deepEqual(bandLines(root), ['Arrangement saved: 3 places.']);
});

test('TC-GA-143 REQ-GA-143: a successful Keep is followed by one route 11 request with every drawn place; a refused Keep by none', async () => {
  // Example: Edit, data step added and dropped at (300, 80), Keep -> PUT cp2.multi (version 5), then exactly one PUT .../arrangement with the new
  // step at (300, 80) and var.in, step.write, var.out at their drawn places; a Keep refused 409 conflict -> no arrangement request.
  // Given Edit on cp2.multi version 4; one data step added and placed at (300, 80)
  const { root, mock, editor, drawing } = await opened(['cp2.multi'], 'cp2.multi');
  await editor.edit();
  const added = await editor.addStep('data');
  drawing.drag(added, 300, 80);
  // When the owner keeps
  await editor.keep();
  await settle();
  // Then route 9 answered version 5 and exactly one route 11 request followed it, none before it
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 5'), textOf(root, '[data-area=status-bar]'));
  const changes = pairs(writes(mock));
  assert.deepEqual(changes, [['PUT', MULTI], ['PUT', `${MULTI}/arrangement`]]);
  // And it holds the new step at (300, 80) and the three stored steps at their drawn places
  const { positions } = writes(mock)[1].body;
  assert.deepEqual(Object.keys(positions).sort(), [...STORED_STEPS, added].sort());
  near(positions[added], { x: 300, y: 80 }, added);
  for (const id of STORED_STEPS) near(positions[id], drawing.places[id], id);
  // When, in a second page, the owner keeps after another account kept version 5 meanwhile (the mock answers 409 conflict, as TC-GA-059)
  const other = await opened(['cp2.multi'], 'cp2.multi');
  await other.editor.edit();
  await other.editor.addStep('data');
  other.mock.seed({ ...structuredClone(fixtureVersions().filter((v) => v.graph.id === 'cp2.multi').at(-1).graph), description: 'kept meanwhile' }, 'ben');
  await other.editor.keep();
  await settle();
  // Then the refused Keep is followed by no arrangement request
  assert.deepEqual(pairs(writes(other.mock)), [['PUT', MULTI]]);
});

test('TC-GA-144 REQ-GA-144: no "Save arrangement" on an earlier version; back on the current version it is offered', async () => {
  // Example: history of cp2.multi, version 2 shown -> no #arrangement-save; version 4 shown -> offered.
  // Given cp2.multi as the owner, the history open
  const { root, viewer } = await opened(['cp2.multi'], 'cp2.multi');
  assert.equal(usable(root, SAVE), true, 'not offered on the current version to start with');
  await viewer.openHistory();
  // When the owner shows version 2
  await viewer.showVersion(2);
  // Then there is no "Save arrangement"
  assert.equal(present(root, SAVE), false, 'offered on version 2 of 4');
  // When the owner shows version 4 again
  await viewer.showVersion(4);
  // Then it is offered again
  assert.equal(usable(root, SAVE), true, 'not offered again on version 4');
});

test('TC-GA-145 REQ-GA-145: no "Save arrangement" during a playback or a comparison', { skip: "needs G-V4.REPLAY's replay part (D-693)" }, () => {
  // Written by whichever of G-V4.EDITPLUS and G-V4.REPLAY merges second into goal/v4, outside the implementing session (TR-EDITPLUS-010).
});

// ---- group CP: the copy form

test('TC-GA-146 REQ-GA-146: the copy form for a selected step on a stored version, for the owner, outside an editing session', async () => {
  // Example: step.write selected on version 4 and on version 2 -> [data-copy-form] in the left column; after Edit none; for ben none.
  // Given cp2.multi as the owner
  const { root, viewer, editor } = await opened(GOLDEN, 'cp2.multi');
  // When the owner selects step.write on version 4
  await viewer.selectStep('step.write');
  // Then the left column holds the copy form
  assert.equal(present(root, COPY_FORM), true, 'no copy form on version 4');
  // When the owner selects it on version 2
  await viewer.openHistory();
  await viewer.showVersion(2);
  await viewer.selectStep('step.write');
  // Then the form is offered there too
  assert.equal(present(root, COPY_FORM), true, 'no copy form on version 2');
  // When the owner shows version 4, chooses Edit and selects step.write
  await viewer.showVersion(4);
  await editor.edit();
  await viewer.selectStep('step.write');
  // Then there is no copy form
  assert.equal(present(root, COPY_FORM), false, 'copy form offered while editing');
  // And the second account never gets it
  const other = await opened(GOLDEN, 'cp2.multi', () => {}, 'ben');
  await other.viewer.selectStep('step.write');
  assert.equal(present(other.root, COPY_FORM), false, 'copy form offered to another account');
});

test('TC-GA-147 REQ-GA-147: the targets are the other graphs of the same, editable kind; a step of a kind the editor cannot change has none', async () => {
  // Example: step.write of cp2.multi -> targets exactly plan.b, sample.broken, sample.code (not cp2.multi, ctx.one, odd.plan, demo.one);
  // n1 of demo.one -> no target, #copy-step inactive.
  // Given the golden store with ctx.one (context), odd.plan (kind plan, unknown) and demo.one (kind demo, no profile)
  const { root, viewer } = await opened(GOLDEN, 'cp2.multi', withDemoOne);
  // When the owner opens the copy form for step.write of cp2.multi
  await viewer.selectStep('step.write');
  // Then the targets are exactly the other workflow graphs
  assert.deepEqual(targets(root).sort(), ['plan.b', 'sample.broken', 'sample.code']);
  // When the owner opens the copy form for n1 of demo.one
  await viewer.open('demo.one');
  await settle();
  await viewer.selectStep('n1');
  // Then it lists no target and the copy button is inactive
  assert.deepEqual(targets(root), []);
  assert.equal(usable(root, COPY_BUTTON), false, 'Copy offered without a target');
});

test('TC-GA-148 REQ-GA-148: the step ID is the proposed name; the owner can replace it', async () => {
  // Example: form for step.write -> [data-copy-name] "step.write"; typed "step.copy" -> "step.copy".
  // Given the copy form for step.write of cp2.multi version 4
  const { root, viewer } = await opened(GOLDEN, 'cp2.multi');
  await viewer.selectStep('step.write');
  // Then the name field holds the step's ID
  assert.equal(need(root, COPY_NAME).value, 'step.write');
  // When the owner types step.copy
  await setField(root, COPY_NAME, 'step.copy');
  // Then it holds step.copy
  assert.equal(need(root, COPY_NAME).value, 'step.copy');
});

test('TC-GA-149 REQ-GA-149: Copy sends one route 14 request with the step, the target, the name and the shown version; no target, nothing sent', async () => {
  // Example: no target -> #copy-step inactive, a press sends nothing; target plan.b, name step.write, Copy -> exactly one
  // POST /api/v2/graphs/cp2.multi/copy-step {"step": "step.write", "target": "plan.b", "name": "step.write", "version": 4}.
  // Given the copy form for step.write of cp2.multi version 4, no target chosen
  const { root, mock, viewer } = await opened(GOLDEN, 'cp2.multi');
  await viewer.selectStep('step.write');
  assert.equal(need(root, COPY_TARGET).value ?? '', '', 'a target is chosen before the owner chose one');
  // When the owner presses Copy with no target
  mock.requests.length = 0;
  assert.equal(usable(root, COPY_BUTTON), false, 'Copy offered without a target');
  await press(root, COPY_BUTTON);
  // Then nothing is sent
  assert.deepEqual(writes(mock), []);
  // When the owner chooses plan.b, keeps the name step.write and presses Copy
  await setField(root, COPY_TARGET, 'plan.b');
  await press(root, COPY_BUTTON);
  // Then exactly one copy request is sent with the step, the target, the name and version 4
  const sent = writes(mock);
  assert.deepEqual(pairs(sent), [['POST', `${MULTI}/copy-step`]]);
  assert.deepEqual(sent[0].body, { step: 'step.write', target: 'plan.b', name: 'step.write', version: 4 });
});

test('TC-GA-150 REQ-GA-150: a copy made is said in one band line; the source graph stays shown', async () => {
  // Example: route 14 answered {"graph": "plan.b", "step": "step.write", "version": 3, "changed": true} -> band
  // 'Copied "step.write" into plan.b as "step.write": plan.b is now version 3.'; status bar cp2.multi version 4; drawing cp2.multi's steps.
  // Given as TC-GA-149; route 14 answers that plan.b is now version 3
  const { root, mock, viewer, drawing } = await opened(GOLDEN, 'cp2.multi');
  await viewer.selectStep('step.write');
  const copied = answers(mock).on('POST', `${MULTI}/copy-step`, { status: 200, body: { graph: 'plan.b', step: 'step.write', version: 3, changed: true } });
  // When the owner copies step.write into plan.b
  await setField(root, COPY_TARGET, 'plan.b');
  await press(root, COPY_BUTTON);
  // Then the band reads the copy with its target's new version
  assert.equal(copied.given, 1, 'the changed answer of route 14 was not given');
  assert.deepEqual(bandLines(root), ['Copied "step.write" into plan.b as "step.write": plan.b is now version 3.']);
  // And cp2.multi version 4 is still shown and drawn
  const status = textOf(root, '[data-area=status-bar]');
  assert.ok(status.includes('cp2.multi') && status.includes('version 4'), status);
  assert.deepEqual(drawing.last().data.nodes.map((n) => n.id), STORED_STEPS);
});

test('TC-GA-151 REQ-GA-151: a refused copy is named in the form in words; target and name stay; nothing says a version was written', async () => {
  // Example: 409 name_taken {name: step.write} -> the message names step.write; 422 same_graph -> "the same graph"; 422 kinds_differ -> workflow
  // and context; 422 not_editable (kind demo) -> the reason; each time target plan.b and name step.write stay chosen.
  // Given the copy form for step.write, target plan.b, name step.write
  const { root, mock, viewer } = await opened(GOLDEN, 'cp2.multi');
  await viewer.selectStep('step.write');
  await setField(root, COPY_TARGET, 'plan.b');
  const refusals = [
    [409, { error: 'name_taken', name: 'step.write' }, ['step.write']],
    [422, { error: 'same_graph' }, ['the same graph']],
    [422, { error: 'kinds_differ', from_kind: 'workflow', to_kind: 'context' }, ['workflow', 'context']],
    [422, { error: 'not_editable', kind: 'demo', reason: NO_PROFILE }, [NO_PROFILE]],
  ];
  for (const [status, body, parts] of refusals) {
    // When route 14 refuses the copy
    const refused = answers(mock).on('POST', `${MULTI}/copy-step`, { status, body });
    await press(root, COPY_BUTTON);
    assert.equal(refused.given, 1, `the refusal ${body.error} was not given`);
    // Then the form holds one sentence naming the refusal by its parts
    assert.equal(root.querySelectorAll(COPY_MESSAGE).length, 1, `${body.error}: not one message`);
    const message = textOf(root, COPY_MESSAGE);
    for (const part of parts) assert.ok(message.includes(part), `${body.error}: "${part}" not in "${message}"`);
    // And target and name stay chosen, and no band line says a version was written
    assert.equal(need(root, COPY_TARGET).value, 'plan.b', body.error);
    assert.equal(need(root, COPY_NAME).value, 'step.write', body.error);
    assert.ok(!bandLines(root).some((line) => line.includes('is now version')), `${body.error}: ${bandLines(root)}`);
  }
});

// ---- group RO: read-only while the live store does not answer, and what the page writes

/** a page as the owner on cp2.multi version 4 whose route 2 answers LIVE_AWAY (or the mock's own answer with `away` false), step.write selected */
async function storePage(away) {
  let rule = null;
  const page = await opened(GOLDEN, 'cp2.multi', (mock) => { if (away) rule = answers(mock).on('GET', STORE, { status: 200, body: LIVE_AWAY }, { times: Infinity }); });
  await page.viewer.selectStep('step.write');
  return { ...page, rule };
}

test('TC-GA-153 REQ-GA-153: while the live store does not answer, the graph is drawn and no Edit, Restore, Save arrangement or copy form is offered', async () => {
  // Example: route 2 {"shown": "copy", "reachable": true, "live_reachable": false} -> cp2.multi v4 drawn; #edit-start, button[data-restore],
  // #restore-shown, #arrangement-save, [data-copy-form] not offered; with live_reachable true all four offered.
  // Given cp2.multi version 4 as the owner, step.write selected, route 2 answering that the live store does not answer
  const { root, viewer, drawing, rule } = await storePage(true);
  assert.ok(rule.given >= 1, 'the changed answer of route 2 was not given');
  // Then cp2.multi version 4 is drawn
  assert.deepEqual(drawing.last().data.nodes.map((n) => n.id), STORED_STEPS);
  // And no Edit, no Save arrangement and no copy form are offered
  assert.equal(usable(root, '#edit-start'), false, 'Edit offered');
  assert.equal(usable(root, SAVE), false, 'Save arrangement offered');
  assert.equal(present(root, COPY_FORM), false, 'copy form offered');
  // And no Restore, neither in the history nor for an older version shown
  await viewer.openHistory();
  assert.deepEqual(root.querySelectorAll('button[data-restore]').filter((b) => b.getAttribute('disabled') === null), [], 'Restore in the history');
  await viewer.showVersion(2);
  assert.equal(usable(root, '#restore-shown'), false, 'Restore this version offered');
  // When the same page is shown with the live store answering
  const ok = await storePage(false);
  // Then all four are offered
  assert.equal(usable(ok.root, '#edit-start'), true, 'Edit not offered with the live store answering');
  assert.equal(usable(ok.root, SAVE), true, 'Save arrangement not offered with the live store answering');
  assert.equal(present(ok.root, COPY_FORM), true, 'copy form not offered with the live store answering');
  await ok.viewer.openHistory();
  assert.deepEqual(ok.root.querySelectorAll('button[data-restore]').map((b) => b.dataset.restore), ['3', '2', '1']);
});

test('TC-GA-154 REQ-GA-154: the read-only reason once in the band, followed by "Try again"; gone while the live store answers', async () => {
  // Example: live_reachable false -> [data-status-band] holds "Changing is not possible now: the live store does not answer. What you see is
  // MIA's copy." exactly once, then #store-try-again "Try again"; live_reachable true -> neither.
  // Given as TC-GA-153
  const { root, rule } = await storePage(true);
  assert.ok(rule.given >= 1, 'the changed answer of route 2 was not given');
  // Then the band holds the sentence exactly once
  assert.equal(bandText(root).split(LIVE_AWAY_SENTENCE).length - 1, 1, bandText(root));
  // And the read-only notice holds it, followed by the "Try again" button
  const notice = need(root, LIVE_NOTICE).textContent;
  assert.equal(need(root, TRY_AGAIN).textContent.trim(), 'Try again');
  assert.ok(notice.indexOf(LIVE_AWAY_SENTENCE) >= 0 && notice.indexOf(LIVE_AWAY_SENTENCE) < notice.lastIndexOf('Try again'), notice);
  // When the live store answers
  const ok = await storePage(false);
  // Then neither is there
  assert.ok(!bandText(ok.root).includes(LIVE_AWAY_SENTENCE), bandText(ok.root));
  assert.equal(present(ok.root, TRY_AGAIN), false);
});

/** TC-GA-155's state: Edit on cp2.multi version 4, two changes, Keep answered 503 store_unreachable */
async function refusedKeep() {
  const page = await opened(GOLDEN, 'cp2.multi');
  const { mock, editor, drawing } = page;
  await editor.edit();
  const added = await editor.addStep('data');
  await editor.removeConnection('e2');
  const working = structuredClone(editor.state().working);
  const places = structuredClone(drawing.places);
  const refused = answers(mock).on('PUT', MULTI, { status: 503, body: { error: 'store_unreachable' } });
  const from = mock.requests.length;
  await editor.keep();
  await settle();
  return { ...page, added, working, places, refused, from };
}

test('TC-GA-155 REQ-GA-155: a write refused for the store keeps the working copy and the places; the page becomes read-only with the reason', async () => {
  // Example: Edit, data step added, e2 removed, Keep -> 503 store_unreachable: state().working deep-equal, places unchanged, status bar
  // "read-only", the band holds REQ-GA-154's sentence; after the PUT only GET requests.
  // Given Edit on cp2.multi version 4 with two changes; When the owner keeps and the backend answers 503 store_unreachable
  const { root, mock, editor, drawing, working, places, refused, from } = await refusedKeep();
  assert.equal(refused.given, 1, 'the 503 of route 9 was not given');
  // Then the working copy and the drawn places are exactly as before
  assert.deepEqual(editor.state().working, working);
  assert.deepEqual(drawing.places, places);
  // And the edit state says read-only and the band gives the reason
  assert.deepEqual(statesIn(root), ['read-only']);
  assert.ok(bandText(root).includes(LIVE_AWAY_SENTENCE), bandText(root));
  // And after the refused save no request other than GET was sent
  assert.deepEqual(pairs(mock.requests.slice(from).filter((r) => r.method !== 'GET')), [['PUT', MULTI]]);
});

test('TC-GA-156 REQ-GA-156: "Try again" asks route 2 once and, when the live store answers, gives Keep back with the same working copy', async (t) => {
  // Example: 60 s without a press -> no GET /api/v2/store; one press -> exactly one; live_reachable true -> #edit-keep offered, "editing",
  // no notice; Keep -> PUT with expected_version 4 and the two entries of before.
  // Given the state after TC-GA-155, with a fake clock that runs from before the page opens (A-273: a timer armed at start or at the 503
  // is then a fake timer, and the tick below fires it)
  const clock = fakeClock(t, Date.UTC(2026, 10, 29, 11, 0, 0));
  const { root, mock, editor, added } = await refusedKeep();
  const asked = () => mock.requests.filter((r) => r.method === 'GET' && r.path === STORE).length;
  const start = asked();
  // When 60 s pass without a press
  clock.tick(60_000);
  await settle();
  // Then the page asks nothing
  assert.equal(asked(), start, 'route 2 asked by a timer');
  // When the owner presses "Try again" and route 2 answers live_reachable true (the mock's own answer)
  await press(root, TRY_AGAIN);
  // Then exactly one route 2 request was sent, and Keep is offered, the edit state says editing, the notice is gone
  assert.equal(asked(), start + 1);
  assert.equal(usable(root, '#edit-keep'), true, 'Keep not offered again');
  assert.deepEqual(statesIn(root), ['editing']);
  assert.equal(present(root, LIVE_NOTICE), false, 'the notice stays');
  // When the owner keeps
  await editor.keep();
  await settle();
  // Then the save carries the working copy of before: expected version 4 and the two entries
  const saves = mock.requests.filter((r) => r.method === 'PUT' && r.path === MULTI);
  assert.equal(saves.length, 2);
  assert.equal(saves[1].body.expected_version, 4);
  assert.deepEqual(saves[1].body.changes.map((e) => [e.op, e.target]), [['add_step', added], ['remove_connection', 'e2']]);
});

test('TC-GA-157 REQ-GA-159: the store still away after "Try again": the try and its time named, still read-only, the working copy kept', async (t) => {
  // Example: press at 12:00:05, route 2 live_reachable false -> notice "... MIA's copy." and "Tried again at 12:00:05: the live store still does
  // not answer."; #store-try-again offered; #edit-keep not offered; working copy deep-equal.
  // Given the state after TC-GA-155; the clock at 12:00:05; route 2 answering that the live store still does not answer
  const { root, mock, editor, working } = await refusedKeep();
  fakeClock(t, new Date(2026, 10, 29, 12, 0, 5).getTime());
  const away = answers(mock).on('GET', STORE, { status: 200, body: LIVE_AWAY });
  // When the owner presses "Try again"
  await press(root, TRY_AGAIN);
  // Then the notice names the reason and the try with its time
  assert.equal(away.given, 1, 'the changed answer of route 2 was not given');
  const notice = need(root, LIVE_NOTICE).textContent;
  assert.ok(notice.includes(LIVE_AWAY_SENTENCE), notice);
  assert.ok(notice.includes('Tried again at 12:00:05: the live store still does not answer.'), notice);
  // And "Try again" is still offered, Keep is not, and the working copy is unchanged
  assert.equal(usable(root, TRY_AGAIN), true);
  assert.equal(usable(root, '#edit-keep'), false, 'Keep offered while the live store does not answer');
  assert.deepEqual(editor.state().working, working);
});

test('TC-GA-158 REQ-GA-157: a Keep answered copy "behind" is said in one band line', async () => {
  // Example: route 9 answered {"version": 5, "changed": true, "logged": true, "entries": 1, "copy": "behind"} -> the band reads
  // "Kept in the live store as version 5; MIA's copy gets it at the next sync.".
  // Given Edit on cp2.multi version 4 with one change; route 9 answers version 5 with copy "behind"
  const { root, mock, editor } = await opened(GOLDEN, 'cp2.multi');
  await editor.edit();
  await editor.addStep('data');
  const behind = answers(mock).on('PUT', MULTI, { status: 200, body: { version: 5, changed: true, logged: true, entries: 1, copy: 'behind' } });
  // When the owner keeps
  await editor.keep();
  await settle();
  // Then the band reads that the change is in the live store and reaches MIA's copy at the next sync
  assert.equal(behind.given, 1, 'the changed answer of route 9 was not given');
  assert.deepEqual(bandLines(root), ["Kept in the live store as version 5; MIA's copy gets it at the next sync."]);
});

test('TC-GA-159 REQ-GA-043: only reads and checks until Discard; then the save with its arrangement, the restore, the arrangement save and the copy, in order', async () => {
  // Example: open, drag, history, Edit, ten changes, Undo, Redo, Discard (Yes) -> no write; Edit, one change, Keep -> PUT, PUT arrangement;
  // Restore 2 -> POST restore; "Save arrangement" -> PUT arrangement; Copy step.write into plan.b -> POST copy-step; nothing else.
  // Given cp2.multi as the owner, every request recorded from the start
  const { root, mock, viewer, editor, drawing } = await opened(GOLDEN, 'cp2.multi');
  // When the owner drags a step, looks at the history, edits ten changes, undoes, redoes and discards
  drawing.drag('var.in', 50, 60);
  await viewer.openHistory();
  await editor.edit();
  for (let i = 0; i < 10; i += 1) await editor.addStep('data');
  await editor.undo();
  await editor.redo();
  const left = editor.discard();
  await settle();
  await answerConfirm(root, true);
  await left;
  // Then only reads and checks were sent
  assert.deepEqual(writes(mock), []);
  // When the owner keeps one change, restores version 2, saves the arrangement and copies step.write into plan.b
  await editor.edit();
  await editor.addStep('data');
  await editor.keep();
  await settle();
  await editor.restore(2);
  await settle();
  await press(root, SAVE);
  await viewer.selectStep('step.write');
  await setField(root, COPY_TARGET, 'plan.b');
  await press(root, COPY_BUTTON);
  // Then exactly these writes were sent, in this order, and no other
  assert.deepEqual(pairs(writes(mock)), [['PUT', MULTI], ['PUT', `${MULTI}/arrangement`], ['POST', `${MULTI}/restore`], ['PUT', `${MULTI}/arrangement`],
    ['POST', `${MULTI}/copy-step`]]);
});

// ---- group VF: the viewer fixes of TD-91 to TD-94

test('TC-GA-160 REQ-GA-045: any other failure is named in one band line with its reason; the picture and the places stay', async () => {
  // Example: opening cp2.multi answered 404 not_found, 500, no answer -> "The graph could not be loaded" with not_found / 500 / "MIA does not
  // answer"; "Save arrangement" the same three ways -> "The arrangement could not be saved" ...; var.in stays at (120, -40), nothing redrawn.
  // Given cp2.multi drawn with var.in dragged to (120, -40)
  const { root, mock, viewer, drawing } = await opened(GOLDEN, 'cp2.multi');
  drawing.drag('var.in', 120, -40);
  const shows = drawing.shows.length;
  const failures = [[{ status: 404, body: { error: 'not_found' } }, 'not_found'], [{ status: 500, body: {} }, '500'], [{ noAnswer: true }, 'MIA does not answer']];
  for (const [what, route, method, path, act] of [
    ['The graph could not be loaded', 4, 'GET', MULTI, () => viewer.open('cp2.multi')],
    ['The arrangement could not be saved', 11, 'PUT', `${MULTI}/arrangement`, () => press(root, SAVE)],
  ]) {
    for (const [reply, reason] of failures) {
      // When route `route` fails this way
      const failed = answers(mock).on(method, path, reply);
      await Promise.resolve(act()).catch((err) => assert.fail(`route ${route} (${reason}): the page threw instead of naming the failure: ${err instanceof Error ? err.message : JSON.stringify(err)}`));
      await settle();
      assert.equal(failed.given, 1, `route ${route} (${reason}): the changed answer was not given`);
      // Then one band line names what failed and why
      const lines = bandLines(root);
      assert.equal(lines.length, 1, `route ${route} (${reason}): ${JSON.stringify(lines)}`);
      assert.ok(lines[0].includes(what) && lines[0].includes(reason), `route ${route}: "${lines[0]}" lacks "${what}" or "${reason}"`);
      // And the picture and the places shown before stay
      assert.equal(drawing.shows.length, shows, `route ${route} (${reason}): the picture was drawn again`);
      assert.deepEqual(drawing.places['var.in'], { x: 120, y: -40 });
    }
  }
});

test('TC-GA-161 REQ-GA-021: only the graph chosen last is drawn, whatever order the answers come in', async (t) => {
  // Example: cp2.multi's route 4 answer held 200 ms, plan.b answered at once; choose cp2.multi, then plan.b -> plan.b drawn and named, also after
  // cp2.multi's answer arrives; choosing cp2.multi alone draws its version 4.
  // Given the list with cp2.multi and plan.b; cp2.multi's answer held back 200 ms of a fake clock
  const mock = await seededV3Mock(['cp2.multi', 'plan.b']);
  const page = await editorPageWith({ mock });
  const { root, viewer, drawing } = page;
  await viewer.start();
  const clock = fakeClock(t, Date.UTC(2026, 10, 29, 11, 0, 0));
  const held = answers(mock).on('GET', MULTI, { hold: 200 });
  // When the owner chooses cp2.multi and then plan.b, and cp2.multi's answer arrives last
  const first = viewer.open('cp2.multi');
  await settle();
  await viewer.open('plan.b');
  await settle();
  clock.tick(200);
  await first;
  await settle();
  // Then plan.b is drawn and stays drawn, and the status bar names plan.b
  assert.equal(held.given, 1, 'the held answer of route 4 was not given');
  assert.deepEqual(drawing.last().data.nodes.map((n) => n.id), ['var.b']);
  const status = textOf(root, '[data-area=status-bar]');
  assert.ok(status.includes('plan.b') && !status.includes('cp2.multi'), status);
  // And choosing cp2.multi alone draws its version 4 (TC-GA-017 unchanged)
  await viewer.open('cp2.multi');
  await settle();
  assert.ok(textOf(root, '[data-area=status-bar]').includes('version 4'));
  assert.deepEqual(drawing.last().data.nodes.map((n) => n.id), STORED_STEPS);
});

// the colours the stand-in browser resolves for the tokens (drawing.js reads them through getComputedStyle, as vis-network cannot read CSS)
const COLOUR = { 'var(--danger)': 'rgb(190, 20, 20)', 'var(--text-muted)': 'rgb(100, 100, 100)', 'var(--text)': 'rgb(20, 20, 20)',
  'var(--glass-solid)': 'rgb(250, 250, 250)', 'var(--accent)': 'rgb(0, 80, 200)' };

/** the nodes vis-network gets from the real drawing.js for `picture` (a recording vis stand-in, as tests/js/graph-drawing-scheme.test.mjs) */
async function visNodes(picture) {
  const { visDrawing } = await import('../../graph_app/drawing.js');
  class DataSet {
    constructor(items = []) { this.items = new Map(items.map((i) => [i.id, { ...i }])); }
    update(change) { for (const c of [change].flat()) this.items.set(c.id, { ...this.items.get(c.id), ...c }); }
    get(id) { return id === undefined ? [...this.items.values()] : this.items.get(id); }
  }
  const record = {};
  class Network {
    constructor(container, data) { this.data = data; record.network = this; }
    on() {}
    setOptions() {}
    setData(data) { this.data = data; }
    getPosition(id) { const n = this.data.nodes.get(id); return { x: n.x ?? 0, y: n.y ?? 0 }; }
    getPositions() { return Object.fromEntries(this.data.nodes.get().map((n) => [n.id, { x: n.x ?? 0, y: n.y ?? 0 }])); }
  }
  const before = globalThis.getComputedStyle;
  globalThis.getComputedStyle = (probe) => ({ getPropertyValue: (prop) => (prop === 'color' ? COLOUR[probe.style.value] ?? 'rgb(0, 0, 0)' : 'sans-serif') });
  try {
    const doc = { body: { append() {} }, createElement: () => ({ style: { setProperty(prop, value) { this.value = value; } }, remove() {} }) };
    const drawing = visDrawing({ ownerDocument: doc }, { DataSet, Network }, { setTimeout() {} });
    drawing.show(picture, { physics: false, layout: 'free', edges: 'rounded' });
    return record.network.data.nodes;
  } finally {
    globalThis.getComputedStyle = before;
  }
}

/** the strokes a custom renderer makes: the stroke colour and the line dash in force at each stroke() */
function strokesOf(renderer, label) {
  const strokes = [];
  const ctx = {
    dash: [], save() {}, restore() {}, beginPath() {}, closePath() {}, moveTo() {}, lineTo() {}, fill() {}, fillText() {},
    measureText: (text) => ({ width: 8 * String(text).length }),
    setLineDash(d) { this.dash = [...d]; },
    stroke() { strokes.push({ colour: this.strokeStyle, dash: [...this.dash] }); },
  };
  renderer({ ctx, x: 0, y: 0, state: { selected: false, hover: false }, label }).drawNode();
  return strokes;
}

test('TC-GA-162 REQ-GA-158 REQ-GA-027: an untrusted step has a solid 2 px --danger border, a missing step a dashed --text-muted one; the marks stay', async () => {
  // Example: hostile step of sample.code -> borderDashes false, borderWidth 2, border rgb(190, 20, 20) (--danger); var.gone of sample.broken ->
  // dashes, rgb(100, 100, 100) (--text-muted); an untrusted loop-controlling hexagon stroked solid in --danger; marks untrusted, code on the
  // hostile step only (TC-GA-024).
  // Given sample.code and sample.broken opened, the pictures the page hands to the drawing recorded
  const { viewer, drawing } = await opened(['sample.code', 'sample.broken'], 'sample.code');
  const code = drawing.last().data;
  await viewer.open('sample.broken');
  await settle();
  const broken = drawing.last().data;
  // Then the one-word marks are as before: untrusted and code on the hostile step, none on the trusted steps
  const marks = Object.fromEntries(code.nodes.map((n) => [n.id, n.marks]));
  assert.deepEqual([marks[HOSTILE], marks['step.check'], marks['loop.review']], [['untrusted', 'code'], [], []]);
  // When the real drawing.js hands both pictures to vis-network
  const codeNodes = await visNodes(code);
  const brokenNodes = await visNodes(broken);
  // Then the untrusted step has a solid border, 2 px, in --danger
  const hostile = codeNodes.get(HOSTILE);
  assert.deepEqual([hostile.shapeProperties?.borderDashes, hostile.borderWidth, hostile.color?.border], [false, 2, COLOUR['var(--danger)']]);
  // And the missing step a dashed border in --text-muted
  const gone = brokenNodes.get('var.gone');
  assert.ok(Array.isArray(gone.shapeProperties?.borderDashes) && gone.shapeProperties.borderDashes.length > 0, JSON.stringify(gone.shapeProperties));
  assert.equal(gone.color?.border, COLOUR['var(--text-muted)']);
  // When the hexagon renderer draws an untrusted loop-controlling step
  const label = 'loop.u\nloop-controlling · untrusted';
  const loop = (await visNodes({ nodes: [{ id: 'loop.u', label, shape: 'hexagon', kind: 'loop-controlling', marks: ['untrusted'], missing: false }], edges: [] })).get('loop.u');
  // Then it is stroked solid in --danger
  assert.equal(typeof loop.ctxRenderer, 'function', 'the loop-controlling step has no hexagon renderer');
  assert.deepEqual(strokesOf(loop.ctxRenderer, label), [{ colour: COLOUR['var(--danger)'], dash: [] }]);
});

test('TC-GA-164 REQ-GA-037: every processing step shows trust, lifecycle, reason, changed since trusted and code, also without trust data', async () => {
  // Example: hostile step -> untrusted, none, "it is not in the toolbox", no, yes; step.plain {type: transform, toolbox_id: tool.none} of
  // sample.plain, its route 4 `steps` entry {kind: transform} without trust fields (D-904) -> the same five fields, trust untrusted with a
  // reason, lifecycle none.
  // Given sample.code, and sample.plain: a copy of it with the transform step step.plain whose step data carries no trust field; route 4 of
  // sample.plain answered with step.plain's `steps` entry reduced to its kind (EDITPLUS's answer helper, TR-EDITPLUS-002, 003)
  const sampleCode = structuredClone(fixtureVersions().find((v) => v.graph.id === 'sample.code').graph);
  const plain = { ...structuredClone(sampleCode), id: 'sample.plain', nodes: [...sampleCode.nodes, { id: 'step.plain', data: { type: 'transform', toolbox_id: 'tool.none' } }] };
  let noTrust = null;
  const { root, viewer } = await opened(['sample.code'], 'sample.code', (mock) => {
    mock.seed(plain, 'anna');
    noTrust = answers(mock).on('GET', '/api/v2/graphs/sample.plain', { change: (body) => ({ ...body, steps: { ...body.steps, 'step.plain': { kind: 'transform' } } }) }, { times: Infinity });
  });
  const fields = () => ['trust', 'lifecycle', 'reason', 'changed_since_trusted', 'code'].map((f) => fieldValue(root.querySelector('[data-area=left-column]'), f));
  // When the owner selects the hostile step
  await viewer.selectStep(HOSTILE);
  // Then its five fields are shown in words (as TC-GA-029)
  assert.deepEqual(fields(), ['untrusted', 'none', 'it is not in the toolbox', 'no', 'yes']);
  // When the owner selects step.plain of sample.plain
  await viewer.open('sample.plain');
  await settle();
  await viewer.selectStep('step.plain');
  assert.ok(noTrust.given >= 1, 'the changed answer of route 4 was not given');
  // Then the same five fields are shown: trust untrusted with its reason, a field it lacks as none
  const [trust, lifecycle, reason, changed, code] = fields();
  assert.ok([trust, lifecycle, reason, changed, code].every((v) => v !== null), `a field is missing: ${JSON.stringify(fields())}`);
  assert.equal(trust, 'untrusted');
  assert.ok(reason && reason !== 'none', `no reason: ${reason}`);
  assert.equal(lifecycle, 'none');
  assert.deepEqual([changed, code], ['no', 'no']);
});
