// The drawing on the vendored vis-network (G-V4.VIEW, page-interface-note.md section 3) and the browser's read-only test hook
// (`window.graphViewTest`, TR-VIEW-010, 013). Colours and the font come from the design tokens as the browser resolves them (REQ-GA-016);
// one fixed seed and solver settle a graph the same way on every opening (REQ-GA-031); a dropped step is held where it was dropped (REQ-GA-032).
// The solver is off once the picture has settled, so a step stays where it is without `fixed`: a step handed with `fixed` (a saved place) is
// released then and a dropped step is never fixed, so both can be dragged again (REQ-GA-064, D-670). A drag moves the step or the view in every
// mode (REQ-GA-219); in edit mode a drag with Shift held from one step to another is a connection and moves nothing (REQ-GA-220).
import { layered } from './arrangement.js';
import { THEME_CHANGED } from './theme.js';

const SMOOTH = { rounded: { enabled: true, type: 'cubicBezier', forceDirection: 'horizontal', roundness: 0.6 }, straight: false };

/** a CSS value resolved by the browser, e.g. var(--text) -> rgb(...): vis-network draws on a canvas and does not read CSS variables */
function resolved(doc, prop, value) {
  const probe = doc.createElement('span');
  probe.style.setProperty(prop, value);
  doc.body.append(probe);
  const out = getComputedStyle(probe).getPropertyValue(prop);
  probe.remove();
  return out;
}

/** the tokens of the replay part's three marks (G-V4.REPLAY, REQ-GA-116): the main app's tokens, which tokens.css must not extend (REQ-GA-014) */
const MARK_TOKENS = { added: '--ok', removed: '--danger', changed: '--warn' };

function tokens(doc) {
  const colour = (name) => resolved(doc, 'color', `var(${name})`);
  return { text: colour('--text'), muted: colour('--text-muted'), fill: colour('--glass-solid'), border: colour('--text-muted'), accent: colour('--accent'),
    danger: colour('--danger'), font: resolved(doc, 'font-family', 'var(--font-sans)'), look: once(colour),
    marks: Object.fromEntries(Object.entries(MARK_TOKENS).map(([word, name]) => [word, colour(name)])) };
}

/** a token resolved once per colour scheme: the colours of a context graph's categories (REQ-GA-052) */
function once(colour) {
  const known = new Map();
  return (name) => known.get(name) ?? known.set(name, colour(name)).get(name);
}

/** a step of a context graph: the border in its category's colour from the page-side table, wider so the colour reads (REQ-GA-052); a replay mark keeps its own border */
function categoryColour(node, n, t) {
  if (!n.color || n.missing || n.change) return;
  node.color.border = t.look(n.color);
  node.borderWidth = 2;
}

/** the loop-controlling step: vis draws the label of its own hexagon outside the shape, so the hexagon is drawn around its text here */
function hexagon(t, look, change) {
  return ({ ctx, x, y, state, label }) => {
    const lines = String(label ?? '').split('\n');
    ctx.font = `14px ${t.font}`;
    const lineHeight = 17, width = Math.max(...lines.map((l) => ctx.measureText(l).width)) + 44, height = lines.length * lineHeight + 20, tip = Math.min(18, height / 2);
    return {
      drawNode() {
        ctx.save();
        ctx.beginPath();
        [[x - width / 2, y], [x - width / 2 + tip, y - height / 2], [x + width / 2 - tip, y - height / 2], [x + width / 2, y], [x + width / 2 - tip, y + height / 2],
          [x - width / 2 + tip, y + height / 2]].forEach(([px, py], i) => (i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)));
        ctx.closePath();
        ctx.fillStyle = t.fill;
        ctx.fill();
        ctx.lineWidth = state?.selected || change ? 3 : look.untrusted ? 2 : 1;
        // a marked step is stroked in its mark colour like visNode's border (REQ-GA-100, 116); selection stays visible only without a mark, as there
        ctx.strokeStyle = change ? t.marks[change] : look.untrusted ? t.danger : state?.selected ? t.accent : t.border;
        if (look.dashed) ctx.setLineDash([4, 3]);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = t.text;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        lines.forEach((line, i) => ctx.fillText(line, x, y - ((lines.length - 1) * lineHeight) / 2 + i * lineHeight));
        ctx.restore();
      },
      nodeDimensions: { width, height },
    };
  };
}

