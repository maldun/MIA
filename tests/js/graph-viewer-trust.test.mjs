// The buttons that trust a code step and the code tool, and their handler (G-V4.GRAPHAPI.CODE T-05; REQ-CODE-018, 023, D-742).
// Run: node --test tests/js/graph-viewer-trust.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { installDocument } from './fake-dom.mjs';
import { createViewer } from '../../graph_app/viewer.js';

const GRAPH = { id: 'g1', description: 'd', nodes: [{ id: 'TEXT', data: { type: 'data', value: 'result = 1' } },
  { id: 'C1', data: { type: 'transform', toolbox_id: 'code.python' } }, { id: 'T1', data: { type: 'transform', toolbox_id: 'check.number' } }],
  edges: [{ id: 'e1', from: 'TEXT', to: 'C1', data: { role: 'code' } }] };

/** the page on a small store: what is trusted is kept, `state.version` is the stored version, `fails` maps a call to its error */
function page({ owner = true, tool = 'untrusted', trust = null, changed = false, copy, fails = {} } = {}) {
  const doc = installDocument();
  const root = doc.createElement('div');
  doc.body.append(root);
  const state = { version: 2, tool, trust, changed, calls: [] };
  const act = (name, done) => async (...args) => {
    state.calls.push([name, ...args]);
    if (fails[name]) throw fails[name];
    done();
    return copy ? { copy } : {};
  };
  const api = { me: async () => ({ user: owner ? 'anna' : 'ben', owner }), store: async () => ({ store: 'files', shown: 'live', reachable: true, live_reachable: true }),
    listGraphs: async () => [], readArrangement: async () => ({ positions: {} }),
    versions: async () => [{ version: 1, author: 'anna', time: 't' }, { version: 2, author: 'anna', time: 't' }],
    readGraph: async (id, version) => ({ graph: GRAPH, version: version ?? state.version, current: state.version, author: 'anna', time: 't', problems: [],
      steps: { TEXT: { kind: 'data' }, T1: { kind: 'transform', trust: 'trusted', lifecycle: 'tested', reason: '', code: false, changed_since_trusted: false },
        C1: { kind: 'transform', trust: state.tool, lifecycle: 'tested', reason: '', code: true, changed_since_trusted: state.changed, step_trust: state.trust } } }),
    trustStep: act('trustStep', () => { state.trust = { fingerprint: 'f', by: 'anna', time: 't' }; state.changed = false; }),
    trustTool: act('trustTool', () => { state.tool = 'trusted'; }) };
  const makeDrawing = () => ({ show() {}, setOptions() {}, positions: () => ({}), onDragEnd() {}, onStabilized() {} });
  const viewer = createViewer({ document: doc, root, api, storage: null, makeDrawing });
  const shown = async (step = 'C1') => { await viewer.start(); await viewer.open('g1'); await viewer.selectStep(step); };
  return { root, viewer, state, shown };
}
const names = (root) => root.querySelectorAll('[data-trust-action]').map((b) => b.dataset.trustAction);
const button = (root, name) => root.querySelectorAll('[data-trust-action]').find((b) => b.dataset.trustAction === name);
const bandLine = (root) => root.querySelector('[data-band-line]')?.textContent ?? '';
const settled = () => new Promise((resolve) => setTimeout(resolve, 5));

test('REQ-CODE-018, 023: the owner has both buttons on a code step of an untrusted tool, a second account and a plain step none', async () => {
  // Example: anna on C1 -> trust_step, trust_tool; the tool trusted -> trust_step; anna on T1 and TEXT, ben on C1 -> none
  const owner = page();
  await owner.shown();
  assert.deepEqual(names(owner.root), ['trust_step', 'trust_tool']);
  for (const plain of ['T1', 'TEXT']) {
    await owner.viewer.selectStep(plain);
    assert.deepEqual(names(owner.root), []);
  }
  const trusted = page({ tool: 'trusted' });
  await trusted.shown();
  assert.deepEqual(names(trusted.root), ['trust_step']);
  const second = page({ owner: false });
  await second.shown();
  assert.deepEqual(names(second.root), []);
});

