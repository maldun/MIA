// The editor of the graph app (N-5, G-V4.EDIT, page-interface-note.md): added to a viewer through its editor interface (section 2), it puts
// Edit, Undo and Redo into the actions row and, while an editing session runs, the side panel right of the picture. The working copy lives
// only here until Keep (HR-004): the stored graph at the session's start and every change are checked by route 8 (REQ-GA-090, 061), Keep
// sends it with the opened version and the session's entries (REQ-GA-065), and a conflict or refusal loses nothing (REQ-GA-066, 067).
// Discard and leaving ask first (REQ-GA-068, 069); the status bar says the edit state (REQ-GA-017 changed). Outside a session it offers
// Restore in the history and for an older version shown (REQ-GA-070, 071); a kind it cannot change is named with its reason (REQ-GA-078).
// For the owner it also puts the New graph button and form beside the graph list (new-graph.js, REQ-GA-212).
// Forms come from the profile (edit-panel.js, HR-001). Every text from the store or the owner goes in as text, never as markup.
import { profileOf, kindOf, workingCopy, addStep, removeStep, removeConnection, addConnection, changeData, profileFor, connectionFields,
  headerText, setHeader, copyDefinitions, proposedCount, confirmProposed } from './edit-model.js';
import { fieldControl, itemForm, option, headerPart, ruleText } from './edit-panel.js';
import { createNewGraph } from './new-graph.js';
import { LIVE_AWAY_SENTENCE, keptLine } from './store-note.js';
import { start, push, undo as undone, redo as redone, canUndo, canRedo } from './undo-stack.js';

const ARRANGEMENT_FAILED = 'The arrangement could not be saved';
const KEEP_NOTE = 'Fix the rules above to keep';
const WORDS = { add_step: 'added step', remove_step: 'removed step', change_step: 'changed step', add_connection: 'added connection',
  remove_connection: 'removed connection', change_connection: 'changed connection', change_header: 'changed header field' };
const changes = (n) => `${n} change${n === 1 ? '' : 's'}`;
/** a connection's ends in the changes, so its steps are named (REQ-GA-087: as text) */
const ends = (e) => { const link = e.after ?? e.before; return link?.from !== undefined ? ` from ${link.from} to ${link.to}` : ''; };
const NO_RELATION = 'No relation of this graph allows this connection.';
const fromHeader = (profile) => profile?.types_from === 'header';
const POLL_MS = 500;       // how often a running build is asked for (REQ-GA-202)
/** the counts of the refusal reasons of a build, "name_not_in_document 2, quote_not_in_document 1", or none */
const reasonsOf = (refused) => {
  const counts = new Map();
  for (const r of refused) counts.set(r.reason, (counts.get(r.reason) ?? 0) + 1);
  return [...counts].map(([reason, n]) => `${reason} ${n}`).join(', ') || 'none';
};

/** the band line of a copy made (REQ-GA-150) */
export const copyDone = (step, answer) => `Copied "${step}" into ${answer.graph} as "${answer.step}": ${answer.graph} is now version ${answer.version}.`;

/** the words of a refused copy (REQ-GA-151): one sentence, the parts of the refusal as text */
export function copyRefusal(target, err) {
  const d = err?.detail ?? {};
  switch (err?.code) {
    case 'name_taken': return `${target} already has a step named "${d.name}": choose another name for the copy.`;
    case 'same_graph': return 'A step is copied into another graph, not into the same graph: choose another graph.';
    case 'kinds_differ': return `A step is copied only into a graph of the same kind: this is a ${d.from_kind} graph, ${target} is a ${d.to_kind} graph. Nothing was copied.`;
    case 'not_editable': return `${d.reason ?? `The kind ${d.kind} cannot be changed.`} Nothing was copied.`;
    case 'unknown_kind': return `The program does not know the kind "${d.kind}" of ${target}: nothing was copied.`;
    case 'rules_broken': return `The copy would break a rule in ${target} and was not made: ${(d.rules ?? []).map(ruleText).join('; ')}`;
    case 'refused': return `The copy was refused by the check ${d.rule}: ${d.detail ?? ''} Nothing was copied.`;
    case 'not_found': return 'The step or a graph was not found: nothing was copied.';
    case 'store_unreachable': return `${LIVE_AWAY_SENTENCE} Nothing was copied.`;
    case 'invalid': return `The copy request is not valid${d.detail ? ` (${d.detail})` : ''}: nothing was copied.`;
    default: return `The copy did not work (${err?.code ?? err?.status ?? 'no answer'}): nothing was copied.`;
  }
}

/** a write refused because the live store does not answer (IF-104 v3 503 `store_unreachable`) */
const storeAway = (err) => err?.status === 503 && err?.code === 'store_unreachable';

