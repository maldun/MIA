// Stand-ins of G-V4.EDITPLUS's page checks (protected once amendment A-270 is installed; TR-EDITPLUS-002, 003, 006). The page is EDIT's page as
// tests/helpers/graph_edit_page.mjs builds it (the real viewer and editor of graph_app/ on the fake DOM over the IF-104 v3 JS mock); EDITPLUS's
// controls live in that page (specs/mia/goals/G-V4.EDITPLUS/page-interface-note.md). This file adds only what the mock cannot give:
// - answers(mock): EDITPLUS's answer helper (TR-EDITPLUS-003). It wraps the mock's fetch, beside the mock and not inside it, and changes the
//   answer of one route (method and path) once, n times or until stopped; every other request goes to the mock's routes unchanged. Each rule
//   counts the answers it gave (`given`), so a check can show that its changed answer was used.
// - fakeClock(t, at): Date and the timers of node:test's mock timers, so no check waits for real time.
// - the graph `demo.one` of a kind without a profile (TR-EDITPLUS-002) and the hooks the checks read.
import { DEMO_GRAPH } from './edit_demo_kind.mjs';

/** VIEW's fixture graphs and EDIT's golden additions the page checks seed (TR-EDITPLUS-002); the other fixture graphs would be copy targets too */
export const GOLDEN = ['cp2.multi', 'sample.code', 'sample.broken', 'ctx.one', 'plan.b', 'odd.plan'];

/** route 2 while MIA reads its copy and the live store does not answer (REQ-GA-153's criterion) */
export const LIVE_AWAY = { store: 'files', shown: 'copy', reachable: true, live_reachable: false, lag: { graphs: 0, since: null } };

/** the read-only reason of REQ-GA-154, word for word */
export const LIVE_AWAY_SENTENCE = "Changing is not possible now: the live store does not answer. What you see is MIA's copy.";

/** demo.one (DEMO_GRAPH, kind demo) seeded once by the owner, with `demo` in the mock's registry and no profile: route 12 answers it
 *  `editable: false` with "The editor has no description of this kind of graph." (TR-EDITPLUS-002; stays so after CONTEXT's A-230, D-785) */
export function withDemoOne(mock) {
  mock.registry.demo = { rules: [], runs: false };
  mock.seed(structuredClone(DEMO_GRAPH), 'anna');
  return mock;
}

/** EDITPLUS's answer helper on `mock` (installed once per mock). `on(method, path, reply, {times})` puts a rule in front of the mock's routes:
 *  reply `{status, body}` answers with that status and JSON body, `{noAnswer: true}` rejects the fetch as a server that does not answer,
 *  `{hold: ms}` gives the mock's own answer after `ms` of the (fake) clock, `{change: fn}` the mock's own answer with its JSON body
 *  replaced by `fn(body)` (D-904). `times` is 1 by default, Infinity until `rule.stop()`.
 *  A changed answer is recorded in `mock.requests` like every request; a held one is recorded by the mock when it is answered. */
export function answers(mock) {
  if (mock.editplusAnswers) return mock.editplusAnswers;
  const routes = mock.fetch;
  const rules = [];
  mock.fetch = async (input, init = {}) => {
    const url = new URL(String(input), mock.origin);
    const method = (init.method ?? 'GET').toUpperCase();
    const rule = rules.find((r) => r.method === method && r.path === url.pathname && r.left !== 0);
    if (!rule) return routes(input, init);
    if (rule.left > 0) rule.left -= 1;
    rule.given += 1;
    if (rule.reply.hold !== undefined) {
      await new Promise((resolve) => setTimeout(resolve, rule.reply.hold));
      return routes(input, init);
    }
    if (rule.reply.change) {
      const answer = await routes(input, init);
      const changed = rule.reply.change(await answer.json());
      return new Response(JSON.stringify(changed), { status: answer.status, headers: { 'Content-Type': 'application/json' } });
    }
    let body;
    try { body = init.body === undefined ? undefined : JSON.parse(init.body); } catch { body = undefined; }
    mock.requests.push({ method, path: url.pathname, query: Object.fromEntries(url.searchParams), body });
    if (rule.reply.noAnswer) throw new TypeError('fetch failed');
    return new Response(JSON.stringify(rule.reply.body ?? {}), { status: rule.reply.status ?? 200, headers: { 'Content-Type': 'application/json' } });
  };
  const helper = {
    on(method, path, reply, { times = 1 } = {}) {
      const rule = { method, path, reply, left: times === Infinity ? -1 : times, given: 0 };
      rule.stop = () => { rule.left = 0; };
      rules.unshift(rule);          // the rule set last wins
      return rule;
    },
  };
  mock.editplusAnswers = helper;
  return helper;
}

/** a fake clock for one check: Date and setTimeout/setInterval of node:test's mock timers, starting at `at` (ms since 1970); `tick(ms)` moves it */
export function fakeClock(t, at) {
  t.mock.timers.enable({ apis: ['setTimeout', 'setInterval', 'Date'], now: at });
  return { tick: (ms) => t.mock.timers.tick(ms) };
}

// ---- the hooks (page-interface-note.md of G-V4.EDITPLUS, section 2)

export const SAVE = '[data-area=actions-row] #arrangement-save';
export const COPY_FORM = '[data-area=left-column] [data-copy-form]';
export const COPY_TARGET = '[data-copy-form] select[data-copy-target]';
export const COPY_NAME = '[data-copy-form] input[data-copy-name]';
export const COPY_BUTTON = '[data-copy-form] #copy-step';
export const COPY_MESSAGE = '[data-copy-form] [data-copy-message]';
export const BAND = '[data-status-band]';
export const LIVE_NOTICE = '[data-status-band] [data-notice=live_unreachable]';
export const TRY_AGAIN = '[data-status-band] [data-notice=live_unreachable] #store-try-again';

/** an element is in the page and neither it nor an element around it is hidden */
export function present(root, selector) {
  let el = root.querySelector(selector);
  if (!el) return false;
  for (; el; el = el.parentElement) {
    const attribute = el.getAttribute ? el.getAttribute('hidden') : null;
    if (el.hidden === true || (attribute !== null && attribute !== undefined)) return false;
  }
  return true;
}

/** a control the page offers: present, not disabled, not aria-disabled */
export function usable(root, selector) {
  if (!present(root, selector)) return false;
  const el = root.querySelector(selector);
  return el.getAttribute('disabled') === null && el.disabled !== true && el.getAttribute('aria-disabled') !== 'true';
}

/** the element of `selector`; fails naming the hook when the page does not have it */
export function need(root, selector) {
  const el = root.querySelector(selector);
  if (!el) throw new Error(`${selector} not found (page-interface-note.md of G-V4.EDITPLUS)`);
  return el;
}

/** the message lines of the status band, as text */
export const bandLines = (root) => root.querySelectorAll(`${BAND} [data-band-line]`).map((line) => line.textContent.trim());

/** the whole text of the status band ('' when the page has none) */
export const bandText = (root) => root.querySelector(BAND)?.textContent ?? '';

/** the graph IDs the copy form offers as targets (options with a value; the empty option is "no target") */
export function targets(root) {
  const select = need(root, COPY_TARGET);
  return select.querySelectorAll('option').map((o) => o.getAttribute('value') ?? o.value ?? '').filter((v) => v !== '');
}
