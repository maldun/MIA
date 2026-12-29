// The legend of the picture (G-V4.CONTEXT T-06, REQ-GA-053 changed by D-658): what the picture draws, one item per kind of step it shows.
// A context graph lists the categories of its steps with their look (graph_app/context-look.js); a workflow graph its step types with
// VIEW's word and shape (step-marks.js kindOf, no colour: the kinds differ by shape and word, REQ-GA-026); any other kind has none.
// Names come from the graph and are put in as text only (REQ-GA-054).
import { isWorkflow, kindOf, lookOf } from './step-marks.js';
import { LOOK } from './context-look.js';

const WORKFLOW_ORDER = ['data', 'transform', 'master'];

/** [{id, text, shape, color?}] of what the graph's steps are, or null for a graph that gets no legend */
export function legendOf(graph, look = LOOK) {
  const types = [...new Set(graph.nodes.map((n) => n.data?.type))];
  if (graph.kind === 'context') {
    const header = (Array.isArray(graph.categories) ? graph.categories : []).map((c) => c?.id);
    const ordered = [...header.filter((id) => types.includes(id)), ...types.filter((t) => !header.includes(t))];
    return ordered.map((type) => {
      const { shape, color, kind } = lookOf({ data: { type } }, graph, look);
      return { id: type ?? 'unknown', text: kind, shape, color };
    });
  }
  if (!isWorkflow(graph)) return null;
  return WORKFLOW_ORDER.filter((t) => types.includes(t)).map((type) => {
    const { shape, kind } = kindOf({ data: { type } }, true);
    return { id: type, text: kind, shape };
  });
}

/** fills `place` with the items (a swatch in the item's shape and colour, then the name as text); hidden when there is no legend */
export function showLegend(place, items) {
  const doc = place.ownerDocument ?? document;
  place.replaceChildren(...(items ?? []).map((i) => {
    const swatch = doc.createElement('span');
    swatch.setAttribute('class', 'legend-swatch');
    swatch.setAttribute('aria-hidden', 'true');
    // the colour is a token name of the page's own table, never text of the graph
    if (i.color) swatch.setAttribute('style', `border-color: var(${i.color})`);
    const item = doc.createElement('li');
    item.setAttribute('data-legend-item', i.id);
    item.setAttribute('data-shape', i.shape);
    if (i.color) item.setAttribute('data-color', i.color);
    item.append(swatch, doc.createTextNode(i.text));
    return item;
  }));
  place.hidden = !items || items.length === 0;
}