/** a node of the page (section 3) as vis-network takes it; an untrusted step gets a solid 2 px border in `--danger`, a missing step a dashed
 *  one in `--text-muted`, so the two differ at a glance (REQ-GA-158, D-796). A step marked by the replay part
 *  (`change`, G-V4.REPLAY section 2) gets a wide border in its mark's colour, a removed one dashed; its word is in the label it is handed
 *  (REQ-GA-100, 116) */
function visNode(n, t) {
  const untrusted = !n.missing && n.marks.includes('untrusted');
  const dashed = n.missing || n.change === 'removed';
  const proposed = n.shapeProperties?.borderDashes === true;      // an item still to confirm (REQ-GA-200): dashed, but in its category's colour, not the danger colour
  const node = { id: n.id, label: n.label, font: { color: n.missing ? t.muted : t.text, face: t.font, multi: false },
    color: { background: t.fill, border: n.change ? t.marks[n.change] : untrusted ? t.danger : t.border, highlight: { background: t.fill, border: t.accent }, hover: { background: t.fill, border: t.accent } },
    shapeProperties: { borderDashes: dashed || proposed ? [4, 3] : false }, borderWidth: n.change ? 3 : untrusted ? 2 : 1, borderWidthSelected: 3, margin: 10 };
  categoryColour(node, n, t);
  if (n.shape === 'hexagon') Object.assign(node, { shape: 'custom', ctxRenderer: hexagon(t, { dashed, untrusted }, n.change) });
  else node.shape = n.shape;
  for (const key of ['x', 'y', 'level']) if (n[key] !== undefined) node[key] = n[key];
  if (n.fixed) node.fixed = true;
  return node;
}

/** vis-network keeps a drag with Shift for its selection box and reports no dragStart, so on a gesture that begins on a step it is handed
 *  events without Shift; from empty ground it gets the Shift of the start throughout, so only the Shift at the start counts (REQ-GA-220).
 *  `begin(step, shift)` and `end(cancelled)` tell the drawing about the gesture; the move and up events are heard on the window, so also outside the picture */
function watchGesture(container, win, network, begin, end) {
  let seen = null;      // the Shift the library is to read for the gesture that is running
  const mask = (event) => { Object.defineProperty(event, 'shiftKey', { value: seen }); };
  const listen = (target, name, fn) => target.addEventListener?.(name, fn, true);       // capture: before the library's own listeners
  listen(container, 'pointerdown', (event) => {
    if (event.isPrimary === false) return;
    const box = container.getBoundingClientRect();
    const step = network.getNodeAt({ x: event.clientX - box.left, y: event.clientY - box.top });
    const shift = event.shiftKey;
    seen = shift && step === undefined;
    begin(step, shift);
    mask(event);
  });
  listen(win, 'pointermove', (event) => { if (seen !== null) mask(event); });
  for (const name of ['pointerup', 'pointercancel']) {
    listen(win, name, (event) => {
      if (seen === null) return;
      mask(event);
      seen = null;
      end(name === 'pointercancel');
    });
  }
}

/** start places for the solver: the steps without a place begin in their layer, left to right, so a workflow settles reading from left to
 *  right instead of in a tall column the view must zoom far out for; the solver only relaxes them from there (deterministic, REQ-GA-031) */
function startPlaces(nodes, edges) {
  const level = Object.fromEntries(layered(nodes, edges).map((n) => [n.id, n.level]));
  const rank = {};
  return nodes.map((n) => {
    if (n.x !== undefined) return n;
    const l = level[n.id];
    rank[l] = (rank[l] ?? 0) + 1;
    return { ...n, x: l * 220, y: (rank[l] % 2 ? 1 : -1) * Math.floor(rank[l] / 2) * 110 };
  });
}

/** a connection as vis-network takes it, with its label if it has one (REQ-GA-217); one marked by the replay part is wide, in its mark's
 *  colour, and its label is the mark's word (G-V4.REPLAY section 2, REQ-GA-116) */
