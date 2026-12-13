// The words of the read-only state of G-V4.EDITPLUS T-06 (REQ-GA-154, 155, 157, 159). Run: node --test tests/js/store-note-live.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { LIVE_AWAY_SENTENCE, triedAgain, keptLine, liveReachable } from '../../graph_app/store-note.js';
import { copyRefusal } from '../../graph_app/editor.js';

test('REQ-GA-154: the read-only sentence, word for word', () => {
  assert.equal(LIVE_AWAY_SENTENCE, "Changing is not possible now: the live store does not answer. What you see is MIA's copy.");
});

test('REQ-GA-159: the try is named with its time, two digits each', () => {
  // Example: 12:00:05 -> "Tried again at 12:00:05: the live store still does not answer."; 3:04:09 -> "03:04:09"
  assert.equal(triedAgain(new Date(2026, 10, 29, 12, 0, 5)), 'Tried again at 12:00:05: the live store still does not answer.');
  assert.equal(triedAgain(new Date(2026, 10, 29, 3, 4, 9)), 'Tried again at 03:04:09: the live store still does not answer.');
});

test('REQ-GA-157: only a copy "behind" is said, with the version', () => {
  // Example: {version: 5, copy: "behind"} -> the sentence; "current" or no key -> null
  assert.equal(keptLine({ version: 5, copy: 'behind' }), "Kept in the live store as version 5; MIA's copy gets it at the next sync.");
  assert.equal(keptLine({ version: 5, copy: 'current' }), null);
  assert.equal(keptLine({ version: 5 }), null);
});

test('REQ-GA-153: only an explicit false is away (a v2 answer without the key is reachable)', () => {
  assert.equal(liveReachable({ live_reachable: false }), false);
  assert.equal(liveReachable({ live_reachable: true }), true);
  assert.equal(liveReachable({ reachable: true }), true);
});

test('REQ-GA-155: a copy refused for the store says the sentence of the band', () => {
  assert.ok(copyRefusal('plan.b', { status: 503, code: 'store_unreachable', detail: {} }).startsWith(LIVE_AWAY_SENTENCE));
});
