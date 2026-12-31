// The replay part of the history row (N-5, G-V4.REPLAY, page-interface-note.md sections 1 and 3): the record of the version shown (part
// changeList, REQ-GA-091 to 096) and the controls of a playback. Only reads (route 7); every text of a record goes in as text (REQ-GA-096).
// T-01 built the list, T-02 the playback step by step: the played graph drawn with the mark of the changed part (REQ-GA-097 to 102); T-03 the
// span From to To, its named jumps, the check at each boundary and the line of a failed route (REQ-GA-103 to 112); T-04 the comparison of
// From and To: the net difference listed and both versions in one picture with three marks (REQ-GA-113 to 117); T-05 the layout: the current
// step highlighted and in view, the places kept (the viewer's `begin`), no playback or comparison while an editing session runs (REQ-GA-118
// to 127). The part only reads; its only controls are Start, Back, Forward, End, Compare, From and To (REQ-GA-125, 126).
// A-252 (D-848): End goes to the last step and stays in the playback; offered only in a playback not at its last step (REQ-GA-102).
import { entryText, reasonText, recordHead, recordKindWords, entriesInOrder } from './change-list.js';
import { playSpan } from './playback.js';
import { difference } from './comparison.js';

/** the word of a change on a step or a connection (REQ-GA-100, the words of the comparison, REQ-GA-116); a header change marks nothing */
const WORDS = { add: 'added', remove: 'removed', change: 'changed' };

/** a jump in words: its version and why the played graph became that kept version (REQ-GA-106, 109, 111) */
function jumpText(s) {
  switch (s.jump) {
    case 'before_the_record': return `Jump: version ${s.version} was kept before the record existed`;
    case 'restore': return `Jump: version ${s.version} restores version ${s.restored}`;
    case 'mismatch': return `Jump: entry ${s.n} of version ${s.version} (${s.op} ${s.target}) does not fit; going on from version ${s.version} as kept`;
    default: return `Jump: version ${s.version} reached: not identical; going on from version ${s.version} as kept`;
  }
}

/** the picture of a comparison: the later version with the steps and connections only the earlier one has, and the marks of the
 *  difference; a removed step's connections are removed too (REQ-GA-115, 116) */
function comparedPicture(earlier, later, entries) {
  const marks = { nodes: {}, edges: {} };
  for (const { op, target, connections } of entries) {
    const [verb, what] = op.split('_');
    if (what === 'step') marks.nodes[target] = WORDS[verb];
    if (what === 'connection') marks.edges[target] = WORDS[verb];
    for (const c of connections ?? []) marks.edges[c.id] = WORDS.remove;
  }
  const graph = { ...later, nodes: [...later.nodes, ...earlier.nodes.filter((n) => marks.nodes[n.id] === WORDS.remove)],
    edges: [...later.edges, ...earlier.edges.filter((e) => marks.edges[e.id] === WORDS.remove)] };
  return { graph, marks };
}

/** a route's failure in words: the error code of an answer, the message of a request without one (REQ-GA-112, page-interface-note.md 3) */
const failureText = (err) => `The record was not loaded: ${err?.code ?? err?.message ?? String(err)}`;

