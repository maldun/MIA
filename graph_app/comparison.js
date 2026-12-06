// The comparison of two versions (part comparison, G-V4.REPLAY, page-interface-note.md section 1): the net difference from the earlier
// version's content to the later one's, as `derive` of graph_api_v2.py gives it and in its order (REQ-GA-113, 129), not the records in
// between (D-691). Pure: the page and the contract runner call the same function. Behaviour after round 02's `compare.js` (reuse map R4).
import { headerOf } from './playback.js';

const clone = (x) => structuredClone(x ?? null);
/** a JSON value with the keys of every object sorted: equal strings mean equal as Python's == finds them */
const sortedKeys = (v) => (Array.isArray(v) ? v.map(sortedKeys)
  : v !== null && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortedKeys(v[k])])) : v);
const sameValue = (a, b) => JSON.stringify(sortedKeys(a ?? null)) === JSON.stringify(sortedKeys(b ?? null));
const dataOf = (item) => clone(item.data && Object.keys(item.data).length ? item.data : {});
const linkOf = (e) => ({ from: e.from, to: e.to, data: dataOf(e) });
const entry = (op, target, before, after) => ({ op, target, before, after, reason: null });

/** the entries that lead from `before` to `after` (`derive`): connections removed, steps removed (each with its connections), steps added,
 *  steps changed, connections added and changed, then one `change_header` per changed description or header field; never changes its input */
export function difference(before, after) {
  // Maps keep the order of the graph, as Python's dicts do, also for IDs that look like numbers
  const bn = new Map(before.nodes.map((n) => [n.id, dataOf(n)]));
  const an = new Map(after.nodes.map((n) => [n.id, dataOf(n)]));
  const be = new Map(before.edges.map((e) => [e.id, linkOf(e)]));
  const ae = new Map(after.edges.map((e) => [e.id, linkOf(e)]));
  const gone = [...bn.keys()].filter((id) => !an.has(id));
  const out = [...be].filter(([id, e]) => !ae.has(id) && !gone.includes(e.from) && !gone.includes(e.to))
    .map(([id, e]) => entry('remove_connection', id, e, null));
  for (const id of gone) {
    const connections = [...be].filter(([, e]) => e.from === id || e.to === id).map(([k, e]) => ({ id: k, ...clone(e) }));
    out.push({ ...entry('remove_step', id, bn.get(id), null), connections });
  }
  for (const [id, d] of an) if (!bn.has(id)) out.push(entry('add_step', id, null, d));
  for (const [id, d] of an) if (bn.has(id) && !sameValue(bn.get(id), d)) out.push(entry('change_step', id, bn.get(id), d));
  for (const [id, e] of ae) {
    if (!be.has(id)) out.push(entry('add_connection', id, null, e));
    else if (!sameValue(be.get(id), e)) out.push(entry('change_connection', id, be.get(id), e));
  }
  const old = headerOf(before);
  for (const [field, value] of Object.entries(headerOf(after))) {
    if (!sameValue(old[field], value)) out.push(entry('change_header', field, clone(old[field]), clone(value)));
  }
  return out;
}
