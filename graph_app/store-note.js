// What the page says about the store it reads (REQ-GA-018, IF-104 v2 route 2). Pure; text only, never a control.

/** "files, reachable" or "database, not reachable"; the copy is named once G-V4.GRAPHSTORE.TRANSFER shows one (`shown` = copy) */
export function storeEntry(answer) {
  const line = `${answer.store}, ${answer.reachable ? 'reachable' : 'not reachable'}`;
  return answer.shown === 'copy' ? `${line}; showing the copy` : line;
}

/** the status bar line of a shown graph: ID, kind, version (and the newest when an older one is shown), who stored it and when, and its edit
 *  state `editing`, `editable` or `read-only` (REQ-GA-017 changed, A-213); VIEW's page without an editor offers no Edit, so read-only */
export function graphStatus({ graph, version, current, author, time }, editState = 'read-only') {
  const which = version === current ? `version ${version}` : `version ${version} of ${current}`;
  return `${graph.id} · ${graph.kind ?? 'workflow'} · ${which} · stored by ${author} · ${time} · ${editState}`;
}

/** the read-only reason of the band (REQ-GA-154) */
export const LIVE_AWAY_SENTENCE = "Changing is not possible now: the live store does not answer. What you see is MIA's copy.";

/** route 2 says whether the live store answers; an answer without the key (IF-104 v2) means it does (REQ-GA-153) */
export const liveReachable = (answer) => answer?.live_reachable !== false;

/** what "Try again" adds when the live store still does not answer, with the time of the try (REQ-GA-159) */
export function triedAgain(when) {
  const two = (n) => String(n).padStart(2, '0');
  return `Tried again at ${two(when.getHours())}:${two(when.getMinutes())}:${two(when.getSeconds())}: the live store still does not answer.`;
}

/** the band line of a write whose copy lags (REQ-GA-157); null when the answer says nothing of it */
export const keptLine = (answer) => (answer?.copy === 'behind'
  ? `Kept in the live store as version ${answer.version}; MIA's copy gets it at the next sync.` : null);
