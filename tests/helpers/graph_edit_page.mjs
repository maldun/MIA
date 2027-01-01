// Stand-ins of the node checks of the graph editor (G-V4.EDIT, protected; page-interface-note.md section 5, TR-EDIT-002, 004).
// VIEW's helper stays in force and is reused: the page runs on the fake DOM over the IF-104 v3 JS mock (only through its routes), the editor is
// added to VIEW's viewer by createEditor, and the pictures go to VIEW's recording drawing extended by the connecting drag (section 4).
import { installDocument, flush } from '../js/fake-dom.mjs';
import { GraphApiV3Mock } from './mocks/if_104_v3_graph_api.mjs';
import { fixtureVersions, memoryStorage, recordingDrawing } from './graph_view_page.mjs';

export { flush };

// The golden store additions of IF-104 v3 (A-210 golden examples, TR-EDIT-002) as JS mock seeds. ctx.one carries two categories and one
// relation in the form of IF-301 v6 and a source note on every item (A-230, D-655: CONTEXT's eight rules keep it); odd.plan is written as put_unknown of proto_checks/cp22_check_fixtures.py
// at prototype/g-v4 commit 5106fd08 leaves it (local step IDs n1, n2; version 2 adds n2); plan.b is a second, small workflow graph.
const CTX_ONE = {
  id: 'ctx.one', kind: 'context', context_graph_id: '', testbench_id: '', description: 'context graph of cp22',
  categories: [{ id: 'claim', name: 'claim', fields: [{ name: 'text', label: 'the claim', input: 'text', required: true }] },
    { id: 'source', name: 'source', fields: [{ name: 'url', label: 'where it is', input: 'text', required: true }] }],
  relations: [{ name: 'supports', from: ['source'], to: ['claim'] }],
  nodes: [{ id: 'claim', data: { type: 'claim', text: 'water boils at 100 C', source: 'edit fixture' } },
    { id: 'source', data: { type: 'source', url: 'local:book-1', source: 'edit fixture' } }],
  edges: [{ id: 'e1', from: 'source', to: 'claim', data: { relation: 'supports', source: 'edit fixture' } }],
};
const oddPlan = (version) => ({
  id: 'odd.plan', kind: 'plan', context_graph_id: '', testbench_id: '', description: 'a kind from a newer program',
  nodes: [{ id: 'n1', data: { type: 'step', text: 'one' } }, ...(version > 1 ? [{ id: 'n2', data: { type: 'step', text: 'two' } }] : [])],
  edges: [],
});
/** the golden additions ctx.one (two versions), plan.b (one) and odd.plan (two), in stored order */
export const EDIT_VERSIONS = [
  { author: 'anna', graph: CTX_ONE },
  { author: 'anna', graph: { ...CTX_ONE, description: 'context graph of cp22, second version' } },
  { author: 'anna', graph: { id: 'plan.b', description: 'a second workflow graph', nodes: [{ id: 'var.b', data: { type: 'data', value: 'b' } }], edges: [] } },
  { author: 'newer', graph: oddPlan(1) },
  { author: 'newer', graph: oddPlan(2) },
];

/** the toolbox of TC-API-074 for `mock.toolboxEntries`: five entries, b.two retired, the two `control.` IDs controllers */
export const TOOLBOX_074 = {
  'a.one': ['trusted', 'tested'],
  'b.two': ['trusted', 'retired'],
  'control.loop': ['trusted', 'tested'],
  'control.wait': ['trusted', 'draft'],
  'z.last': ['trusted', 'draft'],
};

/** the IF-104 v3 JS mock with VIEW's fixture graphs and the golden additions (all, or those of `ids`); anna (the owner) logged in, 'ben' logs in the second account, false none */
export async function seededV3Mock(ids = null, { login = true } = {}) {
  const mock = new GraphApiV3Mock();
  for (const v of [...fixtureVersions(), ...EDIT_VERSIONS]) if (ids === null || ids.includes(v.graph.id)) mock.seed(structuredClone(v.graph), v.author);
  if (login) {
    const user = login === 'ben' ? 'ben' : 'anna';
    const answer = await mock.fetch('/api/login', { method: 'POST', body: JSON.stringify({ user, password: `pw-${user}` }), headers: { Origin: mock.origin } });
    if (answer.status !== 200) throw new Error('login to the mock failed');
  }
  return mock;
}

/** VIEW's recording drawing plus setConnecting and onConnect (page-interface-note.md section 4) and `connect(from, to, shiftKey)`, the owner's drag between two steps */
export function connectingDrawing() {
  const rec = recordingDrawing();
  const make = rec.make;
  rec.connecting = false;
  rec.connectFn = null;
  rec.make = (container) => ({
    ...make(container),
    setConnecting(on) { rec.connecting = Boolean(on); },
    onConnect(fn) { rec.connectFn = fn; },
  });
  // as the library: a drag is a move, unless connecting is on and Shift is held (REQ-GA-219, REQ-GA-220; `shiftKey` defaults to true so that a
  // caller of the former one-argument form still connects); a drag that ends on its own step calls nothing
  rec.connect = (from, to, shiftKey = true) => { if (rec.connecting && shiftKey && from !== to) rec.connectFn?.({ from, to }); };
  return rec;
}

/** a fresh fake document with the viewer over the mock and the editor added to it (VIEW's pageWith plus createEditor, page-interface-note.md section 5) */
export async function editorPageWith({ mock, storage = memoryStorage() }) {
  // VIEW's pageWith takes no drawing, so its few lines are repeated here with the connecting drawing
  const doc = installDocument();
  const root = doc.createElement('div');
  root.setAttribute('id', 'app');
  doc.body.append(root);
  const drawing = connectingDrawing();
  const { createViewer } = await import('../../graph_app/viewer.js');
  const { httpApi } = await import('../../graph_app/api.js');
  const { createEditor } = await import('../../graph_app/editor.js');
  // the fetch is looked up on each request, so a check may put a scripted answer in front of the mock's routes
  const api = httpApi((input, init) => mock.fetch(input, init));
  const viewer = createViewer({ document: doc, root, api, storage, makeDrawing: drawing.make });
  const editor = createEditor({ document: doc, viewer, api });
  return { doc, root, viewer, editor, drawing, mock };
}

/** waits until the page has handled what an event started (several turns of the event loop: fetch, json, drawing) */
export async function settle() { for (let i = 0; i < 20; i += 1) await flush(); }

/** answers the open in-page confirmation Yes (true) or No (false); returns its question; throws when none is open */
export async function answerConfirm(root, yes) {
  const dialog = (root.ownerDocument?.body ?? root).querySelector('dialog[data-confirm]');
  if (!dialog || (dialog.open !== true && dialog.getAttribute('open') === null)) throw new Error('no confirmation open');
  const button = dialog.querySelector(yes ? '[data-confirm-yes]' : '[data-confirm-no]');
  const question = dialog.textContent.replace(dialog.querySelector('[data-confirm-yes]')?.textContent ?? '', '')
    .replace(dialog.querySelector('[data-confirm-no]')?.textContent ?? '', '').trim();
  button.click();
  await settle();
  return question;
}

/** sets a field of the side panel and dispatches `change`: `name` is a form field's name ([data-form-field]) or a whole selector */
export async function setField(root, name, value) {
  const selector = /^[#[]|^[a-z]+[[#]/.test(name) ? name : `[data-form-field="${name}"]`;
  const field = root.querySelector(selector);
  if (!field) throw new Error(`no field ${selector}`);
  field.value = value;
  field.dispatchEvent({ type: 'change', bubbles: true });
  await settle();
}
