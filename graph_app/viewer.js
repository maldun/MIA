// The graph viewer page (N-5, G-V4.VIEW, page-interface-note.md): the frame of the owner's layout (D-425) and the controller the page and the
// checks drive. Everything is read-only; the areas of later subgoals are present and empty (REQ-GA-013). An editor added to it (G-V4.EDIT) works
// through the editor interface at the end of the controller (G-V4.EDIT page-interface-note.md section 2); without one the page is VIEW's.
import { storeEntry, graphStatus, LIVE_AWAY_SENTENCE, liveReachable, triedAgain } from './store-note.js';
import { filterGraphs, entryLabel } from './list-filter.js';
import { pictureOf } from './adapter.js';
import { legendOf, showLegend } from './legend.js';
import { problemText } from './problems.js';
import { placed, layered, freePlaces } from './arrangement.js';
import { loadSettings, saveSettings, validSettings, drawingOptions } from './settings.js';
import { kindOf, isWorkflow } from './step-marks.js';
import { stepFields, identityFields, stepActions, toolActions, connectionFields, storedText } from './panel.js';
import { historyEntries, neighbour } from './history.js';
import { sourceOf, confirmedIn } from './edit-model.js';

/** the areas no subgoal fills yet: one line naming the subgoal, no control (REQ-GA-222) */
const LATER = {
  SEARCH: 'Search and chat about the open graph come with a later search subgoal.',
  RUN: 'Starting with input and the replay test area come with G-V4.GRAPHAPI.RUN.',
};

