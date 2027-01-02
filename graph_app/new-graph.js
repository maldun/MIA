// The new graph button and form of the graph page (G-V4.CTXQUALITY S1b, FB-024), made by the editor for the owner only (REQ-GA-212): an ID, a
// kind out of those route 12 names as editable (the page keeps no list of kinds) and an optional description go to route 15 (REQ-GA-213); a 200
// reads the list again and opens the new graph (REQ-GA-214); a refusal is said in the form and keeps what was typed (REQ-GA-223). While the
// live store does not answer nothing that writes is offered (REQ-GA-153). Every text from the owner or the backend goes in as text.
import { profileOf } from './edit-model.js';
import { option, ruleText } from './edit-panel.js';
import { LIVE_AWAY_SENTENCE } from './store-note.js';

const ID_NEEDED = 'Type an ID for the new graph: it is needed.';
const NO_KINDS = 'There is no kind to choose: the kinds of graphs could not be read. Nothing was created.';
const LIST_FAILED = 'The graph was created, but the list could not be loaded again';

/** the words of a refused create (REQ-GA-223); the ID's length limit is a backend option, so no number is named */
export function createRefusal(err) {
  const d = err?.detail ?? {};
  switch (err?.code) {
    case 'graph_exists': return 'A graph with this ID exists already: choose another ID. Nothing was created.';
    case 'invalid':
      if (d.detail === 'id') return 'This ID is not allowed: it may hold only the letters A-Z and a-z, digits and . - _ : , must not be "." or "..", and must not be too long. Nothing was created.';
      if (d.detail === 'kind') return 'This kind is not valid: choose a kind from the list. Nothing was created.';
      return `The request is not valid${d.detail ? ` (${d.detail})` : ''}: nothing was created.`;
    case 'unknown_kind': return `The program does not know the kind "${d.kind}": nothing was created.`;
    case 'not_editable': return `${d.reason ?? `The kind ${d.kind} cannot be changed.`} Nothing was created.`;
    case 'rules_broken': return `The new graph would break a rule and was not created: ${(d.rules ?? []).map(ruleText).join('; ')}`;
    case 'refused': return `The new graph was refused by the check ${d.rule}: ${d.detail ?? ''} Nothing was created.`;
    case 'unauthenticated': return 'You are not logged in any more: log in through the main app. Nothing was created.';
    case 'not_owner': return 'Only the owner can create a graph. Nothing was created.';
    case 'bad_origin': return 'The request came from another address than the server allows. Nothing was created.';
    case 'store_unreachable': return `${LIVE_AWAY_SENTENCE} Nothing was created.`;
    default: return `Creating did not work (${err?.code ?? err?.status ?? 'no answer'}): nothing was created.`;
  }
}

/** puts the button and its form into the graph list's area; `kinds()` resolves to route 12's answer, or null when it cannot be read */
export function createNewGraph({ document, viewer, api, kinds }) {
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  };
  const offer = (node, on) => (on ? node.removeAttribute('disabled') : node.setAttribute('disabled', ''));
  const openButton = el('button', { id: 'new-graph', type: 'button', 'aria-expanded': 'false', 'aria-controls': 'new-graph-form' }, 'New graph');
  const id = el('input', { 'data-new-field': 'id', type: 'text', autocomplete: 'off', spellcheck: 'false' });
  const kind = el('select', { 'data-new-field': 'kind' });
  const description = el('input', { 'data-new-field': 'description', type: 'text' });
  // a submit button, so that Enter in a field works in a form with two text fields
  const create = el('button', { id: 'new-graph-create', type: 'submit' }, 'Create');
  const message = el('p', { 'data-new-graph-message': '', class: 'edit-message', role: 'alert' });
  const form = el('form', { id: 'new-graph-form', 'data-new-graph': '', class: 'new-graph-form', 'aria-label': 'new graph' },
    el('label', {}, 'ID ', id), el('label', {}, 'Kind ', kind), el('label', {}, 'Description (optional) ', description), create, message);
  form.hidden = true;
  const place = el('div', { class: 'new-graph' }, openButton, form);
  let sending = false;

  function show(open) {
    form.hidden = !open;
    openButton.setAttribute('aria-expanded', String(open));
  }

  /** the editable kinds as route 12 answers them, the chosen one kept; false when there is none */
  async function fillKinds() {
    const answer = await kinds();
    const names = Object.keys(answer?.kinds ?? {}).filter((name) => profileOf(answer, name).editable);
    const kept = names.includes(kind.value) ? kind.value : names[0] ?? '';
    kind.replaceChildren(...names.map((name) => option(el, name, name)));
    kind.value = kept;
    return names.length > 0;
  }

  /** reads the kinds and says when there is none; a later opening or Create asks again */
  async function offerKinds() {
    message.textContent = (await fillKinds()) ? '' : NO_KINDS;
  }

  function followLive() {
    const live = viewer.liveReachable();
    offer(openButton, live);
    offer(create, live);
  }

  async function send() {
    if (sending || !viewer.liveReachable()) return;
    if (!id.value) {
      message.textContent = ID_NEEDED;
      return;
    }
    // no choice yet: read the kinds again and let the owner see the choice before anything is sent
    if (!kind.value) return offerKinds();
    sending = true;
    message.textContent = '';
    let made;
    try {
      made = await api.createGraph({ id: id.value, kind: kind.value, description: description.value });
    } catch (err) {
      if (err?.status === 503 && err?.code === 'store_unreachable') viewer.storeAway();
      message.textContent = createRefusal(err);
      return;
    } finally {
      sending = false;
    }
    show(false);
    id.value = '';
    description.value = '';
    viewer.filter('');                   // a typed filter could hide the new graph's entry (REQ-GA-214)
    // the list first, the open second: opening empties the band, so a failed reading is said after it
    const listFailed = await viewer.reloadList().then(() => null, (err) => err);
    await viewer.open(made.graph);       // asks before unkept changes are dropped (REQ-GA-069)
    // the list is sorted and scrolls: the new entry can lie outside its visible part (its ID holds safe characters only, REQ-API-107)
    viewer.areas().graphList.querySelector(`[data-graph-id="${made.graph}"]`)?.scrollIntoView?.({ block: 'nearest' });
    if (listFailed) viewer.fail(LIST_FAILED, listFailed);
  }

  openButton.addEventListener('click', () => {
    show(form.hidden);
    if (form.hidden) return;
    id.focus();
    offerKinds();
  });
  // the click is prevented so that the button does not submit the form a second time
  create.addEventListener('click', (event) => { event.preventDefault?.(); send(); });
  form.addEventListener('submit', (event) => { event.preventDefault(); send(); });
  // the button is disabled while the live store is away, so Escape must close the form too
  place.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || form.hidden) return;
    show(false);
    openButton.focus();
  });
  viewer.onLive(followLive);
  followLive();
  const { graphList } = viewer.areas();
  graphList.insertBefore(place, graphList.querySelector('#graph-filter'));      // Tab reaches the button before the list's entries
}
