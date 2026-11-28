// PROTOTYPE round 05 CP24 (G-V4.EDIT, D-609): the editor placed in VIEW's frame, in one of two layouts behind a prototype switch.
//   A "in place": the actions row holds Edit, add step, connect, Undo, Redo, Keep, Discard, Save arrangement, Restore; in edit mode the left
//     column holds the rule report on top, the form, and the changes to keep below (the step list stays under them, the keyboard path to steps).
//   B "side panel": in edit mode a third column right of the picture holds rule report, add step, connect, form, changes, Keep and Discard;
//     the actions row keeps Edit, Undo, Redo, Save arrangement, Restore; the left column stays read-only.
// The controls are made once and only moved between the areas, so switching the layout keeps the working copy, the form and the undo history.
// The editing itself is round 05/06's (edit-model.js, edit-panel.js, undo-stack.js, change-log.js); no kind of graph is named here (FR-92).
import { addStep, removeStep, changeStep, addConnection, removeConnection, changeConnection, profileFor, relationsBetween, headerOf, setHeader,
  copyDefinitions, nodeTypes } from './edit-model.js';
import { renderStepEditor, renderConnectionEditor, renderHeaderEditor } from './edit-panel.js';
import * as hist from './undo-stack.js';
import { sessionChanges, withReasons, changeKey, describeChange } from './change-log.js';

export const LAYOUTS = { A: 'A in place', B: 'B side panel' };

