// The page's client of IF-104 (G-V4.VIEW, page-interface-note.md section 1; G-V4.EDIT adds the v3 routes): a non-200 answer rejects with
// {status, code, detail}.

export function httpApi(fetchFn, base = '/api/v2') {
  async function get(path) {
    const answer = await fetchFn(base + path);
    const body = await answer.json().catch(() => ({}));
    if (answer.status !== 200) {
      const { error, ...detail } = body ?? {};
      throw { status: answer.status, code: error ?? null, detail };
    }
    return body;
  }
  const graph = (id) => `/graphs/${encodeURIComponent(id)}`;
  // G-V4.EDIT stubs of Plan step 4 (page-interface-note.md section 1), written test-first in Implement
  const notWritten = () => { throw new Error('not written'); };
  return {
    me: () => get('/me'),
    store: () => get('/store'),
    listGraphs: () => get('/graphs'),
    readGraph: (id, version) => get(graph(id) + (version === undefined || version === null ? '' : `?version=${version}`)),
    versions: (id) => get(`${graph(id)}/versions`),
    readArrangement: (id) => get(`${graph(id)}/arrangement`),
    kinds: notWritten,
    toolbox: notWritten,
    check: (id, graph) => notWritten(),
    save: (id, body) => notWritten(),
    restore: (id, version, reason) => notWritten(),
  };
}