function visEdge(e, t) {
  const edge = { id: e.id, from: e.from, to: e.to, dashes: Boolean(e.dashes) || e.change === 'removed', width: e.change ? 3 : 1 };
  if (e.label) edge.label = e.label;
  if (e.change) edge.color = { color: t.marks[e.change], highlight: t.marks[e.change] };
  return edge;
}

function visOptions(o, t) {
  const layered = o.layout === 'layered';
  return {
    layout: { randomSeed: o.seed, improvedLayout: true, hierarchical: layered ? { enabled: true, direction: 'LR', sortMethod: 'directed', levelSeparation: 220 } : { enabled: false } },
    physics: { enabled: o.physics && !layered, solver: o.solver, stabilization: { enabled: true, iterations: 400, fit: true },
      barnesHut: { gravitationalConstant: -2500, springLength: 140, avoidOverlap: 0.6 } },
    edges: { arrows: { to: { enabled: true } }, smooth: SMOOTH[o.edges] ?? SMOOTH.rounded, color: { color: t.muted, highlight: t.accent },
      font: { color: t.muted, face: t.font, strokeColor: t.fill } },      // the halo in a token: the library's white one hides a label in the dark
    interaction: { hover: true, keyboard: false, selectConnectedEdges: false, multiselect: true },
  };
}

