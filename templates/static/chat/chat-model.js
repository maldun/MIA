// Pure helpers of the conversation: ordering, grouping, times, links, commands. No DOM here, so node can test them
// (tests/js/chat.test.mjs).

export const GROUP_MINUTES = 5;
export const MAX_IN_DOM = 300;

export const EMOJI = {
  neutral: '😊', happy: '😄', mia: '👋', agree: '👍', disagree: '🙅', annoyed: '😒', sad: '😢',
  angry: '😠', surprised: '😮', embarrassed: '😳', smug: '😏', thinking: '🤔',
};

export function emojiFor(emotion) {
  return emotion ? EMOJI[String(emotion).toLowerCase()] ?? EMOJI.neutral : '';
}

/** inserts into a list sorted by id; a message with the same id (or the same client id) is replaced. Returns the index. */
export function upsert(list, message, atEnd = false) {
  let index = list.findIndex((m) => m.id === message.id);
  if (index < 0 && message.client_id) index = list.findIndex((m) => m.client_id === message.client_id);
  if (index >= 0) {
    list[index] = { ...list[index], ...message };
    return index;
  }
  let at = list.length;
  // a message that arrives live is the newest, whatever its id: the end message of a run keeps the id of the run, which is older than its questions (REQ-WFM-036)
  while (!atEnd && at > 0 && String(list[at - 1].id) > String(message.id)) at -= 1;
  list.splice(at, 0, message);
  return at;
}

/** the status line of a skill run (A-158, REQ-CLV-053, 054): the event {run, text} sets or replaces it, text null clears it; the clearing of another run leaves it as it is */
export function runLineState(line, event) {
  if (event?.text == null) return line && event?.run !== line.run ? line : null;
  return { run: event.run, text: event.text };
}

/** the words of the line the server sends in English (REQ-CHA-068, 070) in the language of the page; a phase name is shown as the manifest gives it */
const LINE_KEYS = { 'working': 'chat.run_line_working', 'waiting for your answer': 'chat.run_line_waiting' };
export function runLineLabel(text, t) {
  return LINE_KEYS[text] ? t(LINE_KEYS[text]) : text;
}

/** the messages as they are shown: the status line is the last element, below every message, and links to the run */
export function withRunLine(messages, line) {
  return line ? [...messages, { kind: 'run_line', run: line.run, text: line.text, href: `#run=${encodeURIComponent(line.run)}` }] : [...messages];
}

/** the oldest messages go when the list is longer than the window; returns the removed ones */
export function trimOldest(list, max = MAX_IN_DOM) {
  return list.length > max ? list.splice(0, list.length - max) : [];
}

function minutesBetween(a, b) {
  return Math.abs(new Date(a).getTime() - new Date(b).getTime()) / 60000;
}

/** who is shown above a message: MIA's name, "You" for my own messages, the account name of the other users (IF-101 `sender`) */
export function senderName(message, me, t) {
  if (message.role !== 'user') return t('app.title');
  if (message.sender && message.sender !== me) return message.sender;
  return t('chat.you');
}

/** the small text under a message that waits: its place in the queue (IF-101 `position`), or just "Waiting" for a server that sends none */
export function queueText(message, t) {
  if (message.local !== 'queued') return '';
  return message.position ? t('chat.position', { n: message.position }) : t('chat.waiting');
}

/** a message continues the group of the previous one: same sender, close in time, no system notes */
export function continuesGroup(previous, message) {
  if (!previous || previous.role !== message.role || message.role === 'system') return false;
  if ((previous.sender ?? null) !== (message.sender ?? null)) return false;      // two users in a row are two groups
  if (Boolean(previous.auto) !== Boolean(message.auto)) return false;
  return minutesBetween(previous.created, message.created) <= GROUP_MINUTES;
}

