// The picture of a stored graph as the drawing gets it (R6, written again for REQ-GA-024 to 028; page-interface-note.md section 3). Pure.
import { isWorkflow, kindOf, marksOf, lookOf } from './step-marks.js';
import { LOOK } from './context-look.js';
import { missingSteps } from './problems.js';

/** {nodes, edges} for the drawing: every stored step and connection (REQ-GA-024), a marked missing step for each end that is not there,
 *  its connections dashed (REQ-GA-025); labels are plain text (REQ-GA-029). A context graph shows names and relations, cut after `limit`
 *  characters (REQ-GA-215, 217) */
export function pictureOf({ graph, steps = {}, problems = [], look = LOOK, limit }) {
  const workflow = isWorkflow(graph);
  const context = graph.kind === 'context';
  const missing = missingSteps(problems);
  const once = graph.nodes.filter((n, i) => graph.nodes.findIndex((m) => m.id === n.id) === i);      // a step ID used twice is drawn once; the problem names it
  const nodes = once.map((n) => {
    if (context) {
      const { shape, color, kind } = lookOf(n, graph, look);     // REQ-GA-052: the category's look and name
      // REQ-GA-200: an item marked proposed is drawn with a dashed outline; the panel says so in words (REQ-GA-216)
      const name = shortened(textOf(n.data?.name) ?? textOf(n.data?.title) ?? n.id, limit);
      return { id: n.id, label: labelOf(name, kind, []), shape, color, kind, marks: [], missing: false,
        ...(n.data?.proposed ? { shapeProperties: { borderDashes: true } } : {}) };
    }
    const { shape, kind } = kindOf(n, workflow);
    const marks = workflow ? marksOf(steps[n.id]) : [];
    return { id: n.id, label: labelOf(n.id, kind, marks), shape, kind, marks, missing: false };
  });
  for (const id of missing) nodes.push({ id, label: labelOf(id, 'missing step', []), shape: 'box', kind: 'missing step', marks: [], missing: true });
  const gone = new Set(missing);
  const edges = graph.edges.map((e) => {
    const relation = context ? textOf(e.data?.relation) : null;      // REQ-GA-217
    return { id: e.id, from: e.from, to: e.to, arrows: 'to', dashes: gone.has(e.from) || gone.has(e.to),
      ...(relation ? { label: shortened(relation, limit) } : {}) };
  });
  return { nodes, edges };
}

/** a stored value as text to show: null unless it is a text that is not blank */
const textOf = (value) => (typeof value === 'string' && value.trim() ? value : null);

/** `text` on one line (a break would add a label line), and when longer than `limit` characters its first `limit - 1` and an ellipsis;
 *  counted by code point, so an emoji is not cut in half. Without a usable limit it stays whole: the number is the backend's (REQ-GA-215) */
export function shortened(text, limit) {
  const line = text.replace(/\r\n|[\r\n\u2028\u2029]/g, ' ');
  const characters = [...line];
  if (!Number.isInteger(limit) || limit < 1 || characters.length <= limit) return line;
  return `${characters.slice(0, limit - 1).join('')}\u2026`;
}

/** the text on a step: its ID, then its kind in words and its marks */
export function labelOf(id, kind, marks) {
  return `${id}\n${[kind, ...marks].join(' · ')}`;
}
