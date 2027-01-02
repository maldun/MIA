// The page's client of IF-104 (G-V4.VIEW, page-interface-note.md section 1; G-V4.EDIT adds the v3 routes, G-V4.REPLAY route 7): a non-200
// answer rejects with {status, code, detail}.

const BUILDER = '/api/builder';

export function httpApi(fetchFn, base = '/api/v2') {
  async function call(path, init, root = base) {
    const answer = await (init ? fetchFn(root + path, init) : fetchFn(root + path));
    const body = await answer.json().catch(() => ({}));
    if (answer.status !== 200 && answer.status !== 202) {      // 202: the build route has started a run (IF-106)
      const { error, ...detail } = body ?? {};
      throw { status: answer.status, code: error ?? null, detail };
    }
    return body;
  }
  const get = (path) => call(path);
  /** a write of the editor (route 8, 9, 10): JSON with the session (page-interface-note.md section 1) */
  const send = (method, path, body) => call(path, { method, credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const graph = (id) => `/graphs/${encodeURIComponent(id)}`;
  return {
    me: () => get('/me'),
    store: () => get('/store'),
    listGraphs: () => get('/graphs'),
    readGraph: (id, version) => get(graph(id) + (version === undefined || version === null ? '' : `?version=${version}`)),
    versions: (id) => get(`${graph(id)}/versions`),
    changes: (id) => get(`${graph(id)}/changes`),
    readArrangement: (id) => get(`${graph(id)}/arrangement`),
    kinds: () => get('/kinds'),
    toolbox: () => get('/toolbox'),
    check: (id, g) => send('POST', `${graph(id)}/check`, { graph: g }),
    save: (id, { graph: g, expected_version, changes }) => send('PUT', graph(id), { graph: g, expected_version, changes }),
    /** the places of every drawn step in one request (route 11, REQ-GA-141): one record per graph, no version */
    saveArrangement: (id, positions) => send('PUT', `${graph(id)}/arrangement`, { positions }),
    /** a step copied into another graph (route 14, REQ-GA-149): one request, the version shown */
    copyStep: (id, { step, target, name, version }) => send('POST', `${graph(id)}/copy-step`, { step, target, name, version }),
    /** a new, empty graph (route 15, REQ-GA-213); a description only when one was typed */
    createGraph: ({ id, kind, description }) => send('POST', '/graphs', description ? { id, kind, description } : { id, kind }),
    restore: (id, version, reason) => send('POST', `${graph(id)}/restore`, { version, reason }),
    /** the owner's trust in a code step and in the code tool (IF-104 v5 routes 16 and 18, REQ-CODE-018, 023) */
    trustStep: (id, step) => send('POST', `${graph(id)}/trust-step`, { step }),
    trustTool: (tool) => send('POST', `/toolbox/${encodeURIComponent(tool)}/trust`, {}),
    /** the record of changes of a graph, oldest first (who confirmed an item, REQ-GA-206) */
    changes: (id) => get(`${graph(id)}/changes`),
    /** the build route IF-106 (G-V4.BUILDER REQ-GA-202): the browser sets the multipart header; the run answers `{run}` */
    buildStart: (file, graphId, model) => {
      const form = new FormData();
      form.append('file', file);
      form.append('graph', graphId);
      form.append('model', model);
      return call('/runs', { method: 'POST', credentials: 'same-origin', body: form }, BUILDER);
    },
    buildResult: (run) => call(`/runs/${encodeURIComponent(run)}`, undefined, BUILDER),
  };
}
