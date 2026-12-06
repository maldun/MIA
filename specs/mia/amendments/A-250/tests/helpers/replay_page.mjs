// Stand-ins of the page checks of the replay part (G-V4.REPLAY, protected; page-interface-note.md section 5, TR-REPLAY-002, TR-REPLAY-007).
// VIEW's and EDIT's helpers stay in force and are reused: the page runs on the fake DOM over the IF-104 v3 JS mock (unchanged, D-714), only
// through its routes and its test setup (`seed`); the viewer, EDIT's editor and REPLAY's part are created as app.js creates them.
// The sequences of TR-REPLAY-002 come from replay_sequences.json (one file for the page, contract and browser checks) and are kept through
// routes 9 and 10 as the mock's owner account `owner`, so the records are those the mock's rules write.
import { readFileSync } from 'node:fs';
import { installDocument, flush } from '../js/fake-dom.mjs';
import { GraphApiV3Mock, replay as mockReplay } from './mocks/if_104_v3_graph_api.mjs';
import { fixtureVersions, memoryStorage } from './graph_view_page.mjs';
import { connectingDrawing } from './graph_edit_page.mjs';

export { flush };
export const OWNER = 'owner';
export const MULTI = '/api/v2/graphs/cp2.multi';
const SEQUENCES = JSON.parse(readFileSync(new URL('./replay_sequences.json', import.meta.url), 'utf8'));

/** the version of a sequence the check names, e.g. sequence('B') -> its list of kept versions (TR-REPLAY-002) */
export const sequence = (name) => structuredClone(SEQUENCES[name]);

/** version `n` (1 to 4) of cp2.multi as seeded (TR-VIEW-002: version n names the tool t<n>) */
export const seeded = (n) => structuredClone(fixtureVersions().filter((v) => v.graph.id === 'cp2.multi')[n - 1].graph);

/** the v3 JS mock with cp2.multi's four seeded versions (by anna and ben, before the record); `owner` (the first account, so the owner) logged in */
export async function replayMock() {
  const mock = new GraphApiV3Mock({ accounts: { owner: 'pw-owner', ben: 'pw-ben' } });
  for (const v of fixtureVersions()) if (v.graph.id === 'cp2.multi') mock.seed(structuredClone(v.graph), v.author);
  const answer = await mock.fetch('/api/login', { method: 'POST', body: JSON.stringify({ user: OWNER, password: 'pw-owner' }), headers: { Origin: mock.origin } });
  if (answer.status !== 200) throw new Error('login to the mock failed');
  return mock;
}

async function send(mock, method, path, body) {
  const answer = await mock.fetch(path, { method, body: JSON.stringify(body), headers: { Origin: mock.origin, 'Content-Type': 'application/json' } });
  const result = await answer.json();
  if (answer.status !== 200) throw new Error(`setup: ${method} ${path} refused: ${JSON.stringify(result)}`);
  return result;
}
const read = async (mock, version) => (await (await mock.fetch(`${MULTI}${version ? `?version=${version}` : ''}`)).json());
const played = (graph, entries) => entries.reduce((g, e) => mockReplay(g, e), graph);
const bodyOf = (g) => ({ description: g.description, nodes: g.nodes, edges: g.edges });

/** keeps the versions of sequence `name` on cp2.multi (TR-REPLAY-002); returns the version numbers it wrote */
export async function keepSequence(mock, name) {
  const written = [];
  for (const step of sequence(name)) {
    const current = await read(mock);
    let answer;
    if (step.kind === 'restore') {
      answer = await send(mock, 'POST', `${MULTI}/restore`, { version: step.version, ...(step.reason ? { reason: step.reason } : {}) });
    } else if (step.kind === 'editor') {
      answer = await send(mock, 'PUT', MULTI, { graph: bodyOf(played(current.graph, step.entries)), expected_version: current.version, changes: step.entries });
    } else {
      const base = (await read(mock, step.base)).graph;
      answer = await send(mock, 'PUT', MULTI, { graph: bodyOf(played(base, step.entries)), expected_version: current.version });
    }
    if (answer.changed !== true) throw new Error(`setup: sequence ${name} step ${written.length + 1} changed nothing`);
    written.push(answer.version);
  }
  return written;
}

/** the read answer of route 4 for cp2.multi version `n` (or the current one) */
export const readVersion = (mock, n) => read(mock, n);

/** a fresh fake document with the viewer, EDIT's editor and REPLAY's part, as app.js creates them (page-interface-note.md section 1);
 *  a module not written yet fails the check here, naming it */
export async function replayPageWith({ mock, storage = memoryStorage() }) {
  const doc = installDocument();
  const root = doc.createElement('div');
  root.setAttribute('id', 'app');
  doc.body.append(root);
  const drawing = connectingDrawing();
  const { createViewer } = await import('../../graph_app/viewer.js');
  const { httpApi } = await import('../../graph_app/api.js');
  const { createEditor } = await import('../../graph_app/editor.js');
  let createReplay;
  try {
    ({ createReplay } = await import('../../graph_app/replay.js'));
  } catch (err) {
    throw new Error(`graph_app/replay.js with createReplay is not written yet (G-V4.REPLAY page-interface-note.md section 1): ${err.message}`);
  }
  if (typeof createReplay !== 'function') throw new Error('graph_app/replay.js exports no createReplay (page-interface-note.md section 1)');
  // the fetch is looked up on each request, so a fault wrapper put in front of the mock later still applies
  const api = httpApi((input, init) => mock.fetch(input, init));
  const viewer = createViewer({ document: doc, root, api, storage, makeDrawing: drawing.make });
  const editor = createEditor({ document: doc, viewer, api });
  const replay = createReplay({ document: doc, viewer, api });
  return { doc, root, viewer, editor, replay, drawing, mock };
}

