// The editor of the graph app (N-5, G-V4.EDIT, page-interface-note.md): added to a viewer through its editor interface (section 2), it puts
// Edit, Undo and Redo into the actions row and, while an editing session runs, the side panel right of the picture. The working copy lives
// only here until Keep (HR-004): every change is checked by route 8 (REQ-GA-061), Keep sends it with the opened version and the session's
// entries (REQ-GA-065), and a conflict or refusal loses nothing (REQ-GA-066, 067). Discard and leaving ask first (REQ-GA-068, 069). Every text
// from the store or the owner goes in as text, never as markup.
import { profileOf, workingCopy, addStep, removeStep, removeConnection, addConnection, changeData, fieldText, fieldValue } from './edit-model.js';
import { start, push, undo as undone, redo as redone, canUndo, canRedo } from './undo-stack.js';

const KEEP_NOTE = 'Fix the rules above to keep';
const WORDS = { add_step: 'added step', remove_step: 'removed step', change_step: 'changed step', add_connection: 'added connection',
  remove_connection: 'removed connection', change_connection: 'changed connection' };
const changes = (n) => `${n} change${n === 1 ? '' : 's'}`;
const ruleText = (r) => `${r.rule}: ${r.text} (${(r.parts ?? []).join(', ')})`;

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

  const editButton = button('edit-start', 'Edit');
  const undoButton = button('edit-undo', 'Undo');
  const redoButton = button('edit-redo', 'Redo');
  const actionMessage = el('p', { class: 'edit-message', role: 'alert' });
  const hint = el('p', { 'data-edit-hint': '', class: 'hint' }, 'The form is in the side panel on the right.');
  offer(editButton, false);
  undoButton.hidden = true;
  redoButton.hidden = true;
  // the [data-later=EDIT] line stays: VIEW's protected TC-GA-033 asks for it, page-interface-note.md section 3 says it goes (open question, T-04 log)
  actionsRow.append(editButton, undoButton, redoButton, actionMessage);
  const confirm = confirmation();

  let kinds = null;        // the promise of the kinds answer (route 12), read once
  let kindsAnswer = null;
  let opened = null;       // the read answer of the version shown
  let session = null;      // the editing session: see edit()
  let panel = null;        // the side panel's elements while a session runs
  let unloadWatched = false;
  const present = () => session.history.present;

  function theKinds() {
    kinds ??= api.kinds().then((answer) => (kindsAnswer = answer), () => { kinds = null; return null; });
    return kinds;
  }

  async function showEditOffer() {
    const answer = await theKinds();
    offer(editButton, Boolean(opened) && !session && opened.version === opened.current && profileOf(answer, opened.graph.kind).editable);
  }

  /** the in-page confirmation (REQ-GA-068, 069): ask(question) resolves to true on Yes, false on No or Escape */
  function confirmation() {
    const question = el('p', { class: 'confirm-question' });
    const yes = el('button', { type: 'button', 'data-confirm-yes': '' }, 'Yes');
    const no = el('button', { type: 'button', 'data-confirm-no': '' }, 'No');
    const dialog = el('dialog', { 'data-confirm': '', class: 'confirm' }, question, el('div', { class: 'confirm-buttons' }, yes, no));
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
    addType.append(...(profile.node_types ?? []).map((t) => el('option', { value: t.type }, t.name ?? t.type)));
    addType.value = profile.node_types?.[0]?.type ?? '';
    [p.from, p.fromLabel] = choice({ 'data-connect': 'from' }, 'From');
    [p.to, p.toLabel] = choice({ 'data-connect': 'to' }, 'To');
    p.fields = (profile.connection_fields ?? []).map((f) => control(f, '', { 'data-connect-field': f.name }));
    p.keep = button('edit-keep', 'Keep');
    p.keepPart = part('keep', p.keep);
    p.aside = el('aside', { 'data-area': 'side-panel', 'aria-label': 'Editing', class: 'area side-panel' }, el('h2', {}, 'Editing'),
      part('rules', el('h3', {}, 'Rules'), p.rules),
      part('add-step', el('h3', {}, 'Add a step'), addLabel, button('add-step', 'Add step')),
      part('connect', el('h3', {}, 'Connect'), p.fromLabel, p.toLabel, ...p.fields.map((f) => f.label), button('connect-add', 'Add connection'), button('connect-cancel', 'Cancel')),
      p.form,
      part('changes', el('h3', {}, 'Changes'), p.changes),
      p.keepPart,
      part('discard', button('edit-discard', 'Discard')));
    p.keepPart.append(p.message);
    const on = (id, fn) => p.aside.querySelector(`#${id}`).addEventListener('click', fn);
    on('add-step', () => controller.addStep(addType.value));
    on('connect-add', () => addTheConnection());
    on('connect-cancel', () => resetConnect());
    on('edit-keep', () => controller.keep());
    on('edit-discard', () => controller.discard());
    return p;
  }

  /** a field of the profile as an input (text, number), a select (choice) or a textarea (json), inside its label */
  function control(field, text, attrs) {
    const tag = field.input === 'json' ? 'textarea' : field.input === 'choice' ? 'select' : 'input';
    const input = el(tag, attrs);
    if (tag === 'input') input.setAttribute('type', 'text');
    if (tag === 'select') {
      const options = [...(field.options ?? [''])];
      if (!options.includes(text)) options.push(text);
      input.append(...options.map((o) => el('option', { value: o }, o)));
    }
    input.value = text;
    return { input, label: el('label', {}, `${field.label ?? field.name} `, input) };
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
  }

  function render() {
    const { working, entries } = present();
    const report = session.report;
    panel.rules.replaceChildren(...(report.length ? report.map((r) => el('li', { 'data-rule': r.rule }, ruleText(r)))
      : [el('li', { 'data-rules-ok': '' }, 'No rule is broken.')]));
    renderEnds(working);
    panel.changes.replaceChildren(...entries.map((e, i) => changeItem(e, i)));
    offer(panel.keep, keepOffered());
    panel.keepPart.querySelector('[data-keep-note]')?.remove();
    if (report.length) panel.keepPart.insertBefore(el('p', { 'data-keep-note': '' }, KEEP_NOTE), panel.message);
    panel.message.textContent = [session.message, session.checkProblem].filter(Boolean).join(' ');
    offer(undoButton, canUndo(session.history));
    offer(redoButton, canRedo(session.history));
    renderForm();
  }

  /** Keep is offered once something changed, while the last check answered with no broken rule (REQ-GA-062) */
  const keepOffered = () => session.changedOnce && !session.pending && !session.checkProblem && session.report.length === 0;

  /** the connection form's ends: exactly the working copy's steps (REQ-GA-060), a chosen end kept while it is there */
  function renderEnds(working) {
    const ids = working.nodes.map((n) => n.id);
    for (const end of [panel.from, panel.to]) {
      const kept = ids.includes(end.value) ? end.value : ids[0] ?? '';
      end.replaceChildren(...ids.map((id) => el('option', { value: id }, id)));
      end.value = kept;
    }
  }

  function changeItem(e, i) {
    const n = String(i + 1);
    const reason = el('input', { type: 'text', 'data-reason': n, 'aria-label': `reason for change ${n}`, placeholder: 'reason (optional)' });
    reason.value = session.reasons[i] ?? '';
    reason.addEventListener('change', () => { session.reasons[i] = reason.value; });
    return el('li', { 'data-change': n }, `${WORDS[e.op] ?? e.op} ${e.target} `, reason);
  }

  /** the form of the selected step or connection: its fields from the profile, applied on change (REQ-GA-060; T-05 completes it) */
  function renderForm() {
    const { step, connection } = session.selected;
    const what = step ? 'step' : 'connection';
    const item = step ? present().working.nodes.find((n) => n.id === step) : present().working.edges.find((e) => e.id === connection);
    if (!item) {
      panel.form.replaceChildren(el('h3', {}, 'Form'), el('p', { class: 'hint' }, 'Select a step or a connection to change it.'));
      return;
    }
    const fields = step ? session.profile.node_types?.find((t) => t.type === item.data?.type)?.fields ?? [] : session.profile.connection_fields ?? [];
    const remove = el('button', { type: 'button' }, `Remove ${what}`);
    remove.addEventListener('click', () => (step ? controller.removeStep(step) : controller.removeConnection(connection)));
    panel.form.replaceChildren(el('h3', {}, `${what} ${item.id}`), ...fields.map((f) => formField(f, what, item)), remove);
  }

  function formField(field, what, item) {
    const { input, label } = control(field, fieldText(field, item.data ?? {}), { 'data-form-field': field.name });
    const error = el('span', { 'data-form-error': field.name, class: 'form-error' });
    input.addEventListener('change', () => {
      const typed = fieldValue(field, item.data ?? {}, String(input.value));
      error.textContent = typed.error ?? '';
      if (!typed.error) apply(changeData(present().working, what, item.id, typed.data));
    });
    return el('div', { class: 'form-field' }, label, error);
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
    let report = null;
    let problem = '';
    try {
      report = (await api.check(s.id, present().working)).rules;
    } catch (err) {
      problem = `The rules could not be checked (${err?.code ?? err?.status ?? 'no answer'}); Keep waits for a check.`;
    }
    if (session !== s || mine !== s.seq) return;       // a newer change is being checked (REQ-GA-061)
    s.pending = false;
    s.checkProblem = problem;
    if (report) s.report = report;
    render();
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
    panel?.aside.remove();
    panel = null;
    hint.remove();
    undoButton.hidden = true;
    redoButton.hidden = true;
    if (redraw) viewer.drawWorking(null);
    showEditOffer();
  }

  const entriesSent = () => present().entries.map((e, i) => ({ ...e, reason: session.reasons[i]?.trim() || null }));

  const controller = {
    /** an editing session on the shown current version of an editable kind, with empty inputs (REQ-GA-056) */
    async edit() {
      if (session || !opened || opened.version !== opened.current) return;
      const { editable, profile } = profileOf(await theKinds(), opened.graph.kind);
      if (!editable || session) return;
      watchUnload();
      session = { id: opened.graph.id, version: opened.version, profile, history: start({ working: workingCopy(opened.graph), entries: [] }),
        reasons: [], report: [], pending: false, checkProblem: '', message: '', changedOnce: false, seq: 0, selected: {} };
      panel = buildPanel(profile);
      picture.parentElement.insertBefore(panel.aside, picture.nextElementSibling);
      leftColumn.insertBefore(hint, leftColumn.children[1] ?? null);
      offer(editButton, false);
      undoButton.hidden = false;
      redoButton.hidden = false;
      actionMessage.textContent = '';
      viewer.drawWorking(present().working);
      render();
    },
    /** a step of a profile type with its start content and a free ID; resolves to the ID (REQ-GA-057) */
    async addStep(type) { return session ? apply(addStep(present().working, type, session.profile)) : undefined; },
    /** REQ-GA-058 */
    async removeStep(id) { if (session) await apply(removeStep(present().working, id)); },
    async removeConnection(id) { if (session) await apply(removeConnection(present().working, id)); },
    /** the connection form with both ends filled, as a drag does (REQ-GA-059); its own Add or Cancel finishes it */
    async connect(from, to) {
      if (!session) return;
      panel.from.value = from;
      panel.to.value = to;
      panel.from.focus?.();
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
      try {
        await api.save(s.id, { graph: present().working, expected_version: s.version, changes: entriesSent() });
      } catch (err) {
        if (session !== s) return;
        s.message = refusal('Keep', err);
        render();
        return;
      }
      endSession(false);
      await viewer.reopen();
    },
    /** leaves the session, after asking when changes are not kept (REQ-GA-068) */
    async discard() {
      if (session && (await mayDrop())) endSession(true);
    },
    /** restores a version outside an editing session and shows the new current version (REQ-GA-067; T-05 offers it) */
    async restore(version) {
      if (session || !opened) return;
      actionMessage.textContent = '';
      try {
        await api.restore(opened.graph.id, version, null);
      } catch (err) {
        actionMessage.textContent = refusal('Restore', err);
        return;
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
    opened = answer;
    if (session) endSession(false);       // the guard let the viewer go on, or Keep read the graph again
    actionMessage.textContent = '';
    showEditOffer();
  });
  viewer.onSelection((selected) => {
    if (!session) return;
    session.selected = selected;
    renderForm();
  });
  viewer.onConnect(({ from, to }) => controller.connect(from, to));
  viewer.guardLeaving(mayDrop);
  editButton.addEventListener('click', () => controller.edit());
  undoButton.addEventListener('click', () => controller.undo());
  redoButton.addEventListener('click', () => controller.redo());
  return controller;
}