test('REQ-CODE-018: the button says whether the code is new, changed or trusted already', async () => {
  // Example: no trust -> "Trust this code"; changed -> "Trust this changed code"; trusted -> "Trust this code again"
  const texts = [];
  for (const given of [{}, { trust: { by: 'anna' }, changed: true }, { trust: { by: 'anna' } }]) {
    const p = page(given);
    await p.shown();
    texts.push(button(p.root, 'trust_step').textContent);
  }
  assert.deepEqual(texts, ['Trust this code', 'Trust this changed code', 'Trust this code again']);
});

test('REQ-CODE-018: two quick clicks call the route once; the step stays selected with its new state and the band says so', async () => {
  // Example: click, click -> one trustStep(g1, C1); then "Trust this code again", band "The code of step C1 is trusted."
  const { root, state, shown } = page();
  await shown();
  const pressed = button(root, 'trust_step');
  pressed.click();
  pressed.click();
  await settled();
  assert.deepEqual(state.calls, [['trustStep', 'g1', 'C1']]);
  assert.equal(button(root, 'trust_step').textContent, 'Trust this code again');
  assert.equal(bandLine(root), 'The code of step C1 is trusted.');
});

test('REQ-CODE-023: a click on the tool button trusts the code tool once, and the button goes', async () => {
  // Example: click -> one trustTool(code.python), no step trust; only trust_step stays
  const { root, state, shown } = page();
  await shown();
  button(root, 'trust_tool').click();
  await settled();
  assert.deepEqual(state.calls, [['trustTool', 'code.python']]);
  assert.equal(state.trust, null);
  assert.deepEqual(names(root), ['trust_step']);
  assert.equal(bandLine(root), 'The code tool is trusted.');
});

test('REQ-CODE-018: code the owner has not seen is not trusted: a graph changed meanwhile is shown anew, an older version or an edit has no button', async () => {
  // Example: version 3 stored after 2 was opened -> no call, version 3 shown, the band says why; version 1 and a working copy -> no buttons
  const { root, viewer, state, shown } = page();
  await shown();
  state.version = 3;
  button(root, 'trust_step').click();
  await settled();
  assert.deepEqual(state.calls, []);
  assert.ok(root.querySelector('[data-area=status-bar]').textContent.includes('version 3'));
  assert.ok(bandLine(root).includes('has changed since you opened it'), bandLine(root));
  assert.deepEqual(names(root), ['trust_step', 'trust_tool']);
  await viewer.showVersion(1);
  await viewer.selectStep('C1');
  assert.deepEqual(names(root), []);
  await viewer.open('g1');
  viewer.drawWorking(GRAPH);
  await viewer.selectStep('C1');
  assert.deepEqual(names(root), []);
});

test('REQ-CODE-018: an edit started while the answer is on its way is not drawn over', async () => {
  // Example: click, then a working copy is drawn -> the route is not called and the working copy stays selected without buttons
  const { root, viewer, state, shown } = page();
  await shown();
  button(root, 'trust_step').click();
  viewer.drawWorking({ ...GRAPH, nodes: [...GRAPH.nodes, { id: 'NEW', data: { type: 'data' } }] });
  await settled();
  assert.deepEqual(state.calls, []);
  assert.ok(root.querySelectorAll('[data-step-id]').some((e) => e.dataset.stepId === 'NEW'));
});

test('REQ-CODE-018, 024: a refusal is named and the button works again; a live store that is away gives its notice; a copy that lags is said', async () => {
  // Example: 403 not_owner -> band names it, button enabled; 503 -> live_unreachable notice, no buttons; copy "behind" -> the band says it
  const refused = page({ fails: { trustStep: { status: 403, code: 'not_owner', detail: {} } } });
  await refused.shown();
  button(refused.root, 'trust_step').click();
  await settled();
  assert.ok(bandLine(refused.root).includes('not_owner'));
  assert.equal(button(refused.root, 'trust_step').disabled, false);
  const away = page({ fails: { trustTool: { status: 503, code: 'store_unreachable', detail: {} } } });
  await away.shown();
  button(away.root, 'trust_tool').click();
  await settled();
  assert.equal(away.viewer.liveReachable(), false);
  assert.ok(away.root.querySelector('[data-notice=live_unreachable]'));
  await away.viewer.selectStep('C1');
  assert.deepEqual(names(away.root), []);
  const lagging = page({ copy: 'behind' });
  await lagging.shown();
  button(lagging.root, 'trust_step').click();
  await settled();
  assert.equal(bandLine(lagging.root), "The code of step C1 is trusted. MIA's copy does not show it yet.");
});