/** waits until the page has handled what an event started (several turns of the event loop: fetch, json, drawing) */
export async function settle() { for (let i = 0; i < 30; i += 1) await flush(); }

/** the page on `mock` with cp2.multi open, its history open and version `shown` (default: the current one) shown */
export async function openedAt(mock, shown = null) {
  const page = await replayPageWith({ mock });
  await page.viewer.start();
  await page.viewer.open('cp2.multi');
  await page.viewer.openHistory();
  if (shown !== null) await page.viewer.showVersion(shown);
  await settle();
  return page;
}

// ---- the hooks of the replay part (page-interface-note.md section 3)

/** the element of `selector` inside the replay part; fails naming the hook when it is not there */
export function hook(root, selector) {
  const el = root.querySelector(`[data-area=history-row] [data-replay] ${selector}`) ?? (selector === '' ? root.querySelector('[data-area=history-row] [data-replay]') : null);
  if (!el) throw new Error(`${selector || '[data-replay]'} not found in the replay part of [data-area=history-row] (page-interface-note.md section 3)`);
  return el;
}
/** the replay part itself */
export const part = (root) => {
  const el = root.querySelector('[data-area=history-row] [data-replay]');
  if (!el) throw new Error('[data-replay] not found in [data-area=history-row] (page-interface-note.md section 3)');
  return el;
};
/** a control of the replay part is offered: present and not disabled */
export const enabled = (root, selector) => {
  const el = hook(root, selector);
  return el.getAttribute('disabled') === null && el.disabled !== true;
};
/** a click on a control of the replay part, then the page settles */
export async function press(root, selector, times = 1) {
  for (let i = 0; i < times; i += 1) {
    hook(root, selector).click();
    await settle();
  }
}
/** From and To set as the owner sets them (the select's value, then its change event) */
export async function choose(root, from, to) {
  for (const [selector, value] of [['select[data-replay-from]', from], ['select[data-replay-to]', to]]) {
    const select = hook(root, selector);
    select.value = String(value);
    select.dispatchEvent({ type: 'change', bubbles: true });
    await settle();
  }
}
/** the values a select of the replay part offers, as numbers */
export const options = (root, selector) => hook(root, selector).querySelectorAll('option').map((o) => Number(o.getAttribute('value') ?? o.value));
/** the playback line's text */
export const line = (root) => hook(root, '[data-replay-line]').textContent;
/** the list's items in order: record heads, entries, jumps and difference lines, each as [hook, its value] */
export function listed(root) {
  const items = hook(root, '[data-replay-list]').querySelectorAll('[data-record-head],[data-entry],[data-jump],[data-difference]');
  return items.map((el) => (['recordHead', 'entry', 'jump', 'difference'].map((k) => [k, el.dataset[k]]).find(([, v]) => v !== undefined)));
}
/** the entry `<version>.<n>` of the list: its text and its reason */
export function entryOf(root, id) {
  const el = hook(root, `[data-entry="${id}"]`);
  return { text: el.querySelector('[data-entry-text]')?.textContent ?? null, reason: el.querySelector('[data-reason]')?.textContent ?? null, el };
}
/** the items of the list marked as the current step (aria-current="step") */
export const highlighted = (root) => hook(root, '[data-replay-list]').querySelectorAll('[aria-current]')
  .filter((el) => el.getAttribute('aria-current') === 'step').map((el) => el.dataset.entry ?? `jump ${el.dataset.jump}`);

/** a line holds each named part as a whole word or words (TR-REPLAY-001, D-709) */
export function holdsParts(text, parts) {
  const escaped = (p) => p.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // an ID may hold dots (var.in), so a dot counts as part of a word only when a letter or digit follows it
  return parts.filter((p) => !new RegExp(`(?<![\\w.-])${escaped(p)}(?![\\w-])(?!\\.\\w)`).test(text));
}
/** identical, and not "not identical" */
export const saysIdentical = (text) => /\bidentical\b/.test(text) && !/\bnot identical\b/.test(text);

/** the marks the page handed to the drawing in its last picture: [step|connection, id, word] (page-interface-note.md section 4) */
export function marks(drawing) {
  const shown = drawing.last().data;
  return [...shown.nodes.filter((n) => n.change).map((n) => ['step', n.id, n.change, n.label]),
    ...shown.edges.filter((e) => e.change).map((e) => ['connection', e.id, e.change, e.label])];
}
/** the step and connection IDs of the last picture, sorted */
export const drawnIds = (drawing) => ({ nodes: drawing.last().data.nodes.map((n) => n.id).sort(), edges: drawing.last().data.edges.map((e) => e.id).sort() });
/** the step and connection IDs of a graph, sorted */
export const idsOf = (graph) => ({ nodes: graph.nodes.map((n) => n.id).sort(), edges: graph.edges.map((e) => e.id).sort() });