export function createEditor({ document, viewer, api, layout = 'A', onLayout = () => {} }) {
  const hooks = viewer.hooks;
  const { root, actionsRow, leftColumn, selection, status } = hooks.areas;
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  };
  const button = (id, text) => el('button', { id, type: 'button' }, text);
  const offer = (b, on) => (on ? b.removeAttribute('disabled') : b.setAttribute('disabled', ''));
  const option = (value, text) => { const o = el('option', { value }, text ?? value); o.value = value; return o; };

  // the controls, made once
  const editToggle = button('edit-toggle', 'Edit this graph');
  const editReason = el('span', { id: 'edit-reason', class: 'edit-reason' });
  const undoButton = button('undo', 'Undo');
  const redoButton = button('redo', 'Redo');
  const keepButton = button('keep', 'Keep');
  const discardButton = button('discard', 'Discard');
  const saveArrButton = button('save-arr', 'Save arrangement');
  const restoreButton = button('restore', 'Restore this version');
  const newName = el('input', { id: 'new-name', 'aria-label': 'name of the new step', placeholder: 'new step name' });
  const newKind = el('select', { id: 'new-kind', 'aria-label': 'kind of the new step' });
  const addStepButton = button('add-step', 'Add step');
  const addGroup = el('div', { class: 'edit-group', role: 'group', 'aria-label': 'add a step', 'data-edit': 'add-step' }, newName, newKind, addStepButton);
  const connFrom = el('select', { id: 'conn-from', 'aria-label': 'connection from' });
  const connTo = el('select', { id: 'conn-to', 'aria-label': 'connection to' });
  const connRoleLabel = el('span', { id: 'conn-role-label' });
  const connRole = el('select', { id: 'conn-role', 'aria-label': 'kind of connection' });
  const connText = el('input', { id: 'conn-text' });
  const connTextLabel = el('span', { id: 'conn-text-label' });
  const connTextWrap = el('label', { id: 'conn-text-wrap' }, connTextLabel, connText);
  const addConnButton = button('add-conn', 'Connect');
  const connGroup = el('div', { class: 'edit-group', role: 'group', 'aria-label': 'connect two steps', 'data-edit': 'connect' },
    connFrom, el('span', {}, '→'), connTo, el('label', {}, connRoleLabel, connRole), connTextWrap, addConnButton);
  const headerButton = button('edit-header', 'Categories and relations');
  const rules = el('ul', { id: 'rules', class: 'rules', 'aria-label': 'broken rules of the working copy' });
  const editNote = el('p', { id: 'edit-note', class: 'edit-note', role: 'status' });
  const undoNote = el('span', { id: 'undo-note', class: 'undo-note' });
  const detail = el('div', { id: 'detail', class: 'detail' });
  const changes = el('ol', { id: 'session-changes', class: 'session-changes', 'aria-label': 'changes to keep' });
  const reportBox = el('section', { class: 'edit-box', 'data-edit': 'rules', 'aria-label': 'rule report' }, el('h3', {}, 'Rules'), editNote, rules);
  const formBox = el('section', { class: 'edit-box', 'data-edit': 'form', 'aria-label': 'form' }, el('h3', {}, 'Form'), detail);
  const changesBox = el('section', { class: 'edit-box', 'data-edit': 'changes', 'aria-label': 'changes to keep' }, el('h3', {}, 'Changes to keep'), undoNote, changes);
  const leftEdit = el('div', { class: 'left-edit', 'data-left-edit': '' });       // A: the editing part of the left column
  const sidePanel = el('aside', { 'data-area': 'edit-panel', 'aria-label': 'Editing', class: 'area edit-panel' }, el('h2', {}, 'Editing'));
  const sideKeep = el('div', { class: 'edit-buttons' });
  const switchBox = el('select', { id: 'layout-switch', 'aria-label': 'prototype: layout of the editing panel' }, ...Object.entries(LAYOUTS).map(([k, t]) => option(k, t)));
  const switchLabel = el('label', { class: 'layout-switch' }, 'Prototype layout ', switchBox);
  const actions = el('div', { class: 'actions', role: 'toolbar', 'aria-label': 'editing actions' });

  let me = { owner: false };
  let kindsAnswer = null;
  let tools = [];
  let graphs = [];
  let editing = false;
  let draft = null;
  let history = null;
  let reasons = new Map();
  let shownLayout = LAYOUTS[layout] ? layout : 'A';

  const shown = () => hooks.shown();
  const kindInfo = () => profileFor(kindsAnswer, editing && draft ? draft : shown()?.graph);
  const note = (text) => { editNote.textContent = text; };
  const say = (text) => { status.textContent = text; };
  const graphBody = () => ({ nodes: draft.nodes, edges: draft.edges, ...headerOf(draft) });

  /** moves the controls into the areas of the chosen layout; nothing is made again */
  function place() {
    const later = actionsRow.querySelector('[data-later=EDIT]');
    later?.remove();
    if (!actions.isConnected) actionsRow.append(actions);
    root.classList.toggle('layout-a', shownLayout === 'A');
    root.classList.toggle('layout-b', shownLayout === 'B');
    root.classList.toggle('editing', editing);
    if (shownLayout === 'A') {
      actions.replaceChildren(editToggle, editReason, addGroup, connGroup, headerButton, undoButton, redoButton, keepButton, discardButton, saveArrButton, restoreButton, switchLabel);
      leftEdit.replaceChildren(reportBox, formBox, changesBox);
      if (!leftEdit.isConnected) leftColumn.insertBefore(leftEdit, selection);
      sidePanel.remove();
    } else {
      actions.replaceChildren(editToggle, editReason, undoButton, redoButton, saveArrButton, restoreButton, switchLabel);
      sideKeep.replaceChildren(keepButton, discardButton);
      sidePanel.replaceChildren(el('h2', {}, 'Editing'), reportBox, el('h3', {}, 'Add a step'), addGroup, el('h3', {}, 'Connect'), connGroup, headerButton, formBox, changesBox, sideKeep);
      if (!sidePanel.isConnected) root.insertBefore(sidePanel, actionsRow);      // Tab order: picture, the panel, then the actions row (the grid places it right)
      leftEdit.remove();
    }
    showState();
  }

  /** which controls are seen and offered, from the state */
  function showState() {
    const s = shown();
    const info = s ? kindInfo() : { editable: false };
    const current = s && s.version === s.current;
    editToggle.hidden = !me.owner || editing;
    offer(editToggle, Boolean(s) && info.editable && current);
    editReason.textContent = !me.owner || editing || !s ? '' : !info.editable ? info.reason : !current ? 'Only the current version can be edited.' : '';
    for (const b of [addGroup, connGroup, keepButton, discardButton, undoButton, redoButton]) b.hidden = !editing;
    headerButton.hidden = !editing || kindInfo().profile?.types_from !== 'header';
    leftEdit.hidden = !editing;
    sidePanel.hidden = !editing;
    selection.hidden = editing && shownLayout === 'A';
    saveArrButton.hidden = !me.owner;
    offer(saveArrButton, Boolean(s));
    restoreButton.hidden = !me.owner || editing || !s || current || !info.editable;
    if (history) {
      offer(undoButton, hist.canUndo(history));
      offer(redoButton, hist.canRedo(history));
      undoNote.textContent = hist.note(history);
    }
    root.classList.toggle('editing', editing);
  }

  function fillChoices(profile) {
    newKind.replaceChildren(...nodeTypes(profile).map((t) => option(t.type, t.name)));
    const role = (profile?.connection_fields ?? []).find((f) => f.input === 'choice' && (f.options || f.list === 'relations'));
    connRoleLabel.textContent = role ? `${role.label} ` : '';
    connRole.hidden = !role;
    connRole.dataset.field = role ? role.name : '';
    connRole.replaceChildren(...(role?.options ?? []).map((v) => option(v, v || '(none)')));
    const text = (profile?.connection_fields ?? []).find((f) => f.input === 'text');
    connTextWrap.hidden = !text;
    connTextLabel.textContent = text ? `${text.label} ` : '';
    connText.setAttribute('aria-label', text ? text.label : 'text of the connection');
    connText.dataset.field = text ? text.name : '';
  }

  function fillEnds() {
    for (const select of [connFrom, connTo]) {
      const was = select.value;
      select.replaceChildren(...draft.nodes.map((n) => option(n.id)));
      if (draft.nodes.some((n) => n.id === was)) select.value = was;
    }
    fillRelations();
  }

  // round 06 CP28: a relation list offers only the relations allowed between the two chosen steps
  function fillRelations() {
    const role = (kindInfo().profile?.connection_fields ?? []).find((f) => f.list === 'relations');
    if (!role || !draft) { offer(addConnButton, Boolean(draft?.nodes.length)); return; }
    const allowed = relationsBetween(draft, connFrom.value, connTo.value);
    connRole.replaceChildren(...allowed.map((v) => option(v)));
    offer(addConnButton, allowed.length > 0);
    addConnButton.title = allowed.length ? '' : 'No relation of this graph joins these two kinds of step.';
  }

  function renderChanges() {
    changes.replaceChildren(...sessionChanges(history).map((c) => {
      const input = el('input', { 'aria-label': `reason for: ${describeChange(c)}`, placeholder: 'reason (optional)' });
      input.value = reasons.get(changeKey(c)) ?? '';
      input.addEventListener('input', () => reasons.set(changeKey(c), input.value));
      return el('li', {}, describeChange(c), ' ', input);
    }));
  }

  function drawDraft() {
    const n = sessionChanges(history).length;
    hooks.drawGraph(draft, `${hooks.openId()} · working copy of version ${shown().version} · ${n} change(s) not kept`);
  }

  async function checkRules() {
    let answer;
    try {
      answer = await api.check(hooks.openId(), graphBody());
    } catch (err) {
      if (err.status === 503) { note('The live store cannot be reached: editing is not possible now.'); offer(keepButton, false); return; }
      note(`The rules could not be asked (${err.status}).`);
      return;
    }
    rules.replaceChildren(...answer.rules.map((r) => el('li', {}, `${r.rule}: ${r.text} (${r.parts.join(', ')})`)));
    offer(keepButton, answer.rules.length === 0 && sessionChanges(history).length > 0);
    note(answer.rules.length ? `${answer.rules.length} broken rule(s): the change cannot be kept yet.` : 'Every rule holds.');
  }

  function change(next) {
    history = hist.push(history, next);
    draft = history.present;
    after();
  }

  function after() {
    fillChoices(kindInfo().profile);
    fillEnds();
    drawDraft();
    renderChanges();
    showState();
    return checkRules();
  }

  function stepForm(step, errors = {}) {
    renderStepEditor(document, detail, step, {
      errors, tools, profile: kindInfo().profile,
      onApply: ({ data, errors: found }) => {
        if (Object.keys(found).length) { stepForm(step, found); return; }
        const r = changeStep(draft, step.id, data);
        if (r.error) note(r.error); else { change(r.graph); stepForm(r.graph.nodes.find((n) => n.id === step.id)); }
      },
      onRemove: () => { change(removeStep(draft, step.id)); detail.replaceChildren(); },
    });
  }

  function connectionForm(link) {
    const p = kindInfo().profile;
    const stored = (link.data ?? {}).relation;
    const allowed = relationsBetween(draft, link.from, link.to);
    const profile = p && { ...p, connection_fields: (p.connection_fields ?? []).map((f) => (f.list === 'relations' ? { ...f, options: [...new Set([...(stored ? [stored] : []), ...allowed])] } : f)) };
    renderConnectionEditor(document, detail, link, {
      profile,
      onApply: (values) => { const r = changeConnection(draft, link.id, values, kindInfo().profile); if (r.error) note(r.error); else change(r.graph); },
      onRemove: () => { change(removeConnection(draft, link.id)); detail.replaceChildren(); },
    });
  }

  function headerForm() {
    const sources = graphs.filter((g) => g.kind === 'context' && g.id !== hooks.openId()).map((g) => g.id);
    renderHeaderEditor(document, detail, headerOf(draft), {
      sources,
      onApply: (text) => { const r = setHeader(draft, text); if (r.error) note(r.error); else { change(r.graph); headerForm(); } },
      onCopy: async (from, cats, rels) => {
        let source;
        try { source = (await api.readGraph(from)).graph; } catch { note(`The graph ${from} could not be read.`); return; }
        const r = copyDefinitions(draft, source, cats, rels);
        if (r.error) note(r.error); else { change(r.graph); headerForm(); }
      },
    });
  }

  /** while editing, a click on a step or connection (picture or step list) opens its form in the layout's form place */
  function picked({ step, connection }) {
    if (!editing) return;
    if (step) { const s = draft.nodes.find((n) => n.id === step); if (s) stepForm(s); return; }
    if (connection) { const c = draft.edges.find((e) => e.id === connection); if (c) connectionForm(c); return; }
    detail.replaceChildren();
  }

  const editor = {
    async start() {
      try {
        [me, kindsAnswer, tools, graphs] = await Promise.all([api.me(), api.kinds(), api.toolbox(), api.listGraphs()]);
      } catch {
        me = { owner: false };
      }
      hooks.onOpened(() => { if (!editing) showState(); });
      place();
    },
    layout: () => shownLayout,
    editing: () => editing,
    draft: () => draft,
    setLayout(name) {
      if (!LAYOUTS[name]) return;
      shownLayout = name;
      switchBox.value = name;
      place();
      onLayout(name);
    },
    async startEdit() {
      const s = shown();
      if (!s || !me.owner) return;
      if (s.version !== s.current) { say('Only the current version can be edited: open the current version first.'); return; }
      const info = kindInfo();
      if (!info.editable) { say(info.reason); return; }
      editing = true;
      draft = JSON.parse(JSON.stringify(s.graph));
      history = hist.create(draft);
      reasons = new Map();
      newName.value = '';
      connText.value = '';            // first look: the source note typed for a context graph stayed as a workflow connection's name
      detail.replaceChildren();
      rules.replaceChildren();
      hooks.onSelect(picked);
      if (shownLayout === 'B') selection.replaceChildren(el('p', { class: 'hint' }, 'Editing: the form is in the panel right of the picture.'));
      await after();
    },
    stopEdit() {
      editing = false;
      draft = null;
      history = null;
      hooks.onSelect(null);
      detail.replaceChildren();
      rules.replaceChildren();
      changes.replaceChildren();
      note('');
      hooks.redraw();
      showState();
    },
    undo() { if (editing && hist.canUndo(history)) { history = hist.undo(history); draft = history.present; after(); } },
    redo() { if (editing && hist.canRedo(history)) { history = hist.redo(history); draft = history.present; after(); } },
    addStep() {
      const r = addStep(draft, newName.value, newKind.value, kindInfo().profile);
      if (r.error) { note(r.error); return; }
      newName.value = '';
      change(r.graph);
      stepForm(r.graph.nodes.at(-1));
    },
    addConnection() {
      const values = { ...(connRole.dataset.field ? { [connRole.dataset.field]: connRole.value } : {}), ...(connText.dataset.field ? { [connText.dataset.field]: connText.value } : {}) };
      const r = addConnection(draft, connFrom.value, connTo.value, values, kindInfo().profile);
      if (r.error) note(r.error); else change(r.graph);
    },
    headerForm,
    async keep() {
      const id = hooks.openId();
      try {
        const body = await api.keep(id, graphBody(), shown().version, withReasons(sessionChanges(history), reasons));
        editor.stopEdit();
        await hooks.reopen();
        graphs = await api.listGraphs();
        say(body.changed ? `Kept as version ${body.version} with ${body.entries} recorded change(s).` : 'Nothing had changed: no new version.');
      } catch (err) {
        if (err.status === 409) note(`The graph changed meanwhile (now version ${err.body.current}). Nothing was overwritten; discard and open it again.`);
        else if (err.status === 422 && err.body.rules) { note('The change breaks a rule and was not kept.'); rules.replaceChildren(...err.body.rules.map((r) => el('li', {}, `${r.rule}: ${r.text} (${r.parts.join(', ')})`))); }
        else if (err.status === 503) note('The live store cannot be reached: nothing was kept.');
        else note(`The change was not kept (${err.status} ${err.code ?? ''}).`);
      }
    },
    async restore() {
      const s = shown();
      if (!s || s.version === s.current) return;
      try {
        const body = await api.restore(hooks.openId(), s.version);
        await hooks.reopen();
        say(`Version ${body.restored} restored as version ${body.version}.`);
      } catch (err) {
        say(err.status === 422 && err.body.rules ? `Version ${s.version} breaks today's rules and was not restored: ${err.body.rules.map((r) => r.rule).join(', ')}.` : `Not restored (${err.status} ${err.code ?? ''}).`);
      }
    },
    async saveArrangement() {
      const id = hooks.openId();
      if (!id) return;
      const positions = {};
      for (const [step, p] of Object.entries(hooks.positions())) positions[step] = { x: Math.round(p.x), y: Math.round(p.y) };
      try {
        const body = await api.saveArrangement(id, positions);
        const text = `${body.saved} step place(s) saved; no new version of the graph.`;
        if (editing) note(text); else say(text);
      } catch (err) {
        say(err.status === 403 ? 'Only the owner can save an arrangement.' : `The arrangement was not saved (${err.status}).`);
      }
    },
  };

  editToggle.addEventListener('click', () => editor.startEdit());
  discardButton.addEventListener('click', () => editor.stopEdit());
  undoButton.addEventListener('click', () => editor.undo());
  redoButton.addEventListener('click', () => editor.redo());
  keepButton.addEventListener('click', () => editor.keep());
  restoreButton.addEventListener('click', () => editor.restore());
  saveArrButton.addEventListener('click', () => editor.saveArrangement());
  addStepButton.addEventListener('click', () => editor.addStep());
  addConnButton.addEventListener('click', () => editor.addConnection());
  headerButton.addEventListener('click', () => editor.headerForm());
  connFrom.addEventListener('change', fillRelations);
  connTo.addEventListener('change', fillRelations);
  newName.addEventListener('keydown', (e) => { if (e.key === 'Enter') editor.addStep(); });
  switchBox.addEventListener('change', () => editor.setLayout(switchBox.value));
  switchBox.value = shownLayout;
  return editor;
}
