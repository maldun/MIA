// PROTOTYPE round 05 CP24 (G-V4.EDIT): the page's client of the prototype backend. VIEW's reader (graph_app/api.js) plus the routes the editor needs
// (kinds, toolbox, check, keep, restore, arrangement save). A non-2xx answer rejects with {status, code, detail, body}.

export function editApi(fetchFn, base = '/api/v2') {
  async function call(path, method = 'GET', body) {
    const init = body === undefined ? { method } : { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
    const answer = await fetchFn(base + path, init);
    const data = await answer.json().catch(() => ({}));
    if (answer.status < 200 || answer.status > 299) {
      const { error, ...detail } = data ?? {};
      throw { status: answer.status, code: error ?? null, detail, body: data };
    }
    return data;
  }
  const graph = (id) => `/graphs/${encodeURIComponent(id)}`;
  return {
    me: () => call('/me'),
    // the prototype has no store route of IF-104 v2; its status route says whether the live store answers and whether a copy is read
    store: async () => {
      const s = await call('/status');
      return { store: 'files', reachable: s.live !== 'unreachable', shown: s.split ? 'copy' : 'live' };
    },
    listGraphs: () => call('/graphs'),
    readGraph: (id, version) => call(graph(id) + (version === undefined || version === null ? '' : `?version=${version}`)),
    versions: (id) => call(`${graph(id)}/versions`),
    readArrangement: (id) => call(`${graph(id)}/arrangement`),
    kinds: () => call('/kinds'),
    toolbox: () => call('/toolbox'),
    check: (id, g) => call(`${graph(id)}/check`, 'POST', { graph: g }),
    keep: (id, g, expectedVersion, changes) => call(graph(id), 'PUT', { graph: g, expected_version: expectedVersion, changes }),
    restore: (id, version) => call(`${graph(id)}/restore`, 'POST', { version }),
    saveArrangement: (id, positions) => call(`${graph(id)}/arrangement`, 'PUT', { positions }),
  };
}
