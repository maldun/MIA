// The replay part of the history row (N-5, G-V4.REPLAY, page-interface-note.md sections 1 and 3): the record of the version shown (part
// changeList, REQ-GA-091 to 096) and the controls of a playback. Only reads (route 7); every text of a record goes in as text (REQ-GA-096).
// T-01 builds the list and a first playback of the span's entries, enough for the line of an entry (TC-GA-079); the played graph, the marks,
// the jumps and boundary checks, the comparison and the layout come with T-02 to T-05.
import { entryText, reasonText, recordHead, recordKindWords, entriesInOrder } from './change-list.js';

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
  const part = el('div', { 'data-replay': '', class: 'replay', role: 'group', 'aria-label': 'replay' },
    el('div', { class: 'replay-controls' }, el('label', {}, 'From ', fromChoice), el('label', {}, 'To ', toChoice), start, back, forward, end, compare),
    line, list);
  const { historyRow } = viewer.areas();
  historyRow.insertBefore(part, historyRow.querySelector('[data-later=REPLAY]').parentElement);      // before the later lines, which stay (D-695)

  let records = [];        // route 7's items of the open graph
  let shownVersion = null; // the version the history shows; its record is listed (D-700)
  let asked = 0;           // the newest route 7 call; an older answer is dropped
  let mode = 'record';
  let steps = [];
  let step = 0;
  let from = null;
  let to = null;

  const recordOf = (v) => records.find((r) => r.version === v);
  const offer = (control, on) => (on ? control.removeAttribute('disabled') : control.setAttribute('disabled', ''));

  /** a record as list items: its head (with the kind in words) and one item per entry (REQ-GA-091 to 095) */
  function recordItems(record) {
    const words = recordKindWords(record);
    const head = el('li', { 'data-record-head': String(record.version), class: 'record-head' }, recordHead(record));
    if (words) head.append(' · ', el('span', { 'data-record-kind': '' }, words));
    return [head, ...entriesInOrder(record).map((e) => el('li', { 'data-entry': `${record.version}.${e.n}`, class: 'record-entry' },
      el('span', { 'data-entry-text': '' }, entryText(e)), ' · ', el('span', { 'data-reason': '' }, reasonText(e))))];
  }

  /** the records listed: the version shown in record mode, every version of the span in a playback */
  function listedRecords() {
    if (mode === 'playback') return records.filter((r) => r.version > from && r.version <= to);
    const shown = recordOf(shownVersion);
    return shown ? [shown] : [];
  }

  function lineText() {
    if (mode !== 'playback') return '';
    if (step === 0) return `${steps.length} steps from version ${from} to version ${to}`;
    const s = steps[step - 1];
    return `version ${s.version}, entry ${s.n}: ${entryText(s.entry)}`;
  }

  function choices(select, chosen) {
    select.replaceChildren(...records.map((r) => el('option', { value: String(r.version) }, `version ${r.version}`)));
    select.value = String(chosen ?? '');
  }

  function render() {
    list.replaceChildren(...listedRecords().flatMap(recordItems));
    line.textContent = lineText();
    choices(fromChoice, from);
    choices(toChoice, to);
    offer(start, shownVersion !== null && from < to);
    offer(back, mode === 'playback' && step > 0);
    offer(forward, mode === 'playback' && step < steps.length);
    offer(end, mode === 'playback');
  }

  /** the entries of every record after From up to To, in version and entry order */
  function spanSteps() {
    return records.filter((r) => r.version > from && r.version <= to).sort((a, b) => a.version - b.version)
      .flatMap((r) => entriesInOrder(r).map((e) => ({ kind: 'entry', version: r.version, n: e.n, op: e.op, target: e.target, jump: null, entry: e })));
  }

  /** the record follows the version shown (D-700); a playback ends when another version is shown */
  async function follow(answer) {
    const call = ++asked;
    mode = 'record';
    steps = [];
    step = 0;
    if (!answer) {
      records = [];
      shownVersion = from = to = null;
      return render();
    }
    let got;
    try {
      got = await api.changes(answer.graph.id);
    } catch {
      got = [];      // the error line of a failed route is T-03's (REQ-GA-112)
    }
    if (call !== asked) return;
    records = got;
    shownVersion = answer.version;
    const earlier = records.map((r) => r.version).filter((v) => v < shownVersion);
    from = earlier.length ? Math.max(...earlier) : shownVersion;
    to = shownVersion;
    render();
  }

  viewer.onHistory((answer) => { follow(answer); });
  fromChoice.addEventListener('change', () => { from = Number(fromChoice.value); render(); });
  toChoice.addEventListener('change', () => { to = Number(toChoice.value); render(); });
  start.addEventListener('click', () => {
    mode = 'playback';
    steps = spanSteps();
    step = 0;
    render();
  });
  forward.addEventListener('click', () => { step = Math.min(step + 1, steps.length); render(); });
  back.addEventListener('click', () => { step = Math.max(step - 1, 0); render(); });
  end.addEventListener('click', () => { mode = 'record'; steps = []; step = 0; render(); });
  render();

  return {
    /** read-only: {mode, step, steps, from, to, graph} (page-interface-note.md section 1); the played graph comes with T-02 */
    state() {
      return { mode, step, steps: steps.map(({ kind, version, n, jump, op, target }) => ({ kind, version, n, jump, op, target })), from, to, graph: null };
    },
  };
}
