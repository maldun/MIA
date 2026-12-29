// Stand-ins of the page checks of G-V4.BUILDER (TC-GA-200 to 207; protected, amendment A-294). The editor's helper of G-V4.EDIT stays in force and
// is reused (editorPageWith, settle): the page runs on the fake DOM over the IF-104 v3 JS mock and the IF-106 JS mock (tests/helpers/mocks/
// if_106_builder_routes.mjs), each only through its routes; one fetch sends /api/builder/runs to the IF-106 mock and everything else to the
// IF-104 mock. The hooks the checks read are those of specs/mia/goals/G-V4.BUILDER/page-interface-note.md.
//
// The graph is a context graph `ctx.t` of 40 items marked proposed. The mark is `data.proposed = {run, document, sha256, passages, original}` (A-303: as context_builder.saved_version writes it)
// (requirements.md, "proposed mark"); item i01 is named "Item 01" as its original, i02 "Item 02", and so on. A change of the graph is a change of
// this protected helper.
import { GraphApiV3Mock } from './mocks/if_104_v3_graph_api.mjs';
import { BuilderRoutesMock, ApiError } from './mocks/if_106_builder_routes.mjs';
import { editorPageWith, settle } from './graph_edit_page.mjs';

export { settle };

const two = (n) => String(n).padStart(2, '0');
const HASH = '0'.repeat(63) + '1';

/** the header of a context graph with one category `item` and one relation `leads to` (the profile of IF-301 v6's field language) */
const header = () => ({
  categories: [{ id: 'item', name: 'item', fields: [{ name: 'name', label: 'name', input: 'text', required: true }] }],
  relations: [{ name: 'leads to', from: ['item'], to: ['item'] }],
  budget: 800,
});

/** an item as a build saves it: marked proposed, with its source note and the source fields in the mark */
const proposedItem = (id, name, run = 'b0') => ({
  id, data: { type: 'item', name, source: 'doc.md', proposed: { run, document: 'doc.md', sha256: HASH, passages: [`${name} is named here.`], original: { name } } },
});
const confirmedItem = (id, name) => ({ id, data: { type: 'item', name, source: 'owner' } });

/** `ctx.t` with `total` items i01, i02, ...; the first `proposed` of them marked proposed, the others confirmed; one connection i01 -> i02 */
export function builderGraph({ total = 40, proposed = 40 } = {}) {
  const nodes = Array.from({ length: total }, (_, i) => (i < proposed ? proposedItem(`i${two(i + 1)}`, `Item ${two(i + 1)}`) : confirmedItem(`i${two(i + 1)}`, `Item ${two(i + 1)}`)));
  return { id: 'ctx.t', kind: 'context', context_graph_id: '', testbench_id: '', description: 'a graph with the proposals of a build', ...header(), nodes,
    edges: [{ id: 'e1', from: 'i01', to: 'i02', data: { relation: 'leads to', source: 'owner' } }] };
}

/** the version the editor reloads after a build of the mock's fixed run: 37 items p01 to p37, all marked proposed (other IDs than the graph's own, so a reload shows) */
export function reloadedGraph() {
  return { id: 'ctx.t', kind: 'context', context_graph_id: '', testbench_id: '', description: 'after the build', ...header(),
    nodes: Array.from({ length: 37 }, (_, i) => proposedItem(`p${two(i + 1)}`, `Item ${two(i + 1)}`, 'b1')),
    edges: [] };
}

/** the IF-106 mock's routes as a fetch answer (its start and result are plain methods): FormData `file`, `graph`, `model` in, the run's JSON out */
function builderFetch(builder, calls, afterStart) {
  const json = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  return async (url, init = {}) => {
    const method = (init.method ?? 'GET').toUpperCase();
    calls.push({ method, path: url.pathname });
    try {
      if (method === 'POST' && url.pathname === '/api/builder/runs') {
        const form = init.body;
        const file = typeof form?.get === 'function' ? form.get('file') : null;
        if (!file) return json(422, { error: 'no_file' });
        const text = typeof file === 'string' ? file : await file.text();
        const answer = builder.start('owner-session', file.name ?? 'upload.txt', text, form.get('graph'), form.get('model') ?? 'light');
        afterStart();
        return json(200, answer);
      }
      const run = /^\/api\/builder\/runs\/([^/]+)$/.exec(url.pathname);
      if (method === 'GET' && run) return json(200, builder.result('owner-session', run[1]));
      return json(404, { error: 'not_found' });
    } catch (error) {
      if (!(error instanceof ApiError)) throw error;
      return json(error.status, { error: error.code, detail: error.detail });
    }
  };
}

/**
 * the page with `ctx.t` (`graph`, 40 items marked proposed by default) open, as maldun, the owner. The IF-104 mock is `mock`, the IF-106 mock
 * `builder`, `calls` lists the requests to /api/builder/. A build the IF-106 mock accepts saves nothing itself, so the version the editor reloads
 * (`reloaded`, 37 items marked proposed) is put into the IF-104 mock when the start request is accepted.
 */
export async function builderPage({ graph = builderGraph(), reloaded = reloadedGraph() } = {}) {
  const v3 = new GraphApiV3Mock({ accounts: { maldun: 'pw-maldun', anna: 'pw-anna' } });
  v3.seed(structuredClone(graph), 'maldun');
  const login = await v3.fetch('/api/login', { method: 'POST', body: JSON.stringify({ user: 'maldun', password: 'pw-maldun' }), headers: { Origin: v3.origin } });
  if (login.status !== 200) throw new Error('login to the mock failed');
  const builder = new BuilderRoutesMock({ graphs: [graph.id] });
  const calls = [];
  const built = builderFetch(builder, calls, () => { if (reloaded) v3.seed(structuredClone(reloaded), 'maldun'); });
  const routed = { fetch: async (input, init) => {
    const url = new URL(String(input), v3.origin);
    return url.pathname.startsWith('/api/builder/') ? built(url, init) : v3.fetch(input, init);
  } };
  const page = await editorPageWith({ mock: routed });
  await page.viewer.start();
  await page.viewer.open(graph.id);
  await settle();
  return { ...page, mock: v3, builder, calls, fetch: routed.fetch };
}

/** waits (bounded, in real time: the page may poll the run on a timer) until `condition()` holds; fails naming `what` otherwise, never hangs */
export async function waitFor(condition, what, ms = 4000) {
  const end = Date.now() + ms;
  for (;;) {
    if (condition()) return;
    if (Date.now() > end) throw new Error(`timed out after ${ms} ms waiting for ${what}`);
    await new Promise((resolve) => { setTimeout(resolve, 25); });
    await settle();
  }
}

/** an element is in the page and not hidden */
export function shown(root, selector) {
  const el = root.querySelector(selector);
  return Boolean(el) && el.hidden !== true && el.getAttribute('hidden') === null;
}

/** the items the last picture of the drawing draws with a dashed outline (page-interface-note.md section 1) */
export function dashedIds(drawing) {
  return (drawing.last()?.data.nodes ?? []).filter((n) => n.shapeProperties?.borderDashes === true).map((n) => n.id);
}

/** the number of items of a working copy that carry the proposed mark */
export const marked = (working) => working.nodes.filter((n) => n.data?.proposed).length;