export function createViewer({ document, root, api, storage, makeDrawing }) {
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  };
  const area = (tag, name, label, ...children) => el(tag, { 'data-area': name, 'aria-label': label, class: `area ${name}` }, el('h2', {}, label), ...children);
  const later = (name) => el('p', { 'data-later': name, class: 'later' }, LATER[name]);

  const filterBox = el('input', { id: 'graph-filter', type: 'search', 'aria-label': 'filter the graphs by name or description', placeholder: 'filter' });
  const list = el('ul', { class: 'graph-entries', 'aria-label': 'stored graphs' });
  const store = el('p', { 'data-store': '', class: 'store' }, 'store: asking ...');
  const status = el('p', { class: 'status-line', role: 'status' }, 'No graph open · read-only');
  const notice = el('p', { 'data-notice': 'store_unreachable', class: 'notice', role: 'alert' }, 'The store does not answer now; what is shown stays as it was.');
  const tried = el('p', { 'data-tried-again': '', class: 'notice-tried' });
  const tryAgain = el('button', { id: 'store-try-again', type: 'button' }, 'Try again');
  // the read-only notice of the live store (REQ-GA-154): in the band, but not one of its message lines, so say() leaves it be; not VIEW's store_unreachable
  const liveNotice = el('div', { 'data-notice': 'live_unreachable', class: 'notice', role: 'alert' }, el('p', {}, LIVE_AWAY_SENTENCE), tried, tryAgain);
  const band = el('div', { 'data-status-band': '', class: 'status-band', 'aria-live': 'polite' });      // the one-line message area under the actions row (REQ-GA-045)
  const canvas = el('div', { class: 'drawing', 'data-drawing': '' });
  const legend = el('ul', { class: 'legend', 'data-legend': '', 'aria-label': 'legend of the picture' });      // REQ-GA-053 (G-V4.CONTEXT)
  legend.hidden = true;
  const problemList = el('ul', { class: 'problems', 'aria-label': 'what cannot be drawn' });
  const hint = el('p', { class: 'hint' }, 'Nothing selected.');
  const selection = el('div', { class: 'selection' }, hint);
  const stepList = el('ul', { class: 'step-list', 'aria-label': 'steps of the shown graph' });
  const historyOpen = el('button', { id: 'history-open', type: 'button', disabled: '' }, 'History');
  const previousButton = el('button', { id: 'history-previous', type: 'button', disabled: '' }, 'Previous version');
  const nextButton = el('button', { id: 'history-next', type: 'button', disabled: '' }, 'Next version');
  const historyList = el('ul', { class: 'history-list', 'aria-label': 'versions, newest first' });
  let settings = loadSettings(storage);
  const choice = (name, label, values) => el('label', { class: 'setting' }, `${label} `,
    el('select', { 'data-setting': name }, ...values.map((v) => el('option', { value: v }, v))));
  const settingsOpen = el('button', { id: 'settings-open', type: 'button', 'aria-expanded': 'false', 'aria-controls': 'view-settings' }, 'View settings');
  const settingsPlace = el('div', { id: 'view-settings', 'data-settings': '', class: 'settings', role: 'group', 'aria-label': 'view settings' },
    choice('edges', 'Connections', ['rounded', 'straight']), choice('arrangement', 'Arrange by itself', ['on', 'off']),
    el('button', { id: 'layered-reset', type: 'button' }, 'Reset to layers'));
  settingsPlace.hidden = true;
  // the owner's layout (D-425, narrowed by D-458 and D-459): the graph list above the left column and as wide as it, a slim band of search and
  // store above the picture, the picture as high as the rest allows; the areas are direct children of the root so the grid can place them,
  // and their order is the Tab order (list, band, left column, picture, actions, history)
  root.replaceChildren(
    area('section', 'graph-list', 'Graphs', filterBox, list),
    el('div', { class: 'band' },
      area('section', 'search-band', 'Search and chat', later('SEARCH')),
      el('section', { 'data-area': 'other-things', 'aria-label': 'Store', class: 'area other-things' }, store)),      // no visible heading (D-459)
    area('aside', 'left-column', 'Selection', problemList, selection, el('h3', {}, 'Steps'), stepList),
    area('main', 'picture', 'Picture', el('div', { class: 'picture-tools' }, settingsOpen, settingsPlace), canvas, legend),
    area('section', 'actions-row', 'Actions'),
    band,
    area('section', 'history-row', 'History and replay',
      el('div', { class: 'history' }, el('div', { class: 'history-buttons' }, historyOpen, previousButton, nextButton), historyList),
      el('div', { class: 'later-parts' }, later('RUN'))),
    area('footer', 'status-bar', 'Graph status', status));
  const statusBar = status.parentElement;
  const areaOf = (name) => root.querySelector(`[data-area=${name}]`);
  let account = null;      // route 1: who is logged in, and whether as the owner (REQ-CODE-018)
  let graphs = [];
  let typed = '';
  let drawing = null;
  let openId = null;
  let picture = null;      // what the drawing got for the open version, before places
  let saved = null;        // the saved arrangement of the open graph (REQ-GA-030)
  let moved = {};          // where the owner dropped steps while this graph is open (REQ-GA-032)
  let shown = null;        // the read answer of the version shown (REQ-GA-036, 039)
  let versions = null;     // the versions of the open graph, once its history is opened (REQ-GA-038)
  let storeAnswer = null;  // what the store route said at start (REQ-GA-018)
  let live = true;         // route 2: the live store answers; false makes the page read-only (REQ-GA-153)
  let storeFailed = false; // a later route answered 503: the entry says so until a route answers again (V-10)
  let records = null;      // the record of changes of the open graph, read once for who confirmed an item (REQ-GA-206)
  let labelLimit;          // the characters of a name or relation in the picture, as route 1 says (REQ-GA-215); undefined: not shortened
  let working = null;      // the editor's working copy, drawn in place of the shown version (G-V4.EDIT)
  let selected = {};       // {step} or {connection} the owner selected, or {} (kept through a playback, G-V4.REPLAY REQ-GA-120)
  let playPlaces = null;   // the places of the steps of a playback or comparison, null outside one (G-V4.REPLAY REQ-GA-121, 122, D-696)
  let playDrawn = null;    // the played picture with its marks and labels, before places: what "Reset to layers" lays out again
  let latestAsked = 0;         // the number of the last graph or version asked for: an answer for an earlier one is dropped (REQ-GA-021)
  let editState = null;    // the editor's last edit state word (REPLAY reads it, REQ-GA-127)
  // what an editor listens to or decides; with no editor nothing is called and the page stays VIEW's
  const editor = { opened: [], selection: [], connect: [], decorate: [], history: [], editState: [], played: [], live: [], guard: null };
  const tell = (listeners, ...args) => listeners.forEach((fn) => fn(...args));
  const graphShown = () => working ?? shown?.graph;
  const contextShown = () => (graphShown()?.kind ?? shown?.graph.kind) === 'context';      // a working copy has no kind of its own

  /** a list entry: a tab stop of its own; Enter or a click opens it, the arrow keys move to the next or previous shown entry */
  function entry(g) {
    const item = el('li', { 'data-graph-id': g.id, class: 'graph-entry', tabindex: '0' }, entryLabel(g));
    item.addEventListener('click', () => controller.open(g.id));
    item.addEventListener('keydown', (event) => {
      if (event.key === 'Enter') controller.open(g.id);
      if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
      const shown = Array.from(list.children).filter((e) => !e.hidden);
      shown[shown.indexOf(item) + (event.key === 'ArrowDown' ? 1 : -1)]?.focus();
      event.preventDefault?.();
    });
    return item;
  }

  function showList() {
    const kept = new Set(filterGraphs(graphs, typed).map((g) => g.id));
    for (const item of list.children) item.hidden = !kept.has(item.dataset.graphId);
  }

  function showEntries() {
    list.replaceChildren(...graphs.map(entry));
    showList();
    markOpen();
  }

  function markOpen() {
    for (const item of list.children) {
      if (item.dataset.graphId === openId) item.setAttribute('aria-current', 'true');
      else item.removeAttribute('aria-current');
    }
  }

  /** the one message line of the band, replacing the last; an empty text leaves the band empty (REQ-GA-045) */
  function say(text) {
    for (const line of band.querySelectorAll('[data-band-line]')) line.remove();
    if (text) band.append(el('p', { 'data-band-line': '', class: 'band-line' }, text));
  }

  /** the live store answers or not: the notice with its button in the band, and the editor told (REQ-GA-153, 154, 156) */
  function setLive(on, triedAt = null) {
    const changed = on !== live;
    live = on;
    tried.textContent = !on && triedAt ? triedAgain(triedAt) : '';
    if (on) liveNotice.remove();
    else if (!liveNotice.isConnected) band.insertBefore(liveNotice, band.children[0] ?? null);
    if (changed) tell(editor.live, on);
  }

  /** what a failed route says: its error code, else its status, else that MIA did not answer at all (REQ-GA-045) */
  const reasonOf = (err) => err?.code ?? (err?.status ? String(err.status) : 'MIA does not answer');

  /** a refusal of IF-104 v2: no session asks for the login (REQ-GA-022), a store that does not answer keeps what is shown (REQ-GA-023) */
  function refused(err, what) {
    if (err?.status === 401) {
      graphs = [];
      openId = null;
      shown = null;
      picture = null;
      showLegend(legend, null);
      versions = null;
      problemList.replaceChildren();
      stepList.replaceChildren();
      selection.replaceChildren(hint);
      historyList.replaceChildren();
      showHistory();
      list.replaceChildren(el('li', { 'data-login': '', class: 'login' }, 'Not logged in. ', el('a', { href: '/' }, 'Log in through the main app'), '.'));
      canvas.hidden = true;
      status.textContent = 'No graph open · read-only';
      notice.remove();
      return;
    }
    if (err?.status === 503) {
      storeFailed = true;
      noteStore(false);
      if (!notice.isConnected) statusBar.append(notice);
      return;
    }
    say(`${what}: ${reasonOf(err)}.`);      // any other failure, with the picture and the places kept (REQ-GA-045)
  }

  function noteStore(reachable) {
    if (storeAnswer) store.textContent = `store: ${storeEntry({ ...storeAnswer, reachable })}`;
  }

  function answered() {
    if (storeFailed) noteStore(true);
    storeFailed = false;
    notice.remove();
    canvas.hidden = false;
  }

  function theDrawing() {
    if (!drawing) {
      drawing = makeDrawing(canvas);
      drawing.onDragEnd(({ id, x, y }) => { moved[id] = { x: Math.round(x), y: Math.round(y) }; });
      drawing.onSelect?.(({ step, steps, connection }) => (steps ? controller.selectSteps(steps) : step ? controller.selectStep(step)
        : connection ? controller.selectConnection(connection) : controller.selectNothing()));
      drawing.onConnect?.((ends) => tell(editor.connect, ends));
    }
    return drawing;
  }

  /** the picture of the shown version at its places; what cannot be drawn and the steps listed in the left column (REQ-GA-024 to 031) */
  function draw() {
    working = null;
    playPlaces = null;
    selected = {};
    picture = pictureOf({ ...shown, limit: labelLimit });
    showLegend(legend, legendOf(shown.graph));
    theDrawing().show({ nodes: placed(picture.nodes, saved, moved), edges: picture.edges }, drawingOptions(settings));
    drawing.setConnecting?.(false);
    problemList.replaceChildren(...(shown.problems ?? []).map((p) => el('li', { 'data-problem': p.problem }, problemText(p))));
    stepList.replaceChildren(...picture.nodes.map((n) => stepEntry(n.id)));
    selection.replaceChildren(hint);
    status.textContent = graphStatus(shown);
  }

  /** the editor's working copy in place of the shown version: the steps keep the places they have in the picture, a new step is placed by the
   *  solver; an end that is not there is drawn as a missing step; a drag between two steps is a connection (G-V4.EDIT section 2, 4) */
  function drawWorkingCopy(graph) {
    working = graph;
    playPlaces = null;
    selected = {};
    const ids = new Set(graph.nodes.map((n) => n.id));
    const problems = graph.edges.flatMap((e) => ['from', 'to'].filter((end) => !ids.has(e[end]))
      .map((end) => ({ problem: 'missing_step', connection: e.id, step: e[end], end })));
    picture = pictureOf({ graph: { ...shown.graph, ...graph }, steps: shown.steps, problems, limit: labelLimit });
    showLegend(legend, legendOf({ ...shown.graph, ...graph }));
    const shownPlaces = theDrawing().positions();
    drawing.show({ nodes: placed(picture.nodes, { ...saved, ...shownPlaces }, moved), edges: picture.edges }, drawingOptions(settings));
    drawing.setConnecting?.(true);
    stepList.replaceChildren(...picture.nodes.map((n) => stepEntry(n.id)));
    selection.replaceChildren(hint);
  }

  /** a played graph with the marks of its step (G-V4.REPLAY, REQ-GA-100): the left column reads the played graph and keeps the selection
   *  (REQ-GA-120), nothing is connected. Places (REQ-GA-121, 122, D-696): the first picture (`begin`) is laid out afresh with only the saved
   *  arrangement held, so the steps stand where the start version's layout puts them; every later picture holds each step at the place it
   *  got, and a step not placed yet starts in a free slot of its layer. Nothing is saved. */
  function drawPlayedGraph({ graph, marks, begin, playback = false }) {
    working = graph;
    picture = pictureOf({ graph: { ...shown.graph, ...graph }, steps: shown.steps, problems: [], limit: labelLimit });
    const nodes = picture.nodes.map((n) => (marks.nodes[n.id] ? { ...n, change: marks.nodes[n.id], label: `${n.label} · ${marks.nodes[n.id]}` } : n));
    // a playback keeps each relation, the change word behind it; a comparison's labels are its change words only (REQ-GA-217)
    const edges = picture.edges.map(({ label, ...e }) => {
      const change = marks.edges[e.id];
      const text = [playback ? label : '', change].filter(Boolean).join(' · ');
      return { ...e, ...(change && { change }), ...(text && { label: text }) };
    });
    playDrawn = { nodes, edges };
    const first = begin || playPlaces === null;
    playPlaces = first ? {} : { ...playPlaces, ...theDrawing().positions() };
    const held = placed(nodes, { ...playPlaces, ...saved }, {});
    theDrawing().show({ nodes: first ? held : freePlaces(held, edges), edges }, drawingOptions(settings));
    drawing.setConnecting?.(false);
    stepList.replaceChildren(...picture.nodes.map((n) => stepEntry(n.id)));
    showSelected();
  }

  /** the remembered selection as the picture now draws it, or "Nothing selected." while the picture does not have it (REQ-GA-044, 120) */
  function showSelected() {
    const edge = selected.connection && graphShown()?.edges.find((e) => e.id === selected.connection);
    const several = (selected.steps ?? []).filter((id) => picture?.nodes.some((n) => n.id === id));
    if (selected.step && picture?.nodes.some((n) => n.id === selected.step)) { showStep(selected.step); addConfirmedLine(selected.step); }
    else if (several.length > 1) showSeveral(several);
    else if (edge) { showSelection(`connection ${edge.id}`, connectionFields(edge, contextShown()), edge); showSourceParts(edge); }
    else selection.replaceChildren(hint);
  }

  /** the left column for several steps selected at once (REQ-GA-201) */
  function showSeveral(ids) {
    selection.replaceChildren(el('h3', {}, `${ids.length} steps`), el('p', { 'data-field': 'selected', class: 'field' }, ids.join(', ')));
  }

  /** a step's fields and stored text in the left column; a missing step names only its kind */
  function showStep(id) {
    const step = graphShown()?.nodes.find((n) => n.id === id);
    const node = picture.nodes.find((n) => n.id === id);
    const workflow = isWorkflow(graphShown());
    const kind = step ? kindOf(step, workflow).kind : node.kind;
    const info = workflow ? shown.steps?.[id] : null;
    const fields = [...identityFields(id, step, contextShown()), ...stepFields(step ?? { id }, kind, info)];
    showSelection(`step ${id}`, fields, step ?? { id, missing: true });
    showSourceParts(step);
    if (step && asStored()) showTrustActions(step, [...stepActions(step, kind, info, account), ...toolActions(step, kind, info, account)]);
  }

  /** whether the page shows the current version as it is stored. The trust routes trust that version, so nothing else may offer them: no older
   *  version, no working copy and no playback, whose code is another one (REQ-CODE-018) */
  const asStored = () => live && working === null && shown !== null && shown.version === shown.current;

  /** the owner's trust buttons of a code step, above its stored text (REQ-CODE-018, 023) */
  function showTrustActions(step, actions) {
    if (!actions.length) return;
    const buttons = actions.map(([name, text]) => el('button', { 'data-trust-action': name, type: 'button' }, text));
    buttons.forEach((button, i) => button.addEventListener('click', async () => {
      if (button.disabled) return;
      for (const b of buttons) b.disabled = true;      // one click, one call
      await trust(actions[i][0], step);
      for (const b of buttons) b.disabled = false;
    }));
    selection.insertBefore(el('div', { class: 'trust-actions' }, ...buttons), selection.querySelector('[data-stored-text]'));
  }

  /** one change of trust, then the graph read again with the step still selected. The route takes no version, so the graph is read first: one
   *  that changed since it was opened is shown instead, and its code is not trusted unseen */
  async function trust(name, step) {
    const { id } = shown.graph;
    const { version } = shown;
    const still = () => openId === id && asStored() && shown.version === version;
    const showAgain = async () => {
      await controller.reopen();
      if (openId === id) await controller.selectStep(step.id);
    };
    let answer;
    try {
      if (name === 'trust_step') {
        const { version: stored } = await api.readGraph(id);
        if (!still()) return;
        if (stored !== version) {
          await showAgain();
          return say(`Nothing was trusted: the graph ${id} has changed since you opened it. This is version ${stored}; look at the code again.`);
        }
        answer = await api.trustStep(id, step.id);
      } else answer = await api.trustTool(step.data.toolbox_id);
    } catch (err) {
      if (err?.status === 503) return setLive(false);
      return refused(err, 'The trust was not stored');
    }
    if (still()) await showAgain();
    const what = name === 'trust_step' ? `The code of step ${step.id}` : 'The code tool';
    say(`${what} is trusted.${answer.copy === 'behind' ? " MIA's copy does not show it yet." : ''}`);
  }

  /** the source passage of a step or connection, above its stored text in the left column (A-314, A-315; kept through a playback) */
  function showSourceParts(item) {
    const text = selection.querySelector('[data-stored-text]');
    for (const part of sourceParts(item)) selection.insertBefore(part, text);
  }

  /** a step of the step list: the other way to a step besides the picture, by Tab, the arrow keys and Enter (REQ-GA-041) */
  function stepEntry(id) {
    const item = el('li', { 'data-step-id': id, class: 'step-entry', tabindex: '0' }, id);
    item.addEventListener('click', () => controller.selectStep(id));
    item.addEventListener('keydown', (event) => {
      if (event.key === 'Enter') controller.selectStep(id);
      if (event.key === 'ArrowDown') item.nextElementSibling?.focus();
      if (event.key === 'ArrowUp') item.previousElementSibling?.focus();
    });
    return item;
  }

  /** the selection's fields as `label: value` and its stored text, all as text (REQ-GA-029, 036) */
  function showSelection(heading, fields, stored) {
    selection.replaceChildren(el('h3', {}, heading),
      ...fields.map(([name, label, value]) => el('p', { 'data-field': name, class: 'field' }, `${label}: ${value}`)),
      el('pre', { 'data-stored-text': '', class: 'stored-text' }, storedText(stored)));
  }

  /** the parts of a built item or connection (REQ-GA-200, 205, 210, 211): the word proposed, its document and passages, `changed: <document> → <passage>, …`
   *  after a passage whose mark entry is changed (an empty side as `(nothing)`), and the original proposal beside the item when a field differs,
   *  the field marked; all as text */
  function changedLine(entry) {
    if (entry?.match !== 'changed') return [];
    const side = (t) => (t === '' ? '(nothing)' : t);
    return [el('p', { 'data-passage-changed': '', class: 'field' }, `changed: ${(entry.changes ?? []).map((c) => `${side(c.document)} → ${side(c.passage)}`).join(', ')}`)];
  }

  function sourceParts(step) {
    const source = sourceOf(step?.data);
    if (!source) return [];
    const text = (v) => (typeof v === 'string' ? v : JSON.stringify(v));
    return [el('p', { 'data-proposed': '', class: 'field' }, 'proposed'),
      el('p', { 'data-source-document': '', class: 'field' }, `file: ${source.document}`),
      ...source.passages.flatMap((p, i) => [el('p', { 'data-source-passage': '', class: 'field' }, `passage: ${p}`), ...changedLine(source.passageMatch[i])]),
      ...(source.changed.length ? [el('div', { 'data-original': '', class: 'original' }, el('h4', {}, 'original proposal'),
        ...source.changed.map((c) => el('p', { 'data-original-field': c.name, 'data-changed': '', class: 'field' }, `${c.name}: ${text(c.original)}`)))] : [])];
  }

  /** who removed the proposed mark of a step of the open context graph and when, from its record of changes, read once (REQ-GA-206);
   *  a store that does not answer shows nothing */
  async function confirmedLine(id) {
    try {
      records ??= await api.changes(openId);
    } catch {
      return [];
    }
    const found = confirmedIn(records, id);
    return found ? [el('p', { 'data-confirmed-by': '', class: 'field' }, `confirmed by ${found.by}`), el('p', { 'data-confirmed-at': '', class: 'field' }, `at: ${found.at}`)] : [];
  }

  /** the "confirmed by" line under the step shown in the left column, for a confirmed step of a context graph (REQ-GA-206); a playback redraws it too (REQ-GA-135).
   *  The line comes after the answer, so it is dropped when the left column shows something else by then */
  async function addConfirmedLine(id) {
    const step = graphShown()?.nodes.find((n) => n.id === id);
    if (!step || step.data?.proposed || !contextShown()) return;
    const lines = await confirmedLine(id);
    // the column may have been redrawn for the same step meanwhile (a playback step): look the anchor up again, and add the line once
    if (selection.querySelector('h3')?.textContent !== `step ${id}` || selection.querySelector('[data-confirmed-by]')) return;
    const text = selection.querySelector('[data-stored-text]');
    for (const line of lines) selection.insertBefore(line, text);
  }

  function showHistory() {
    const number = shown?.version;
    historyList.replaceChildren(...(versions ? historyEntries(versions, shown.current) : []).map((v) => {
      const item = el('li', { 'data-version': String(v.version), 'data-current': String(v.current), class: 'history-entry', tabindex: '0' }, v.text);
      if (v.version === number) item.setAttribute('aria-selected', 'true');
      item.addEventListener('click', () => controller.showVersion(v.version));
      item.addEventListener('keydown', (event) => { if (event.key === 'Enter') controller.showVersion(v.version); });
      return item;
    }));
    for (const item of historyList.children) tell(editor.decorate, item, Number(item.dataset.version), item.dataset.current === 'true');
    const offer = (button, on) => (on ? button.removeAttribute('disabled') : button.setAttribute('disabled', ''));
    offer(historyOpen, openId !== null);
    offer(previousButton, Boolean(versions) && neighbour(versions, number, 'previous') !== null);
    offer(nextButton, Boolean(versions) && neighbour(versions, number, 'next') !== null);
    tell(editor.history, versions ? shown : null);
  }

  function showSettings() {
    for (const select of settingsPlace.querySelectorAll('[data-setting]')) select.value = settings[select.dataset.setting];
  }

  filterBox.addEventListener('input', () => controller.filter(filterBox.value));
  settingsOpen.addEventListener('click', () => {
    settingsPlace.hidden = !settingsPlace.hidden;
    settingsOpen.setAttribute('aria-expanded', String(!settingsPlace.hidden));
  });
  for (const select of settingsPlace.querySelectorAll('[data-setting]')) {
    select.addEventListener('change', () => controller.setSettings({ [select.dataset.setting]: select.value }));
  }
  settingsPlace.querySelector('#layered-reset').addEventListener('click', () => controller.layered());
  historyOpen.addEventListener('click', () => controller.openHistory());
  previousButton.addEventListener('click', () => controller.previous());
  nextButton.addEventListener('click', () => controller.next());
  showSettings();

  tryAgain.addEventListener('click', () => controller.tryAgain());

  const controller = {
    /** who is logged in, which store is read, and the list (REQ-GA-018, 019, 022, 023) */
    async start() {
      try {
        account = await api.me();
        labelLimit = account?.limits?.label_chars;
        storeAnswer = await api.store();
        noteStore(storeAnswer.reachable);
        setLive(liveReachable(storeAnswer));
        graphs = await api.listGraphs();
      } catch (err) {
        return refused(err, 'The list of graphs could not be loaded');
      }
      answered();
      showEntries();
    },
    /** the list read again and drawn, the typed filter and the open mark kept (a graph was created, REQ-GA-214); rejects as the route does */
    async reloadList() {
      graphs = await api.listGraphs();
      showEntries();
    },
    /** whether the live store answered at the last asking (route 2); the editor offers changes only then (REQ-GA-153) */
    liveReachable() { return live; },
    /** the editor's write was answered 503 store_unreachable: read-only with the reason, the work kept (REQ-GA-155) */
    storeAway() { setLive(false); },
    /** fn(on) each time the live store's state changes */
    onLive(fn) { editor.live.push(fn); },
    /** "Try again": route 2 once, no timer (REQ-GA-156, 159, D-795); a route 2 that fails itself is named in the band (REQ-GA-045) */
    async tryAgain() {
      let answer;
      try {
        answer = await api.store();
      } catch (err) {
        return say(`The store could not be asked: ${reasonOf(err)}.`);
      }
      storeAnswer = answer;
      noteStore(answer.reachable);
      setLive(liveReachable(answer), new Date());
    },
    /** only the graphs whose ID or description holds every typed word (REQ-GA-020); the filter box says so too when code sets it */
    filter(text) {
      typed = text;
      if (filterBox.value !== text) filterBox.value = text;
      showList();
    },
    /** the current version of a graph with its saved arrangement, drawn; the status bar names it (REQ-GA-017, 021, 030) */
    async open(id) {
      if (!(await mayLeave())) return;
      return openGraph(id);
    },
    /** a step's fields and stored text in the left column (REQ-GA-036, 037); a missing step names only its kind */
    async selectStep(id) {
      if (!picture?.nodes.some((n) => n.id === id)) return controller.selectNothing();
      showStep(id);
      selected = { step: id };
      tell(editor.selection, { step: id });
      return addConfirmedLine(id);
    },
    /** several steps selected at once, by the picture or the editor: the left column says how many (REQ-GA-201); one step is selectStep */
    async selectSteps(ids) {
      const found = ids.filter((id) => picture?.nodes.some((n) => n.id === id));
      if (found.length === 1) return controller.selectStep(found[0]);
      if (!found.length) return controller.selectNothing();
      showSeveral(found);
      selected = { steps: found };      // remembered like a single step, so a playback step does not bring back an older selection (REQ-GA-120)
      drawing?.selectSteps?.(found);
      tell(editor.selection, { steps: found });
    },
    /** a connection's ends, role and stored text in the left column (REQ-GA-036) */
    async selectConnection(id) {
      const edge = graphShown()?.edges.find((e) => e.id === id);
      if (!edge) return controller.selectNothing();
      showSelection(`connection ${id}`, connectionFields(edge, contextShown()), edge);
      showSourceParts(edge);
      selected = { connection: id };
      tell(editor.selection, { connection: id });
    },
    /** nothing selected leaves the left column without fields (REQ-GA-044) */
    async selectNothing() {
      selection.replaceChildren(hint);
      selected = {};
      tell(editor.selection, {});
    },
    /** the versions of the open graph, newest first (REQ-GA-038) */
    async openHistory() {
      if (openId === null) return;
      try {
        versions = await api.versions(openId);
      } catch (err) {
        return refused(err, 'The history could not be loaded');
      }
      answered();
      showHistory();
    },
    /** an earlier (or the current) version, drawn read-only and named in the status bar (REQ-GA-039) */
    async showVersion(version) {
      if (!(await mayLeave())) return;
      let answer;
      const mine = ++latestAsked;
      try {
        answer = await api.readGraph(openId, version);
      } catch (err) {
        return mine === latestAsked ? refused(err, 'The version could not be loaded') : undefined;
      }
      if (mine !== latestAsked) return;
      answered();
      shown = answer;
      draw();
      showHistory();
      tell(editor.opened, answer);
    },
    /** one version older or newer; nothing beyond the ends (REQ-GA-040) */
    async previous() { return step('previous'); },
    async next() { return step('next'); },
    /** the connection style and the automatic arrangement, at once and without reading the graph again; kept on the device (REQ-GA-034, 035) */
    async setSettings(change) {
      settings = { ...settings, ...validSettings(change) };
      saveSettings(storage, settings);
      showSettings();
      const { edges, physics } = drawingOptions(settings);
      drawing?.setOptions({ edges, physics });
    },
    /** the layered reset: every connection points forward; the moved places are let go (REQ-GA-033) */
    async layered() {
      if (!picture) return;
      moved = {};
      const { nodes, edges } = playPlaces === null ? picture : playDrawn;
      theDrawing().show({ nodes: layered(nodes, edges), edges }, drawingOptions(settings, 'layered'));
    },

    // ---- the editor interface (G-V4.EDIT page-interface-note.md section 2)
    /** fn(answer) after open, showVersion and reopen, with the read answer of route 4 */
    onOpened(fn) { editor.opened.push(fn); },
    /** fn({step} or {connection} or {}) on every selection; the left column keeps its read-only content (REQ-GA-080) */
    onSelection(fn) { editor.selection.push(fn); },
    /** fn({from, to}) when the owner drags from one step to another while a working copy is drawn (section 4; not in section 2's table, see the T-03 log) */
    onConnect(fn) { editor.connect.push(fn); },
    /** the working copy {description, nodes, edges} drawn in place of the shown version; null draws the shown version again */
    drawWorking(graph) {
      if (!shown) return;
      if (graph) drawWorkingCopy(graph);
      else draw();
    },
    /** a played graph in place of the shown version (G-V4.REPLAY): `marks` {nodes, edges} by ID give a step or connection its `change` word,
     *  also in its label (page-interface-note.md section 2); `begin` starts a playback or comparison: its places are laid out afresh and then
     *  kept (REQ-GA-121, 122); `playback` keeps the relations as labels, a comparison shows change words only (REQ-GA-217); null draws the shown version again */
    drawPlayed(played) {
      if (!shown) return;
      if (played) drawPlayedGraph(played);
      else draw();
      tell(editor.played, playPlaces !== null);
    },
    /** true while a playback or comparison is drawn (G-V4.EDITPLUS REQ-GA-145: no arrangement is saved from it) */
    playing() { return playPlaces !== null; },
    /** fn(on) each time a played graph or the shown version is drawn in its place */
    onPlayed(fn) { editor.played.push(fn); },
    /** the drawing's places, whole pixels */
    positions() { return drawing ? drawing.positions() : {}; },
    /** the open graph's current version read again (after Keep and Restore); asks no guard */
    async reopen() {
      if (openId !== null) await openGraph(openId);
    },
    /** fn() resolves to true or false; open and showVersion ask it first and do nothing on false (REQ-GA-069) */
    guardLeaving(fn) { editor.guard = fn; },
    /** fn(item, version, current) for every history entry after it is drawn (REQ-GA-070) */
    decorateHistory(fn) { editor.decorate.push(fn); },
    /** the edit state `editing`, `editable` or `read-only` at the end of the status line, until another version is drawn (REQ-GA-017 changed) */
    showEditState(word) {
      if (shown) status.textContent = graphStatus(shown, word);
      editState = word;
      tell(editor.editState, word);
    },
    /** fn(word) each time the editor says its edit state (G-V4.REPLAY reads whether an editing session runs, REQ-GA-127, D-705) */
    onEditState(fn) { editor.editState.push(fn); },
    /** the editor's last edit state word: `editing` while a session runs */
    editState() { return editState; },
    /** the one band line (REQ-GA-045): `say(text)` replaces it, `fail(what, err)` names a failed route and its reason; both for the editor's writes too */
    say,
    fail(what, err) { say(`${what}: ${reasonOf(err)}.`); },
    /** the elements an editor or the replay part adds to */
    areas() { return { graphList: areaOf('graph-list'), actionsRow: areaOf('actions-row'), leftColumn: areaOf('left-column'), picture: areaOf('picture'), historyRow: areaOf('history-row') }; },
    /** fn(answer) each time the history list is drawn, with the read answer of the version shown, or null while no history is open (G-V4.REPLAY,
     *  the record follows the version shown, D-700) */
    onHistory(fn) { editor.history.push(fn); },
  };

  async function mayLeave() {
    return editor.guard ? Boolean(await editor.guard()) : true;
  }

  /** the current version of a graph with its saved arrangement, drawn (open without asking, as reopen needs it) */
  async function openGraph(id) {
    let answer;
    let arrangement;
    const mine = ++latestAsked;
    try {
      [answer, arrangement] = await Promise.all([api.readGraph(id), api.readArrangement(id)]);
    } catch (err) {
      return mine === latestAsked ? refused(err, 'The graph could not be loaded') : undefined;
    }
    if (mine !== latestAsked) return;
    answered();
    say('');
    if (id !== openId) moved = {};
    openId = id;
    shown = answer;
    saved = arrangement.positions;
    versions = null;
    records = null;
    markOpen();
    draw();
    showHistory();
    tell(editor.opened, answer);
  }

  async function step(direction) {
    const version = versions && shown ? neighbour(versions, shown.version, direction) : null;
    if (version !== null) await controller.showVersion(version);
  }

  return controller;
}
