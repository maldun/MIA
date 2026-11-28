// The page's client of IF-104 (G-V4.VIEW, page-interface-note.md section 1; G-V4.EDIT adds the v3 routes): a non-200 answer rejects with
// {status, code, detail}.

export function httpApi(fetchFn, base = '/api/v2') {
  async function call(path, init) {
    const answer = await (init ? fetchFn(base + path, init) : fetchFn(base + path));
    const body = await answer.json().catch(() => ({}));
    if (answer.status !== 200) {
      const { error, ...detail } = body ?? {};
      throw { status: answer.status, code: error ?? null, detail };
    }
    return body;
  }
  const get = (path) => call(path);
  /** a write of the editor (route 8, 9, 10): JSON with the session (page-interface-note.md section 1) */
  const send = (method, path, body) => call(path, { method, credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const graph = (id) => `/graphs/${encodeURIComponent(id)}`;
  // G-V4.EDIT stub of Plan step 4 for T-05's toolbox (page-interface-note.md section 1)
  const notWritten = () => { throw new Error('not written'); };
  return {
    me: () => get('/me'),
    store: () => get('/store'),
    listGraphs: () => get('/graphs'),
    readGraph: (id, version) => get(graph(id) + (version === undefined || version === null ? '' : `?version=${version}`)),
    versions: (id) => get(`${graph(id)}/versions`),
    readArrangement: (id) => get(`${graph(id)}/arrangement`),
    kinds: () => get('/kinds'),
    toolbox: notWritten,
    check: (id, g) => send('POST', `${graph(id)}/check`, { graph: g }),
    save: (id, { graph: g, expected_version, changes }) => send('PUT', graph(id), { graph: g, expected_version, changes }),
    restore: (id, version, reason) => send('POST', `${graph(id)}/restore`, { version, reason }),
  };
}