export function dayKey(iso) {
  const d = new Date(iso);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export function dayLabel(iso, now, t, locale = undefined) {
  const today = dayKey(now);
  const yesterday = dayKey(new Date(new Date(now).getTime() - 86400000));
  const key = dayKey(iso);
  if (key === today) return t('time.today');
  if (key === yesterday) return t('time.yesterday');
  return new Date(iso).toLocaleDateString(locale, { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' });
}

export function clock(iso, locale = undefined) {
  return new Date(iso).toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit' });
}

/** "now", "5 min ago", then the time of day */
export function relativeTime(iso, now, t, locale = undefined) {
  const seconds = (new Date(now).getTime() - new Date(iso).getTime()) / 1000;
  if (seconds < 45) return t('time.now');
  if (seconds < 3600) return t('time.minutes', { n: Math.max(1, Math.round(seconds / 60)) });
  return clock(iso, locale);
}

const URL_PATTERN = /https?:\/\/[^\s<>"']+[^\s<>"'.,;:!?)\]]/g;

/** splits typed text into plain parts and links ({text} | {href}) so the page can build the nodes safely */
export function linkify(text) {
  const parts = [];
  let last = 0;
  for (const match of text.matchAll(URL_PATTERN)) {
    if (match.index > last) parts.push({ text: text.slice(last, match.index) });
    parts.push({ href: match[0] });
    last = match.index + match[0].length;
  }
  if (last < text.length) parts.push({ text: text.slice(last) });
  return parts;
}

/** commands that start with what was typed ("/" shows all); only while the text is a single word starting with / */
export function filterCommands(commands, typed) {
  if (!typed.startsWith('/') || /\s/.test(typed)) return [];
  const wanted = typed.toLowerCase();
  return commands.filter((c) => c.command.startsWith(wanted));
}

const MODEL_PROFILES = ['light', 'full', 'tiny'];        // the profiles of the chat status; each has a chip.<profile> text in i18n (FB-13)

export function modelLabel(profile) {
  return MODEL_PROFILES.includes(profile) ? profile : '';
}

/** plain text for the caption: markdown marks removed, the end of a long answer (what MIA says right now) */
export function captionText(text, max = 160) {
  const plain = String(text ?? '')
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/[*_`>#~]+/g, '')
    .replace(/^\s*[-+]\s+/gm, '')
    .replace(/\s+/g, ' ')
    .trim();
  if (plain.length <= max) return plain;
  const tail = plain.slice(-max);
  const space = tail.indexOf(' ');
  return '… ' + (space > 0 && space < 30 ? tail.slice(space + 1) : tail);
}

// --- the steps behind an answer (the status block, ui/REQUIREMENTS_CORE.md 5) ---------------------------------------

/** one row per step from the events of a run: {key, node, item, state: running | done | retry | error, playful, plain} in order of appearance */
export function pipelineRows(events) {
  const rows = [];
  const byKey = new Map();
  for (const event of events ?? []) {
    if (event.kind === 'run_start' || event.kind === 'run_end') continue;
    const key = event.node ? `${event.node}:${event.item ?? ''}` : `run:${rows.length}`;
    let row = byKey.get(key);
    if (!row) {
      row = { key, node: event.node, item: event.item ?? null, state: 'running', playful: '', plain: '' };
      byKey.set(key, row);
      rows.push(row);
    }
    if (event.kind === 'start') {
      row.state = 'running';
      row.playful = event.playful || row.playful;
      row.plain = event.plain || row.plain;
    } else if (event.kind === 'done') {
      row.state = 'done';
    } else if (event.kind === 'retry') {
      row.state = 'retry';
      row.plain = event.plain || row.plain;
    } else if (event.kind === 'error') {
      row.state = 'error';
      row.plain = event.plain || row.plain;
    }
  }
  return rows;
}

/** the playful line with the accurate description in brackets */
export function pipelineLine(row) {
  return row.playful ? `${row.playful} (${row.plain})` : row.plain;
}

/** {finished, status, seconds} of a run: finished when the run_end event is there */
export function pipelineState(events) {
  const end = (events ?? []).find((e) => e.kind === 'run_end');
  return { finished: Boolean(end), status: end?.payload?.status ?? null, seconds: end?.payload?.seconds ?? null };
}

/** the line of the closed block: what happens right now, or how it went */
export function pipelineHeadline(events, t) {
  const rows = pipelineRows(events);
  const state = pipelineState(events);
  if (!state.finished) {
    const current = [...rows].reverse().find((r) => r.state === 'running' || r.state === 'retry') ?? rows[rows.length - 1];
    return current ? pipelineLine(current) : t('pipeline.working');
  }
  const base = t('pipeline.summary', { n: rows.length, s: (state.seconds ?? 0).toFixed(1) });
  return state.status === 'done' ? base : `${base} · ${t(`pipeline.status.${state.status}`)}`;
}

// REQ-RUN-002 (D-128): a command marked `confirm` (/light!, /full! switch the model for everyone) is sent only after a yes.
// commands is the list or the promise of it: a command typed before the list has loaded waits for it (N9, D-130).
// confirm(command) asks the user and resolves to true or false; send(text) sends the text as typed.
export async function sendConfirmed(text, commands, confirm, send) {
  const command = (await commands).find((c) => c.command === text.toLowerCase());
  if (command?.confirm && !(await confirm(command))) return false;
  send(text);
  return true;
}