export function visDrawing(container, vis, win = globalThis) {
  const doc = container.ownerDocument;
  let nodes = new vis.DataSet();
  let edges = new vis.DataSet();
  const network = new vis.Network(container, { nodes, edges }, {});
  let options = {};
  let colours = tokens(doc);
  let dragEnd = () => {};
  let stabilized = () => {};
  let select = () => {};
  let connect = () => {};
  let connecting = false;
  let connectFrom = null;
  let shiftDrag = false;    // the drag under way began with Shift held
  let held = new Set();     // the steps with a saved or dropped place: fixed only while the solver runs (REQ-GA-032, 064)
  const hook = { settled: false };

  const hold = (on) => nodes.update([...held].filter((id) => nodes.get(id)).map((id) => ({ id, fixed: on })));
  const movable = (on) => network.setOptions({ interaction: { dragNodes: on, dragView: on } });
  let frozen = false;       // a connecting drag moves neither the step nor the view (REQ-GA-220)
  const freeze = (on) => { if (on !== frozen) { frozen = on; movable(!on); } };
  watchGesture(container, win, network, (step, shift) => {
    shiftDrag = shift;
    freeze(connecting && shift && step !== undefined);
  }, (cancelled) => {
    if (cancelled) shiftDrag = false;
    freeze(false);
  });
  const settle = () => {
    hook.settled = true;
    network.setOptions({ physics: { enabled: false } });      // still from here on: a settled graph keeps its places (REQ-GA-031, 032)
    hold(false);
    stabilized();
  };
  network.on('stabilizationIterationsDone', settle);
  network.on('dragStart', ({ pointer, event }) => {
    shiftDrag ||= Boolean(event?.srcEvent?.shiftKey);
    connectFrom = network.getNodeAt(pointer.DOM) ?? null;
  });
  network.on('dragEnd', ({ nodes: dragged, pointer }) => {
    const linking = connecting && shiftDrag;
    shiftDrag = false;
    if (linking) {
      const to = network.getNodeAt(pointer.DOM);
      if (connectFrom !== null && to !== undefined && to !== connectFrom) connect({ from: connectFrom, to });
      connectFrom = null;
      return;
    }
    for (const id of dragged) {
      const { x, y } = network.getPosition(id);
      nodes.update({ id, x, y });
      held.add(id);
      dragEnd({ id, x, y });
    }
  });
  // Ctrl or Cmd with a click adds to the selection (vis-network's multiselect); several steps are {steps} (REQ-GA-201)
  network.on('click', ({ nodes: picked, edges: links }) => {
    const steps = network.getSelectedNodes?.() ?? picked;
    select(steps.length > 1 ? { steps } : picked[0] ? { step: picked[0] } : links[0] ? { connection: links[0] } : {});
  });
  // a light/dark change (the system's scheme, or the main app's choice: theme.js) re-colours what is shown in place; a new show() would
  // settle the graph again and lose the dropped places (V-2, REQ-GA-032)
  const recolour = () => {
    colours = tokens(doc);
    nodes.update(drawing.data.nodes.map((n) => {
      const { id, font, color, ctxRenderer } = visNode(n, colours);
      return ctxRenderer ? { id, font, color, ctxRenderer } : { id, font, color };
    }));
    edges.update(drawing.data.edges.filter((e) => e.change).map((e) => ({ id: e.id, color: visEdge(e, colours).color })));
    network.setOptions({ edges: visOptions(options, colours).edges });
  };
  win.matchMedia?.('(prefers-color-scheme: dark)').addEventListener?.('change', recolour);
  win.addEventListener?.(THEME_CHANGED, recolour);

  const drawing = {
    data: { nodes: [], edges: [] },
    show(data, o) {
      drawing.data = data;
      options = { ...o };
      hook.settled = false;
      network.setOptions(visOptions(options, colours));
      const settling = options.physics && options.layout !== 'layered';
      nodes = new vis.DataSet((settling ? startPlaces(data.nodes, data.edges) : data.nodes).map((n) => visNode(n, colours)));
      held = new Set(data.nodes.filter((n) => n.fixed).map((n) => n.id));
      // setData stabilizes once when physics is on (and fires stabilizationIterationsDone); a second stabilize() here would move the steps
      // again after `settled` was reported, so a step read or dragged in between would jump (found by TC-GA-037)
      edges = new vis.DataSet(data.edges.map((e) => visEdge(e, colours)));
      network.setData({ nodes, edges });
      if (!settling) win.setTimeout(settle, 0);
    },
    setOptions(o) {
      const switchedOn = o.physics === true && !options.physics;
      options = { ...options, ...o };
      network.setOptions({ edges: { smooth: SMOOTH[options.edges] ?? SMOOTH.rounded } });
      // settle again only when the arrangement is switched on, and without moving the view: the places the owner sees stay (REQ-GA-032, TC-GA-037)
      if (switchedOn && options.layout !== 'layered') {
        hook.settled = false;
        hold(true);
        network.setOptions({ physics: { enabled: true, stabilization: { enabled: true, iterations: 400, fit: false } } });
        network.stabilize(400);
      }
    },
    positions() {
      return Object.fromEntries(Object.entries(network.getPositions()).map(([id, p]) => [id, { x: Math.round(p.x), y: Math.round(p.y) }]));
    },
    onDragEnd(fn) { dragEnd = fn; },
    onStabilized(fn) { stabilized = fn; },
    /** the owner's click in the picture: {step}, {connection} or {} for empty space (added to section 3 in T-12, see the log) */
    onSelect(fn) { select = fn; },
    /** edit mode: a Shift-drag from one step to another is a connection and moves nothing (REQ-GA-220); a plain drag moves the step or the
     *  view as outside edit mode (REQ-GA-219) */
    setConnecting(on) {
      connecting = Boolean(on);
      movable(true);
    },
    /** the steps selected in the picture, as the editor's selection (REQ-GA-201) */
    selectSteps(ids) { network.selectNodes(ids.filter((id) => nodes.get(id))); },
    /** fn({from, to}) when a connecting drag ends on another step; a drag onto its own step or onto empty space calls nothing */
    onConnect(fn) { connect = fn; },
  };

  win.graphViewTest = Object.assign(hook, {
    positions: () => drawing.positions(),
    domPosition(id) {
      const p = network.canvasToDOM(network.getPosition(id));
      const box = container.getBoundingClientRect();
      return { x: box.left + p.x, y: box.top + p.y };
    },
    labels: () => Object.fromEntries(nodes.get().map((n) => [n.id, n.label])),
    labelColour: () => colours.text,
    /** the colours of the replay part's three marks as the browser resolves them (G-V4.REPLAY page-interface-note.md section 3) */
    markColours: () => ({ ...colours.marks }),
    /** a drawn step's border as handed to vis-network (G-V4.EDITPLUS page-interface-note.md section 2, REQ-GA-158) */
    border(id) {
      const n = nodes.get(id);
      return n ? { colour: n.color.border, dashed: Boolean(n.shapeProperties?.borderDashes), width: n.borderWidth } : null;
    },
  });
  return drawing;
}
