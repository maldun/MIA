// The left column's content (R6, written again for REQ-GA-036, 037, 044 and the hooks of page-interface-note.md section 2). Pure: values
// in, [name, label, value] out; the page puts them in as text only (REQ-GA-029).

const word = (v) => (v === true ? 'yes' : v === false ? 'no' : v === null || v === undefined || v === '' ? 'none' : String(v));

/** the known values of a step: its kind, the tool of a processing or loop-controlling step, and for such a step its
 *  trust, lifecycle, reason, whether it changed since trusted and whether it holds code (REQ-GA-036, 037) */
export function stepFields(step, kind, info) {
  const rows = [['kind', 'kind', kind]];
  if (step.data?.toolbox_id !== undefined) rows.push(['toolbox_id', 'toolbox ID', step.data.toolbox_id]);
  if (kind === 'processing' || kind === 'loop-controlling') {
    // an entry without trust data is untrusted, and the column says why (REQ-GA-037 changed)
    const { trust = 'untrusted', lifecycle, reason = 'it is not in the toolbox', changed_since_trusted: changed = false, code = false } = info ?? {};
    rows.push(['trust', 'trust', trust], ['lifecycle', 'lifecycle', lifecycle], ['reason', 'reason', reason], ['changed_since_trusted', 'changed since trusted', changed],
      ['code', 'holds code', code]);
  }
  return rows.map(([name, label, value]) => [name, label, word(value)]);
}

const CODE_TOOL = 'code.python';
const ownersCode = (info, me) => me?.owner === true && info?.code === true;

/** [name, text] of the owner's action on a selected code step: to trust its code as it is stored now (REQ-CODE-018); the text says whether the
 *  code is new, changed since it was trusted, or trusted already */
export function stepActions(step, kind, info, me) {
  if (!ownersCode(info, me)) return [];
  const text = !info.step_trust ? 'Trust this code' : info.changed_since_trusted ? 'Trust this changed code' : 'Trust this code again';
  return [['trust_step', text]];
}

/** [name, text] of the owner's action on a code step while its code tool is untrusted (REQ-CODE-023); apart from stepActions, because the two
 *  trusts are two decisions (D-729), and for no other tool (D-747) */
export function toolActions(step, kind, info, me) {
  return ownersCode(info, me) && step.data?.toolbox_id === CODE_TOOL && info.trust !== 'trusted' ? [['trust_tool', 'Trust the code tool']] : [];
}

/** a step's ID as text to copy (REQ-GA-218) and, for a stored step of a context graph, its state apart from its category (REQ-GA-216) */
export function identityFields(id, step, context) {
  const rows = [['id', 'ID', id]];
  if (context && step) rows.push(['state', 'State', step.data?.proposed ? 'proposed' : 'confirmed']);
  return rows;
}

/** the known values of a connection: its ends, its role and, in a context graph, its relation in full (REQ-GA-217) */
export function connectionFields(edge, context = false) {
  const rows = [['from', 'from', edge.from], ['to', 'to', edge.to], ['role', 'role', edge.data?.role]];
  if (context) rows.push(['relation', 'relation', edge.data?.relation]);
  return rows.map(([name, label, value]) => [name, label, word(value)]);
}

/** the full stored text of a step or a connection */
export const storedText = (item) => JSON.stringify(item, null, 2);