export function createEditor({ document, viewer, api }) {
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  };
  const button = (id, text) => el('button', { id, type: 'button' }, text);
  const offer = (node, on) => (on ? node.removeAttribute('disabled') : node.setAttribute('disabled', ''));
  const { actionsRow, leftColumn, picture } = viewer.areas();
  const root = picture.parentElement;

  const editButton = button('edit-start', 'Edit');
  const undoButton = button('edit-undo', 'Undo');
  const redoButton = button('edit-redo', 'Redo');
  const kindNote = el('span', { 'data-kind-note': '', class: 'kind-note' });
  const restoreShown = button('restore-shown', 'Restore this version');
  const saveArrangement = button('arrangement-save', 'Save arrangement');
  const actionMessage = el('p', { class: 'edit-message', role: 'alert' });
  const hint = el('p', { 'data-edit-hint': '', class: 'hint' }, 'The form is in the side panel on the right.');
  offer(editButton, false);
  undoButton.hidden = true;
  redoButton.hidden = true;
  kindNote.hidden = true;
  restoreShown.hidden = true;
  saveArrangement.hidden = true;
  let confirm = async () => true;     // the in-page confirmation, made for the owner only
  let confirmAll = async () => true;  // the question of 'confirm all proposed' (REQ-GA-207)
  let running = false;                // a build is being asked for (REQ-GA-202)

  // 'Build from file' (REQ-GA-202 to 204, 208): its own part of the actions row, not of the session's side panel, so the summary stays while
  // the new version is loaded and the session of the old one ends
  const build = {
    file: el('input', { id: 'build-file', type: 'file', accept: '.txt,.md,.pdf' }),
    model: el('select', { id: 'build-model' }),
    start: button('build-start', 'Build'),
    hint: el('p', { 'data-build-hint': '', class: 'hint' }, 'keep or discard first'),
    message: el('p', { 'data-build-message': '', class: 'edit-message', role: 'alert' }),
    result: el('div', { 'data-build-result': '', class: 'build-result' }),
  };
  build.model.append(option(el, 'light', 'light'), option(el, 'full', 'full'));
  build.model.value = 'light';
  build.part = el('section', { id: 'build-from-file', 'data-part': 'build', class: 'build-part' }, el('h3', {}, 'Build from file'),
    el('label', {}, 'File ', build.file), el('label', {}, 'Model ', build.model), build.start, build.hint, build.message, build.result);
  build.part.hidden = true;

  /** the editor's controls go into the page only for the owner (REQ-GA-086, route 1 `owner`); the backend refuses every other account's
   *  writes anyway (REQ-API-032 to 034). The actions row moves before the left column, so Tab reaches Edit, Undo and Redo before the step
   *  list (REQ-GA-083, D-672); the grid still places it under the picture. */
  async function installForOwner() {
    const me = await api.me().catch(() => null);
    if (!me?.owner) return;
    owner = true;
    root.insertBefore(actionsRow, leftColumn);
    // the [data-later=EDIT] line stays beside Edit: VIEW's protected TC-GA-033 asks for it (D-677)
    actionsRow.append(editButton, kindNote, undoButton, redoButton, restoreShown, saveArrangement, actionMessage, build.part);
    createNewGraph({ document, viewer, api, kinds: theKinds });      // REQ-GA-212
    confirm = confirmation();
    confirmAll = confirmation({ 'data-confirm-all': '' }, { 'data-answer': 'yes' }, { 'data-answer': 'no' });
    showOffers();
  }

  // the copy form (REQ-GA-146 to 152): one form in the left column, built again for each step selected on a shown stored version
  const copy = {
    target: el('select', { 'data-copy-target': '' }),
    name: el('input', { 'data-copy-name': '', type: 'text' }),
    go: button('copy-step', 'Copy'),
    message: el('p', { 'data-copy-message': '', class: 'edit-message', role: 'alert' }),
  };
  copy.form = el('section', { 'data-copy-form': '', class: 'copy-form' }, el('h3', {}, 'Copy this step'),
    el('label', {}, 'Into graph ', copy.target), el('label', {}, 'As ', copy.name), copy.go, copy.message);
  let copyStepId = null;   // the selected step the form is for; null: none selected
  let copyKey = '';        // graph, version and step the form was last built for
  let graphList = [];      // route 3's list, for the targets
  let listed = null;       // the graph the list was read for
  let sending = false;

  let owner = false;       // route 1 said the account is the owner (REQ-GA-086)
  let kinds = null;        // the promise of the kinds answer (route 12), read once
  let kindsAnswer = null;
  let opened = null;       // the read answer of the version shown
  let session = null;      // the editing session: see edit()
  let panel = null;        // the side panel's elements while a session runs
  let unloadWatched = false;
  let saving = false;      // an arrangement save is being sent
  let restoring = false;   // a restore is being written: the history entry's own click must not show another version meanwhile
  let historyItems = new Map();   // version -> history entry of the open graph, for its Restore button (REQ-GA-070)
  const present = () => session.history.present;
  /** the profile for the working copy: for a graph whose step types come from its header, they follow every change of it (REQ-GA-046) */
  const typed = () => profileFor(session.profile, present().working);

  function theKinds() {
    kinds ??= api.kinds().then((answer) => (kindsAnswer = answer), () => { kinds = null; return null; });
    return kinds;
  }

  /** the profile's lists a field may choose from (`list` of a choice), read when a session starts (REQ-GA-075) */
  const LIST_SOURCES = { toolbox: () => api.toolbox() };
  async function theLists(profile) {
    const names = new Set([...(profile.node_types ?? []).flatMap((t) => t.fields ?? []), ...(profile.connection_fields ?? [])]
      .map((f) => f.list).filter((name) => name && LIST_SOURCES[name]));
    const lists = {};
    await Promise.all([...names].map(async (name) => { lists[name] = await LIST_SOURCES[name]().catch(() => []); }));
    return lists;
  }

  /** the other graphs of the opened graph's kind, to copy categories and relations from (REQ-GA-051) */
  async function copySources(profile, graph) {
    if (!fromHeader(profile)) return [];
    const all = await api.listGraphs().catch(() => []);
    return all.filter((g) => kindOf(g) === kindOf(graph) && g.id !== graph.id).map((g) => g.id);
  }

  /** Edit, Restore, the kind note and the status bar's edit state for the version shown (REQ-GA-056, 070, 071, 078, 017 changed); before
   *  the kinds answer nothing is offered. Once the kinds are known it runs at once, so the edit state follows a newly drawn version directly. */
  async function showOffers() {
    showSave();
    showCopy();
    if (!kindsAnswer) await theKinds();
    showCopy();
    const { editable, reason } = profileOf(kindsAnswer, opened ? kindOf(opened.graph) : null);
    const older = Boolean(opened) && opened.version !== opened.current;
    const live = viewer.liveReachable();
    const editOffered = Boolean(opened) && editable && !older && live;
    viewer.showEditState(session ? (live ? 'editing' : 'read-only') : owner && editOffered ? 'editable' : 'read-only');
    // during a session Edit stays a tab stop, so Tab goes Edit, Undo, Redo (REQ-GA-083); it says it is not available instead
    offer(editButton, editOffered);
    editButton.setAttribute('aria-disabled', String(Boolean(session)));
    kindNote.hidden = !opened || editable;
    kindNote.textContent = kindNote.hidden ? '' : `Kind: ${kindOf(opened.graph)}. ${reason ?? 'The kinds of graphs could not be read.'}`;
    restoreShown.hidden = !(editable && older && !session && live);
    showRestoreButtons();
    showBuild();
    if (session) render();       // Keep follows the live store (REQ-GA-153)
  }

  /** the copy form for the selected step of the shown stored version, for the owner outside an editing session (REQ-GA-146); built again only
   *  when graph, version or step change, so a refusal keeps the owner's choices (REQ-GA-151) */
  function showCopy() {
    if (!owner || !viewer.liveReachable() || session || !opened || copyStepId === null || !kindsAnswer) {
      copy.form.remove();
      copyKey = '';
      return;
    }
    const key = JSON.stringify([opened.graph.id, opened.version, copyStepId]);
    if (key !== copyKey) {
      copyKey = key;
      const kind = kindOf(opened.graph);
      const ids = profileOf(kindsAnswer, kind).editable
        ? graphList.filter((g) => g.id !== opened.graph.id && kindOf(g) === kind).map((g) => g.id) : [];
      copy.target.replaceChildren(option(el, '', 'no target'), ...ids.map((id) => option(el, id, id)));
      copy.target.value = '';
      copy.name.value = copyStepId;
      copy.message.textContent = '';
      offer(copy.go, false);
    }
    const selection = leftColumn.querySelector('.selection');
    if (copy.form.parentElement !== leftColumn) leftColumn.insertBefore(copy.form, selection?.nextSibling ?? null);
  }

  /** one route 14 request once a target is chosen; the source graph stays shown (REQ-GA-149, 150, D-799) */
  async function copyStepOut() {
    if (sending || !copy.target.value || copyStepId === null || !opened) return;
    sending = true;
    const { id } = opened.graph;
    const step = copyStepId;
    const target = copy.target.value;
    copy.message.textContent = '';
    try {
      const answer = await api.copyStep(id, { step, target, name: copy.name.value, version: opened.version });
      viewer.say(copyDone(step, answer));
    } catch (err) {
      if (storeAway(err)) viewer.storeAway();
      copy.message.textContent = copyRefusal(target, err);
    } finally {
      sending = false;
    }
  }

  /** "Save arrangement" is the owner's on the current version, also while editing and for a kind the editor cannot change (REQ-GA-140); not on an
   *  earlier version (REQ-GA-144), whose places would overwrite the current arrangement with fewer steps, nor during a playback or comparison (REQ-GA-145) */
  function showSave() {
    saveArrangement.hidden = !(owner && viewer.liveReachable() && opened && opened.version === opened.current && !viewer.playing());
  }

  /** a refused arrangement save: for the store, read-only (REQ-GA-155); else named in the band (REQ-GA-045) */
  function failedSave(err) {
    if (storeAway(err)) viewer.storeAway();
    else viewer.fail(ARRANGEMENT_FAILED, err);
  }

  /** the build part is offered for the current version of a context graph, and disabled with its hint while the working copy holds unkept
   *  changes (REQ-GA-202) or a build is running */
  function showBuild() {
    build.part.hidden = !(owner && opened && kindOf(opened.graph) === 'context' && opened.version === opened.current);
    const unkept = Boolean(session) && present().entries.length > 0;
    build.hint.hidden = !unkept;
    offer(build.start, !unkept && !running);
  }

  const restoreOffered = () => owner && viewer.liveReachable() && Boolean(opened) && !session && kindsAnswer !== null && profileOf(kindsAnswer, kindOf(opened.graph)).editable;

  /** Restore beside every history entry but the current one, only outside a session and for an editable kind (REQ-GA-070) */
  function showRestoreButtons() {
    const on = restoreOffered();
    for (const [version, { item, current }] of historyItems) {
      const there = item.querySelector('button[data-restore]');
      if (!on || current) there?.remove();
      else if (!there) item.append(restoreButton(version));
    }
  }

  function restoreButton(version) {
    const b = el('button', { type: 'button', 'data-restore': String(version), class: 'restore' }, 'Restore');
    b.addEventListener('click', (event) => {
      event.stopPropagation?.();
      controller.restore(version);
    });
    b.addEventListener('keydown', (event) => event.stopPropagation?.());
    return b;
  }

  /** the in-page confirmation (REQ-GA-068, 069): ask(question) resolves to true on Yes, false on No or Escape */
  function confirmation(dialogAttrs = { 'data-confirm': '' }, yesAttrs = { 'data-confirm-yes': '' }, noAttrs = { 'data-confirm-no': '' }) {
    const question = el('p', { class: 'confirm-question' });
    const yes = el('button', { type: 'button', ...yesAttrs }, 'Yes');
    const no = el('button', { type: 'button', ...noAttrs }, 'No');
    const dialog = el('dialog', { ...dialogAttrs, class: 'confirm' }, question, el('div', { class: 'confirm-buttons' }, yes, no));
    (document.body ?? actionsRow).append(dialog);
    let answer = () => {};
    const close = (value) => { dialog.close(); answer(value); };
    yes.addEventListener('click', () => close(true));
    no.addEventListener('click', () => close(false));
    dialog.addEventListener('cancel', (event) => { event.preventDefault?.(); close(false); });
    return (text) => new Promise((resolve) => {
      question.textContent = text;
      answer = resolve;
      dialog.showModal();
    });
  }

  /** true when nothing is unkept, or the owner said Yes to dropping it */
  async function mayDrop() {
    const n = session ? present().entries.length : 0;
    return n === 0 || confirm(`Drop ${changes(n)}?`);
  }

  function watchUnload() {
    const win = document.defaultView;
    if (unloadWatched || !win) return;
    unloadWatched = true;
    win.addEventListener('beforeunload', (event) => {
      if (!session || present().entries.length === 0) return;
      event.preventDefault();
      event.returnValue = '';
    });
  }

  // ---- the side panel (page-interface-note.md section 3)

  function buildPanel(profile) {
    const part = (name, ...children) => el('section', { 'data-part': name, class: `edit-part ${name}` }, ...children);
    const choice = (attrs, label) => { const s = el('select', attrs); return [s, el('label', {}, `${label} `, s)]; };
    const p = { rules: el('ul', { class: 'rules' }), changes: el('ol', { class: 'changes' }), form: part('form'), message: el('p', { 'data-edit-message': '', role: 'alert' }) };
    const [addType, addLabel] = choice({ 'data-add-type': '' }, 'Type');
    p.addType = addType;
    [p.from, p.fromLabel] = choice({ 'data-connect': 'from' }, 'From');
    [p.to, p.toLabel] = choice({ 'data-connect': 'to' }, 'To');
    p.fields = (profileFor(profile, present().working).connection_fields ?? [])
      .map((f) => ({ ...fieldControl(el, f, '', { 'data-connect-field': f.name }, session.lists), field: f }));
    for (const end of [p.from, p.to]) end.addEventListener('change', () => renderRelations());
    const header = fromHeader(profile);
    p.connectNote = header ? [el('p', { 'data-connect-note': '', class: 'hint' })] : [];
    if (header) p.header = headerPart(el, { sources: session.copySources, setText: (text) => applyHeaderText(text),
      copy: (from, categories, relations) => controller.copyDefinitions(from, categories, relations) });
    p.confirmSelected = button('confirm-selected', 'Confirm selected');
    p.confirmAll = button('confirm-all-proposed', 'Confirm all proposed');
    p.proposedPart = part('proposed', el('h3', {}, 'Proposed items'), p.confirmSelected, p.confirmAll);
    p.keep = button('edit-keep', 'Keep');
    p.keepPart = part('keep', p.keep);
    // tabindex -1: the panel scrolls, but Firefox would make the scrolling box itself a tab stop before its first control (REQ-GA-083)
    p.aside = el('aside', { 'data-area': 'side-panel', 'aria-label': 'Editing', class: 'area side-panel', tabindex: '-1' }, el('h2', {}, 'Editing'),
      part('rules', el('h3', {}, 'Rules'), p.rules),
      part('add-step', el('h3', {}, 'Add a step'), addLabel, button('add-step', 'Add step')),
      part('connect', el('h3', {}, 'Connect'),
        el('p', { 'data-hint': 'connect', class: 'hint' }, 'Shift-drag step to step: the form opens.'), p.fromLabel, p.toLabel, ...p.fields.map((f) => f.label), ...p.connectNote,
        button('connect-add', 'Add connection'), button('connect-cancel', 'Cancel')),
      ...(p.header ? [p.header.part] : []),
      p.form,
      part('changes', el('h3', {}, 'Changes'), p.changes),
      // Keep and Discard in one footer that stays in view at the panel's bottom (REQ-GA-082, F14)
      el('div', { class: 'edit-buttons' }, p.keepPart, part('discard', button('edit-discard', 'Discard'))));
    p.keepPart.append(p.message);
    const on = (id, fn) => p.aside.querySelector(`#${id}`).addEventListener('click', fn);
    on('add-step', () => controller.addStep(addType.value));
    on('connect-add', () => addTheConnection());
    on('connect-cancel', () => resetConnect());
    p.confirmSelected.addEventListener('click', () => controller.confirmSelected());      // the part is in the panel only while something is marked (renderProposed)
    p.confirmAll.addEventListener('click', () => controller.confirmAllProposed());
    on('edit-keep', () => controller.keep());
    on('edit-discard', () => controller.discard());
    return p;
  }

  async function addTheConnection() {
    const fields = Object.fromEntries(panel.fields.map(({ input }) => [input.dataset.connectField, input.value]));
    const { from, to } = panel;
    if (!from.value || !to.value) return;
    const added = addConnection(present().working, from.value, to.value, fields);
    resetConnect();
    await apply(added);
  }

  function resetConnect() {
    for (const end of [panel.from, panel.to]) end.value = end.querySelector('option')?.value ?? '';
    for (const { input } of panel.fields) input.value = '';
    renderRelations();
  }

  /** a choice of the list "relations" offers what the chosen ends allow, and the note says when nothing does (REQ-GA-048) */
  function renderRelations() {
    const fields = connectionFields(typed(), present().working, panel.from.value, panel.to.value);
    for (const control of panel.fields) {
      if (control.field.list !== 'relations') continue;
      const options = fields.find((f) => f.name === control.field.name).options;
      const kept = options.includes(control.input.value) ? control.input.value : '';
      control.input.replaceChildren(...options.map((o) => option(el, o, o)));
      control.input.value = kept;
      for (const note of panel.connectNote) note.textContent = options.length > 1 || !panel.from.value || !panel.to.value ? '' : NO_RELATION;
    }
  }

  /** typed header text: a text that is not a JSON object of the header fields is named beside it and changes nothing (REQ-GA-049, 050) */
  async function applyHeaderText(text) {
    if (!session) return;
    const result = setHeader(present().working, text);
    panel.header.error.textContent = result?.error ?? '';
    if (result && !result.error) await apply(result);
  }

  /** the type choice of a new step: the profile's types, for a graph of header categories those of the working copy (REQ-GA-046, 057) */
  function renderTypes() {
    const types = typed().node_types ?? [];
    const kept = types.some((t) => t.type === panel.addType.value) ? panel.addType.value : types[0]?.type ?? '';
    panel.addType.replaceChildren(...types.map((t) => option(el, t.type, t.name ?? t.type)));
    panel.addType.value = kept;
  }

  /** the header text follows the working copy (undo, copy); typed text that was refused stays until the header changes */
  function renderHeader(working) {
    if (!panel.header) return;
    const text = headerText(working);
    if (text === panel.headerShown) return;
    panel.headerShown = text;
    panel.header.text.value = text;
    panel.header.error.textContent = '';
  }

  function render() {
    const { working, entries } = present();
    const report = session.report;
    // before the first check answered the report is unknown, so the panel claims neither a rule nor that none is broken (REQ-GA-090)
    panel.rules.replaceChildren(...(report.length ? report.map((r) => el('li', { 'data-rule': r.rule }, ruleText(r)))
      : [session.refused ? el('li', { 'data-refused': session.refused.rule }, `${session.refused.rule}: ${session.refused.detail ?? ''}`)
        : session.checked ? el('li', { 'data-rules-ok': '' }, 'No rule is broken.') : el('li', { 'data-rules-unchecked': '' }, 'Not checked yet.')]));
    renderTypes();
    renderEnds(working);
    renderHeader(working);
    panel.changes.replaceChildren(...entries.map((e, i) => changeItem(e, i)));
    offer(panel.keep, keepOffered());
    panel.keepPart.querySelector('[data-keep-note]')?.remove();
    if (report.length || session.refused) panel.keepPart.insertBefore(el('p', { 'data-keep-note': '' }, KEEP_NOTE), panel.message);
    panel.message.textContent = [session.message, session.checkProblem].filter(Boolean).join(' ');
    offer(undoButton, canUndo(session.history));
    offer(redoButton, canRedo(session.history));
    renderProposed();
    showBuild();
  }

  const selectedIds = () => session.selected.steps ?? (session.selected.step ? [session.selected.step] : []);

  /** the proposed part is in the panel only while the working copy has an item or a connection marked proposed, so the panel keeps its seven parts
   *  at rest (REQ-GA-079); 'confirm selected' needs a marked item among the selected (REQ-GA-201); 'confirm all' also clears connections between
   *  items that were confirmed before (REQ-GA-207, 209) */
  function renderProposed() {
    const { working } = present();
    const marked = new Set(working.nodes.filter((n) => n.data?.proposed).map((n) => n.id));
    const needed = marked.size > 0 || working.edges.some((e) => e.data?.proposed);
    if (needed && !panel.proposedShown) panel.aside.insertBefore(panel.proposedPart, panel.form);
    if (!needed && panel.proposedShown) panel.proposedPart.remove();
    panel.proposedShown = needed;
    offer(panel.confirmSelected, selectedIds().some((id) => marked.has(id)));
    offer(panel.confirmAll, needed);
  }

  /** Keep is offered once something changed, while the last check answered with no broken rule and no refusal of the record check
   *  (REQ-GA-062; D-656) */
  const keepOffered = () => viewer.liveReachable() && session.changedOnce && !session.pending && !session.checkProblem && session.report.length === 0 && !session.refused;

  /** the connection form's ends: exactly the working copy's steps (REQ-GA-060), a chosen end kept while it is there */
  function renderEnds(working) {
    const ids = working.nodes.map((n) => n.id);
    for (const end of [panel.from, panel.to]) {
      const kept = ids.includes(end.value) ? end.value : ids[0] ?? '';
      end.replaceChildren(...ids.map((id) => option(el, id, id)));
      end.value = kept;
    }
    renderRelations();
  }

  function changeItem(e, i) {
    const n = String(i + 1);
    const reason = el('input', { type: 'text', 'data-reason': n, 'aria-label': `reason for change ${n}`, placeholder: 'reason (optional)' });
    reason.value = session.reasons[i] ?? '';
    reason.addEventListener('change', () => { session.reasons[i] = reason.value; });
    return el('li', { 'data-change': n }, `${WORDS[e.op] ?? e.op} ${e.target}${ends(e)} `, reason);
  }

  /** the form of the selected step or connection, from the profile (REQ-GA-072 to 077); built again only when the selection or the working
   *  copy changes, so a refused value stays visible with its reason */
  function renderForm() {
    const { step, connection } = session.selected;
    const what = step ? 'step' : 'connection';
    const item = step ? present().working.nodes.find((n) => n.id === step) : present().working.edges.find((e) => e.id === connection);
    if (!item) {
      panel.form.replaceChildren(el('h3', {}, 'Form'), el('p', { class: 'hint' }, 'Select a step or a connection to change it.'));
      return;
    }
    const profile = step ? typed() : { ...typed(), connection_fields: connectionFields(typed(), present().working, item.from, item.to) };
    panel.form.replaceChildren(...itemForm(el, { what, item, profile, lists: session.lists,
      apply: (data) => apply(changeData(present().working, what, item.id, data)),
      remove: () => (step ? controller.removeStep(step) : controller.removeConnection(connection)) }));
  }

  // ---- changes, checks, Keep

  /** a change of the working copy: one undo step with its entries; what could be redone, and its reasons, are dropped (REQ-GA-063) */
  async function apply(result) {
    if (!result) return;
    const { entries } = present();
    session.reasons.length = Math.min(session.reasons.length, entries.length);
    session.history = push(session.history, { working: result.graph, entries: [...entries, ...result.entries] });
    session.changedOnce = true;
    await redrawAndCheck();
    return result.id;
  }

  async function redrawAndCheck() {
    viewer.drawWorking(present().working);
    const s = session;
    s.seq += 1;
    const mine = s.seq;
    s.pending = true;
    render();
    renderForm();
    let report = null;
    let refused = null;
    let problem = '';
    try {
      ({ rules: report, refused = null } = await api.check(s.id, present().working));
    } catch (err) {
      problem = `The rules could not be checked (${err?.code ?? err?.status ?? 'no answer'}); Keep waits for a check.`;
    }
    if (session !== s || mine !== s.seq) return;       // a newer change is being checked (REQ-GA-061)
    s.pending = false;
    s.checkProblem = problem;
    if (report) {
      s.report = report;
      s.refused = refused;
      s.checked = true;
    }
    render();
  }

  /** the warning of a document with instruction-like text: its passages as text, one line each; resolves when the owner closes it */
  function warn(passages) {
    const close = button('build-warning-close', 'Close');
    close.setAttribute('data-build-warning-close', '');
    const warning = el('div', { 'data-build-warning': '', class: 'build-warning', role: 'alert' },
      el('p', {}, 'The document holds text that looks like instructions. It is only data; nothing in it was followed. The proposals are marked proposed.'),
      el('ul', {}, ...passages.map((text) => el('li', {}, text))), close);
    build.result.replaceChildren(warning);
    return new Promise((resolve) => close.addEventListener('click', () => { warning.remove(); resolve(); }));
  }

  /** the numbers, the reasons, the limit, the unmeasured kinds, and the refused proposals in a list that starts closed (REQ-GA-204, 208) */
  function showSummary(record) {
    const refused = record.refused ?? [];
    const limit = record.limit ? `${record.limit.which} (${record.limit.chunks_not_read} parts not read)` : 'none';
    const row = (r) => el('tr', {}, ...[r.kind, r.text, r.passage, r.reason].map((text) => el('td', {}, String(text ?? ''))));
    build.result.replaceChildren(
      el('p', { 'data-build-summary': '' }, `saved ${(record.proposals ?? []).length}, refused ${refused.length}`),
      el('p', { 'data-build-reasons': '' }, `reasons: ${reasonsOf(refused)}`),
      el('p', { 'data-build-limit': '' }, `limit: ${limit}`),
      el('p', { 'data-build-unmeasured': '' }, `unmeasured: ${(record.unmeasured ?? []).join(', ') || 'none'}`),
      el('details', { 'data-build-refused': '' }, el('summary', {}, `refused proposals (${refused.length})`), el('table', {}, ...refused.map(row))));
  }

  /** the words for a refused keep or restore (REQ-GA-066, 067) */
  function refusal(what, err) {
    const d = err?.detail ?? {};
    if (err?.code === 'conflict') return `The graph changed to version ${d.current} meanwhile. Nothing was kept; your changes are still here.`;
    if (err?.code === 'rules_broken') return `${what} was refused: ${(d.rules ?? []).map(ruleText).join('; ')}`;
    if (err?.code === 'refused') return `${what} was refused by the check ${d.rule}: ${d.detail ?? ''}`;
    if (err?.code === 'not_editable') return `${what} was refused: ${d.reason ?? ''}`;
    if (err?.code === 'unknown_kind') return `${what} was refused: ${kindsAnswer?.unknown_reason ?? ''} (${d.kind})`;
    return `${what} did not work (${err?.code ?? err?.status ?? 'no answer'}).`;
  }

  function endSession(redraw) {
    session = null;
    copyStepId = null;     // the redraw after a session clears the selection
    panel?.aside.remove();
    panel = null;
    root.classList.remove('editing');
    hint.remove();
    undoButton.hidden = true;
    redoButton.hidden = true;
    if (redraw) viewer.drawWorking(null);
    showOffers();
  }

  const entriesSent = () => present().entries.map((e, i) => ({ ...e, reason: session.reasons[i]?.trim() || null }));

  const controller = {
    /** an editing session on the shown current version of an editable kind, with empty inputs (REQ-GA-056); resolves once the start check
     *  of the stored graph answered (REQ-GA-090) */
    async edit() {
      if (!owner || session || !opened || opened.version !== opened.current || !viewer.liveReachable()) return;
      const { editable, profile } = profileOf(await theKinds(), kindOf(opened.graph));
      if (!editable || session) return;
      const graph = opened.graph;
      const [lists, sources] = await Promise.all([theLists(profile), copySources(profile, graph)]);
      if (session) return;
      watchUnload();
      session = { id: graph.id, version: opened.version, profile, lists, copySources: sources,
        history: start({ working: workingCopy(graph, profile), entries: [] }), reasons: [], report: [], refused: null, checked: false,
        pending: false, checkProblem: '', message: '', changedOnce: false, seq: 0, selected: {} };
      panel = buildPanel(profile);
      root.insertBefore(panel.aside, picture.nextElementSibling);
      root.classList.add('editing');
      leftColumn.insertBefore(hint, leftColumn.children[1] ?? null);
      undoButton.hidden = false;
      redoButton.hidden = false;
      actionMessage.textContent = '';
      showOffers();
      await redrawAndCheck();
    },
    /** a step of a profile type with its start content and a free ID; resolves to the ID (REQ-GA-057) */
    async addStep(type) { return session ? apply(addStep(present().working, type, typed())) : undefined; },
    /** REQ-GA-058 */
    async removeStep(id) { if (session) await apply(removeStep(present().working, id)); },
    async removeConnection(id) { if (session) await apply(removeConnection(present().working, id)); },
    /** the connection form with both ends filled, as a drag does (REQ-GA-059); its own Add or Cancel finishes it */
    async connect(from, to) {
      if (!session) return;
      panel.from.value = from;
      panel.to.value = to;
      renderRelations();
      panel.from.focus?.();
    },
    /** copies categories (IDs or names) and relations (names) of another graph into the working copy's header as one change; what the
     *  header already has is named (REQ-GA-051, A-230 note); resolves after the drawing and the check */
    async copyDefinitions(fromGraphId, categoryIds, relationNames) {
      if (!session || !fromHeader(session.profile)) return;
      const s = session;
      let source;
      try {
        source = (await api.readGraph(fromGraphId)).graph;
      } catch (err) {
        if (session === s) panel.header.message.textContent = `${fromGraphId} could not be read (${err?.code ?? err?.status ?? 'no answer'}).`;
        return;
      }
      if (session !== s) return;
      const copied = copyDefinitions(present().working, source, categoryIds, relationNames);
      panel.header.message.textContent = [copied.present.length ? `Already in this graph: ${copied.present.join(', ')}.` : '',
        copied.missing.length ? `Not in ${fromGraphId}: ${copied.missing.join(', ')}.` : '',
        copied.brought.length ? `Brought along for the relations: ${copied.brought.join(', ')}.` : '',
        ...copied.clashes.map((c) => `Not brought along: ${c.id}, this graph has the name ${c.name} as ${c.as}.`)].filter(Boolean).join(' ');
      if (copied.entries.length) await apply(copied);
    },
    /** selects steps as the picture's selection does: one shows its panel, several the left column's count (REQ-GA-201) */
    async select(ids) { await viewer.selectSteps(ids); },
    /** removes the proposed mark of the selected steps in the working copy; Keep writes it (REQ-GA-201) */
    async confirmSelected() { if (session) await apply(confirmProposed(present().working, selectedIds())); },
    /** asks with the number first, then removes the mark of every item (REQ-GA-207) */
    async confirmAllProposed() {
      if (!session) return;
      const { working } = present();
      const n = proposedCount(working);
      const links = working.edges.filter((e) => e.data?.proposed).length;      // only connections marked: between items confirmed before (REQ-GA-209)
      const question = n > 0 ? `Confirm all ${n} proposed items?` : links > 0 ? `Confirm all ${links} proposed connections?` : null;
      if (question && (await confirmAll(question))) await apply(confirmProposed(working));
    },
    /** the chosen file to the build route with the open graph and the model, the run asked for until it ends; then the warning if the text
     *  holds instruction-like passages, the summary, and the new version (REQ-GA-202 to 204, 208) */
    async build() {
      if (!owner || !opened || running || (session && present().entries.length > 0)) return;
      const file = build.file.files?.[0];
      build.message.textContent = '';
      if (!file) {
        build.message.textContent = 'Choose a file first.';
        return;
      }
      build.result.replaceChildren();
      running = true;
      showBuild();
      let answer;
      try {
        const { run } = await api.buildStart(file, opened.graph.id, build.model.value);
        for (;;) {
          answer = await api.buildResult(run);
          if (answer.state !== 'running') break;
          await new Promise((resolve) => { setTimeout(resolve, POLL_MS); });
        }
      } catch (err) {
        build.message.textContent = `The build did not start (${err?.code ?? err?.status ?? 'no answer'}${err?.detail?.detail ? `: ${err.detail.detail}` : ''}).`;
        return;
      } finally {
        running = false;
        showBuild();
      }
      if (answer.state !== 'done') {
        build.message.textContent = `The build failed: ${answer.error ?? 'no reason given'}.`;
        return;
      }
      const record = answer.result;
      // the warning comes first and the new version only after the owner closed it (REQ-GA-203)
      if (record.flag?.found) await warn(record.flag.passages ?? []);
      showSummary(record);
      await viewer.reopen();
    },
    /** REQ-GA-063 */
    async undo() {
      if (!session || !canUndo(session.history)) return;
      session.history = undone(session.history);
      await redrawAndCheck();
    },
    async redo() {
      if (!session || !canRedo(session.history)) return;
      session.history = redone(session.history);
      await redrawAndCheck();
    },
    /** the working copy with the opened version and the entries (REQ-GA-065); a refusal keeps everything (REQ-GA-066, 067) */
    async keep() {
      if (!session || !keepOffered()) return;
      const s = session;
      s.message = '';
      let kept;
      try {
        kept = await api.save(s.id, { graph: present().working, expected_version: s.version, changes: entriesSent() });
      } catch (err) {
        if (session !== s) return;
        // the working copy and the places stay; the band gives the reason, "Try again" brings Keep back (REQ-GA-155, 156)
        if (storeAway(err)) return viewer.storeAway();
        s.message = refusal('Keep', err);
        render();
        return;
      }
      // route 9 has answered, so route 11 knows every kept step; sent before the graph is read again, which would draw the new steps afresh
      const places = viewer.positions();
      endSession(false);
      const failed = await api.saveArrangement(s.id, places).then(() => null, (err) => err);
      await viewer.reopen();
      // after the reading, which empties the band; one line only: a failure goes before the note that the copy lags
      if (failed) failedSave(failed);
      else if (keptLine(kept)) viewer.say(keptLine(kept));
    },
    /** one route 11 request with the places of every drawn step; said in the band (REQ-GA-141, 142, 045) */
    async saveArrangement() {
      if (saveArrangement.hidden || saving) return;
      saving = true;
      try {
        const { saved } = await api.saveArrangement(opened.graph.id, viewer.positions());
        viewer.say(`Arrangement saved: ${saved} places.`);
      } catch (err) {
        failedSave(err);
      } finally {
        saving = false;
      }
    },
    /** leaves the session, after asking when changes are not kept (REQ-GA-068) */
    async discard() {
      if (session && (await mayDrop())) endSession(true);
    },
    /** restores a version outside an editing session and shows the new current version (REQ-GA-067, 070, 071) */
    async restore(version) {
      if (!owner || session || !opened || restoring) return;
      actionMessage.textContent = '';
      restoring = true;
      try {
        await api.restore(opened.graph.id, version, null);
      } catch (err) {
        if (storeAway(err)) viewer.storeAway();
        else actionMessage.textContent = refusal('Restore', err);
        return;
      } finally {
        restoring = false;
      }
      await viewer.reopen();
    },
    /** read-only: {editing, working, entries, canUndo, canRedo} */
    state() {
      if (!session) return { editing: false, working: null, entries: [], canUndo: false, canRedo: false };
      return { editing: true, working: structuredClone(present().working), entries: entriesSent(), canUndo: canUndo(session.history), canRedo: canRedo(session.history) };
    },
  };

  viewer.onOpened((answer) => {
    if (opened?.graph.id !== answer.graph.id) historyItems = new Map();   // entries drawn again later replace theirs, by version
    opened = answer;
    copyStepId = null;
    // route 3 again only when another graph is opened, not for each version shown, so a playback sends only the reads it needs (REQ-GA-126)
    if (!listed || listed !== answer.graph.id) {
      listed = answer.graph.id;
      api.listGraphs().then((list) => { graphList = list; copyKey = ''; showCopy(); }, () => {});
    }
    if (session) endSession(false);       // the guard let the viewer go on, or Keep read the graph again
    actionMessage.textContent = '';
    showOffers();
  });
  viewer.decorateHistory((item, version, current) => {
    historyItems.set(version, { item, current });
    showRestoreButtons();
  });
  viewer.onPlayed(() => showSave());
  viewer.onLive(() => showOffers());      // the live store answers or not (REQ-GA-153, 156)
  viewer.onSelection((selected) => {
    copyStepId = selected.step ?? null;
    showCopy();
    if (!session) return;
    session.selected = selected;
    renderForm();
    renderProposed();
  });
  viewer.onConnect(({ from, to }) => controller.connect(from, to));
  viewer.guardLeaving(() => (restoring ? false : mayDrop()));
  editButton.addEventListener('click', () => controller.edit());
  undoButton.addEventListener('click', () => controller.undo());
  redoButton.addEventListener('click', () => controller.redo());
  build.start.addEventListener('click', () => controller.build());
  copy.target.addEventListener('change', () => offer(copy.go, copy.target.value !== ''));
  copy.go.addEventListener('click', () => copyStepOut());
  saveArrangement.addEventListener('click', () => controller.saveArrangement());
  restoreShown.addEventListener('click', () => controller.restore(opened.version));
  installForOwner();
  return controller;
}
