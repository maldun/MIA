// REPLAY's fault wrapper, page level (G-V4.REPLAY, protected; TR-REPLAY-003, TR-REPLAY-008, D-714). It wraps the fetch of the IF-104 v3 JS mock
// and changes only the one answer a fault names; every other request goes to the mock's routes unchanged and is recorded by the mock as usual.
// The protected v3 mocks stay as they are: a faulty record can reach the page only through this stand-in, since route 7 is write-once and the
// backend refuses a record that does not play back (REQ-API-038, A-213). Each check asserts that its fault fired (`fired[name] >= 1`).
//
//   const faults = withFaults(mock, ['F1']);   // mock.fetch replaced; faults.fired.F1 counts the answers it changed

/** the entry of F1: a second entry of version 6 that changes var.in from a stale `before` (TR-REPLAY-003) */
export const F1_ENTRY = { n: 2, op: 'change_step', target: 'var.in', before: { type: 'data', value: 'stale' }, after: { type: 'data', value: 'z' }, reason: null };
/** the message of F4's refused fetch, as a browser rejects a request that got no answer */
export const F4_MESSAGE = 'NetworkError when attempting to fetch resource.';

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const routeOf = (input, origin) => new URL(String(input), origin);
const isChanges = (url) => /^\/api\/v2\/graphs\/[^/]+\/changes$/.test(url.pathname);
const isRead = (url) => /^\/api\/v2\/graphs\/[^/]+$/.test(url.pathname);

/** the record items of route 7 with `version`'s item changed by `change(item)` */
function withItem(items, version, change) {
  return items.map((item) => (item.version === version ? change(structuredClone(item)) : item));
}

const FAULTS = {
  // F1: version 6's record (sequence B) answered with a second entry from a stale `before`
  F1: { when: (url, method) => method === 'GET' && isChanges(url), async answer(real) {
    const items = await real.json();
    return json(withItem(items, 6, (item) => ({ ...item, entries: [...item.entries, structuredClone(F1_ENTRY)] })));
  } },
  // F2: version 6's record (sequence B) answered with no entries
  F2: { when: (url, method) => method === 'GET' && isChanges(url), async answer(real) {
    const items = await real.json();
    return json(withItem(items, 6, (item) => ({ ...item, entries: [] })));
  } },
  // F3: route 7 answered 500 with {"error": "internal"}
  F3: { when: (url, method) => method === 'GET' && isChanges(url), before: () => json({ error: 'internal' }, 500) },
  // F4: route 4 with ?version=6 gets no answer (the fetch is rejected)
  F4: { when: (url, method) => method === 'GET' && isRead(url) && url.searchParams.get('version') === '6',
    before: () => Promise.reject(new TypeError(F4_MESSAGE)) },
  // F5: version 5's record (sequence A) answered with its entries in the order 3, 1, 2, their `n` unchanged
  F5: { when: (url, method) => method === 'GET' && isChanges(url), async answer(real) {
    const items = await real.json();
    return json(withItem(items, 5, (item) => ({ ...item, entries: [2, 0, 1].map((i) => item.entries[i]) })));
  } },
};

/** puts the named faults in front of `mock.fetch`; returns {fired} with a counter per fault; `stop()` puts the mock's own fetch back */
export function withFaults(mock, names) {
  for (const name of names) if (!FAULTS[name]) throw new Error(`no fault ${name} (TR-REPLAY-003 names F1 to F5)`);
  const routes = mock.fetch;
  const fired = Object.fromEntries(names.map((n) => [n, 0]));
  mock.fetch = async (input, init = {}) => {
    const url = routeOf(input, mock.origin);
    const method = (init.method ?? 'GET').toUpperCase();
    const fault = names.find((n) => FAULTS[n].when(url, method));
    if (!fault) return routes(input, init);
    fired[fault] += 1;
    if (FAULTS[fault].before) {
      // recorded like every request, so the checks of the requests still see it
      mock.requests.push({ method, path: url.pathname, query: Object.fromEntries(url.searchParams), body: undefined });
      return FAULTS[fault].before();
    }
    return FAULTS[fault].answer(await routes(input, init));
  };
  return { fired, stop() { mock.fetch = routes; } };
}
