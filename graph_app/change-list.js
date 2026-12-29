// The change list of the replay part (N-5 part changeList, G-V4.REPLAY, REQ-GA-091 to 095): the words of a record of route 7 and of its
// entries. Pure: a record in, text out; the page puts the text into the list as text only (REQ-GA-096). Written test-first after the behaviour
// of round 02's change-log.js (reuse map R6).

const ARROW = '→';
const same = (a, b) => JSON.stringify(a ?? null) === JSON.stringify(b ?? null);
const value = (v) => (v === undefined ? '(nothing)' : JSON.stringify(v));
const ends = (c) => `${c.from} ${ARROW} ${c.to}`;

/** the fields that differ between two contents, by name, as "field: before → after" (REQ-GA-093) */
function differing(before, after) {
  const b = before ?? {};
  const a = after ?? {};
  return [...new Set([...Object.keys(b), ...Object.keys(a)])].sort().filter((k) => !same(b[k], a[k]))
    .map((k) => `${k}: ${value(b[k])} ${ARROW} ${value(a[k])}`);
}

/** a step's whole value: its type in brackets, its other fields as "field: value" */
function stepValue(data) {
  const { type, ...rest } = data ?? {};
  const fields = Object.keys(rest).sort().map((k) => `${k}: ${value(rest[k])}`);
  return `(${type ?? 'unknown'})${fields.length ? `: ${fields.join('; ')}` : ''}`;
}

const connectionData = (data) => Object.keys(data ?? {}).sort().map((k) => `${k}: ${value(data[k])}`);

/** one entry in words: its operation, its target and its value before and after (REQ-GA-093) */
export function entryText(entry) {
  const { op, target, before, after } = entry;
  switch (op) {
    case 'add_step': return `added step ${target} ${stepValue(after)}`;
    case 'remove_step': {
      const took = entry.connections?.length ? `; with ${entry.connections.length} connection${entry.connections.length === 1 ? '' : 's'}` : '';
      return `removed step ${target} ${stepValue(before)}${took}`;
    }
    case 'change_step': return `changed step ${target}: ${differing(before, after).join('; ') || 'no field differs'}`;
    case 'add_connection': return [`added connection ${target}: ${ends(after)}`, ...connectionData(after.data)].join('; ');
    case 'remove_connection': return [`removed connection ${target}: ${ends(before)}`, ...connectionData(before.data)].join('; ');
    case 'change_connection': {
      const moved = before.from !== after.from || before.to !== after.to ? [`${ends(before)} became ${ends(after)}`] : [];
      return `changed connection ${target}: ${[...moved, ...differing(before.data, after.data)].join('; ') || 'no field differs'}`;
    }
    case 'change_header': return `changed the ${target}: ${value(before)} ${ARROW} ${value(after)}`;
    case 'restore': return `restored the content of version ${target}`;
    default: return `${op} ${target}`;
  }
}

/** the entry's reason, or "no reason given" when it is empty (REQ-GA-094) */
export const reasonText = (entry) => (typeof entry.reason === 'string' && entry.reason.trim() ? entry.reason : 'no reason given');

/** the line above a record's entries: its version's account and time, and the version it started from (REQ-GA-092) */
export function recordHead(record) {
  const from = record.from_version === undefined || record.from_version === null ? '' : ` · from version ${record.from_version}`;
  return `version ${record.version} · kept by ${record.author} · ${record.time}${from}`;
}

/** how a version came about, in words, for a record that is not of kind `editor`; null for an editor record (REQ-GA-095) */
export function recordKindWords(record) {
  switch (record.kind) {
    case 'derived': return 'the entries were worked out from the difference of the two versions';
    case 'restore': return `restores version ${record.entries?.[0]?.target}`;
    case 'before_the_record': return 'kept before the record of changes existed';
    default: return null;
  }
}

/** the record's entries in the order of their n (REQ-GA-091); the record is left as it is */
export const entriesInOrder = (record) => [...(record.entries ?? [])].sort((a, b) => a.n - b.n);