export function createReplay({ document, viewer, api }) {
  const el = (tag, attrs = {}, ...children) => {
    const node = document.createElement(tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    node.append(...children);
    return node;
  };
  const button = (id, label) => el('button', { id, type: 'button', disabled: '' }, label);
  const fromChoice = el('select', { 'data-replay-from': '', 'aria-label': 'play from version' });
  const toChoice = el('select', { 'data-replay-to': '', 'aria-label': 'play to version' });
  const start = button('replay-start', 'Start');
  const back = button('replay-back', 'Back');
  const forward = button('replay-forward', 'Forward');
  const end = button('replay-end', 'End');
  const compare = button('replay-compare', 'Compare');
  const line = el('p', { 'data-replay-line': '', class: 'replay-line', role: 'status' });
  const list = el('ul', { 'data-replay-list': '', class: 'replay-list', 'aria-label': 'record of changes' });
  const errorSlot = el('div', { class: 'replay-error-slot' });
  const part = el('div', { 'data-replay': '', class: 'replay', role: 'group', 'aria-label': 'replay' },
    el('div', { class: 'replay-controls' }, el('label', {}, 'From ', fromChoice), el('label', {}, 'To ', toChoice), start, back, forward, end, compare),
    line, errorSlot, list);
  const { historyRow } = viewer.areas();
  historyRow.insertBefore(part, historyRow.querySelector('[data-later=RUN]').parentElement);      // before the line of the start-with-input part (REQ-GA-222)

  let records = [];        // route 7's items of the open graph
  let loaded = false;      // route 7 answered for the version shown
  let graphId = null;      // the open graph
  let start0 = null;       // the content of the span's start version (route 4) in a playback
  let shownVersion = null; // the version the history shows; its record is listed (D-700)
  let asked = 0;           // the newest route 7 call; an older answer is dropped
  let mode = 'record';
  let shownMarks = {};     // {ID: word} of the picture the replay part handed to the drawing
  let steps = [];
  let boundaries = [];     // {version, identical} of the span played
  let step = 0;
  let differences = [];    // the entries of the comparison shown
  let from = null;
  let to = null;

  const recordOf = (v) => records.find((r) => r.version === v);
  const offer = (control, on) => (on ? control.removeAttribute('disabled') : control.setAttribute('disabled', ''));
  const editing = () => viewer.editState() === 'editing';      // read, never set (D-705)
  const canStart = () => loaded && shownVersion !== null && from < to && !editing();
  /** the line of a failed route, or none (REQ-GA-112) */
  const sayFailure = (err) => errorSlot.replaceChildren(...(err ? [el('p', { 'data-replay-error': '', class: 'replay-error', role: 'alert' }, failureText(err))] : []));

  /** a record as list items: its head (with the kind in words) and one item per entry (REQ-GA-091 to 095) */
  function recordItems(record) {
    const words = recordKindWords(record);
    const head = el('li', { 'data-record-head': String(record.version), class: 'record-head' }, recordHead(record));
    if (words) head.append(' · ', el('span', { 'data-record-kind': '' }, words));
    return [head, ...entriesInOrder(record).map((e) => el('li', { 'data-entry': `${record.version}.${e.n}`, class: 'record-entry' },
      el('span', { 'data-entry-text': '' }, entryText(e)), ' · ', el('span', { 'data-reason': '' }, reasonText(e))))];
  }

  /** the list items of a version: its record's head and entries, or the jump of a record that has none to play, and a mismatch or a
   *  boundary that differs after its entries (REQ-GA-105) */
  function versionItems(record) {
    const jumps = steps.filter((s) => s.kind === 'jump' && s.version === record.version)
      .map((s) => el('li', { 'data-jump': String(s.version), class: 'record-jump' }, jumpText(s)));
    return ['before_the_record', 'restore'].includes(record.kind) ? jumps : [...recordItems(record), ...jumps];
  }

  /** the list: the version shown's record in record mode, every version of the span in a playback */
  function listItems() {
    if (mode === 'comparison') return differences.map((e, i) => el('li', { 'data-difference': String(i), class: 'record-entry' },
      el('span', { 'data-entry-text': '' }, entryText(e))));
    if (mode === 'playback') return records.filter((r) => r.version > from && r.version <= to).flatMap(versionItems);
    const shown = recordOf(shownVersion);
    return shown ? recordItems(shown) : [];
  }

  /** the words of a boundary reached by step k: its version and whether the played graph is identical to it (REQ-GA-105, 110) */
  function boundaryText(k) {
    const s = steps[k - 1];
    if (steps[k]?.version === s.version || ['mismatch', 'differs'].includes(s.jump)) return '';
    const b = boundaries.find((x) => x.version === s.version);
    return b ? ` · version ${s.version} reached: ${b.identical ? 'identical' : 'not identical'}` : '';
  }

  function lineText() {
    if (mode === 'comparison') return differences.length ? '' : `Version ${from} and version ${to} do not differ.`;
    if (mode !== 'playback') return '';
    if (step === 0) return `${steps.length} steps from version ${from} to version ${to}`;
    const s = steps[step - 1];
    return (s.kind === 'jump' ? jumpText(s) : `version ${s.version}, entry ${s.n}: ${entryText(s.entry)}`) + boundaryText(step);
  }

  /** a choice of From or To: the graph's versions that `fits` keeps, and the chosen one (From = To on a version without a predecessor) */
  function choices(select, chosen, fits) {
    const versions = records.map((r) => r.version).filter((v) => fits(v) || v === chosen);
    select.replaceChildren(...versions.map((v) => el('option', { value: String(v) }, `version ${v}`)));
    select.value = String(chosen ?? '');
  }

  /** the list item of the current step (an entry, or the jump of its version), marked `aria-current="step"` and scrolled into the list's view;
   *  none at the start or outside a playback (REQ-GA-119) */
  function highlight() {
    const s = mode === 'playback' && step > 0 ? steps[step - 1] : null;
    if (!s) return;
    const item = list.querySelector(s.kind === 'jump' ? `[data-jump="${s.version}"]` : `[data-entry="${s.version}.${s.n}"]`);
    item?.setAttribute('aria-current', 'step');
    item?.scrollIntoView?.({ block: 'nearest' });
  }

  function render() {
    list.replaceChildren(...listItems());
    highlight();
    line.textContent = lineText();
    choices(fromChoice, from, (v) => v < to);
    choices(toChoice, to, (v) => v > from);
    offer(start, canStart());
    offer(back, mode === 'playback' && step > 0);
    offer(forward, mode === 'playback' && step < steps.length);
    offer(end, mode === 'playback' && step < steps.length);
    offer(compare, canStart());
  }

  /** the played graph after the steps taken: the start version's content at step 0 */
  const playedGraph = (k) => (k === 0 ? start0 : steps[k - 1].graph);

  /** the picture of the current step: a removed step or connection stays drawn, marked, until the next step (D-702) */
  function drawStep(begin = false) {
    const marks = { nodes: {}, edges: {} };
    let graph = playedGraph(step);
    if (step > 0 && steps[step - 1].kind === 'entry') {      // a jump marks nothing: the whole picture is the kept version
      const { op, target } = steps[step - 1];
      const [verb, what] = op.split('_');
      if (what === 'step' || what === 'connection') marks[what === 'step' ? 'nodes' : 'edges'][target] = WORDS[verb];
      if (verb === 'remove') graph = playedGraph(step - 1);
    }
    shownMarks = { ...marks.nodes, ...marks.edges };
    viewer.drawPlayed({ graph, marks, begin, playback: true });
  }

  /** back to the record of the version shown; its picture drawn again without a mark (REQ-GA-102) */
  function leave() {
    mode = 'record';
    steps = [];
    boundaries = [];
    step = 0;
    start0 = null;
    differences = [];
    shownMarks = {};
  }

  /** the record follows the version shown (D-700); a playback ends when another version is shown */
  async function follow(answer) {
    const call = ++asked;
    leave();
    if (!answer) {
      records = [];
      loaded = false;
      shownVersion = from = to = null;
      sayFailure(null);
      return render();
    }
    let got = [];
    let failure = null;
    try {
      got = await api.changes(answer.graph.id);
    } catch (err) {
      failure = err;
    }
    if (call !== asked) return;
    records = got;
    loaded = !failure;
    sayFailure(failure);
    graphId = answer.graph.id;
    shownVersion = answer.version;
    const earlier = records.map((r) => r.version).filter((v) => v < shownVersion);
    from = earlier.length ? Math.max(...earlier) : shownVersion;
    to = shownVersion;
    render();
  }

  viewer.onHistory((answer) => { follow(answer); });
  // an editing session draws its working copy: a playback or comparison running then is left, and none is offered until Keep or Discard
  viewer.onEditState(() => {
    if (editing() && mode !== 'record') leave();
    render();
  });
  fromChoice.addEventListener('change', () => { from = Number(fromChoice.value); render(); });
  toChoice.addEventListener('change', () => { to = Number(toChoice.value); render(); });
  /** route 4's content of each version, or null when a read failed (said, REQ-GA-112) or another version was shown meanwhile */
  async function contentsOf(versions) {
    const call = asked;
    try {
      const read = await Promise.all(versions.map((v) => api.readGraph(graphId, v)));
      if (call !== asked || editing()) return null;      // an editing session began while reading: the working copy is drawn, not the playback (REQ-GA-127)
      sayFailure(null);
      return Object.fromEntries(read.map((answer, i) => [versions[i], answer.graph]));
    } catch (err) {
      if (call === asked) sayFailure(err);
      return null;
    }
  }
  /** the playback of From to To begins at the start version's content; every version of the span is read for its jumps and boundaries
   *  (REQ-GA-097, 104 to 111); a version that cannot be read leaves the picture and offers no step (REQ-GA-112) */
  start.addEventListener('click', async () => {
    if (!canStart()) return;
    const contents = await contentsOf([from, ...records.map((r) => r.version).filter((v) => v > from && v <= to)]);
    if (!contents) return;
    leave();
    start0 = contents[from];
    ({ steps, boundaries } = playSpan({ records, contents, from, to }));
    mode = 'playback';
    step = 0;
    drawStep(true);
    render();
  });
  const move = (by) => {
    step = Math.min(Math.max(step + by, 0), steps.length);
    drawStep();
    render();
  };
  /** the comparison of From and To: their net difference listed and both drawn in one picture with its marks (REQ-GA-113 to 117) */
  compare.addEventListener('click', async () => {
    if (!canStart()) return;
    const contents = await contentsOf([from, to]);
    if (!contents) return;
    leave();
    mode = 'comparison';
    differences = difference(contents[from], contents[to]);
    const { graph, marks } = comparedPicture(contents[from], contents[to], differences);
    shownMarks = { ...marks.nodes, ...marks.edges };
    viewer.drawPlayed({ graph, marks, begin: true });
    render();
  });
  forward.addEventListener('click', () => move(1));
  back.addEventListener('click', () => move(-1));
  // End stays in the playback: it only jumps to its last step (REQ-GA-102, D-848/A-252); a new Start or Compare, or another version shown, ends it
  end.addEventListener('click', () => {
    if (mode === 'playback') move(steps.length - step);
  });
  render();

  return {
    /** read-only: {mode, step, steps, from, to, graph} (page-interface-note.md section 1) */
    state() {
      return { mode, step, steps: steps.map(({ kind, version, n, jump, op, target }) => ({ kind, version, n, jump, op, target })), from, to,
        graph: mode === 'playback' ? structuredClone(playedGraph(step)) : null };
    },
    /** {ID: word} of the marks in the picture the replay part handed to the drawing (the browser hook's marks(), section 3) */
    marks() { return { ...shownMarks }; },
  };
}
