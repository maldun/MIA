// PROTOTYPE CP5 (G-V4.VIEW): login, the list of stored graphs with a name filter, the drawing, what cannot be drawn marked on it (FR-48, FR-49, NFR-12).
import { visData, visOptions } from './graph-view.js';
import { filterGraphs, entryLabel } from './list-filter.js';
import { withProblemMarks } from './problems.js';
import { groupOf, labelOf, makeHexagonRenderer } from './step-marks.js';
import { renderPanel, renderStepList } from './panel.js';
import { loadSettings, saveSettings, edgeSmooth } from './settings.js';
import { applyPositions, positionsOf, arrangementNote } from './arrangement.js';
import { historyEntries, neighbour, versionNote } from './history.js';
import { addStep, removeStep, changeStep, addConnection, removeConnection, changeConnection, profileFor, relationsBetween, headerOf, setHeader, copyDefinitions, nodeTypes } from './edit-model.js';
import { renderStepEditor, renderConnectionEditor, renderHeaderEditor } from './edit-panel.js';
import * as hist from './undo-stack.js';
import { storeNote, canEdit, syncMessage } from './store-note.js';
import { renderCopyPanel, copyMessage } from './copy-panel.js';
import { brokenLines, runMessage, parseInputs } from './run-note.js';
import { sessionChanges, withReasons, changeKey, describeChange, explain } from './change-log.js';
import { states, sameGraph, playbackState } from './replay.js';
import { compareView, markText, compareNote } from './compare.js';

const $ = (id) => document.getElementById(id);
// an error in the page is shown on the status line instead of vanishing in the browser console
window.addEventListener?.('error', (e) => { const bar = document.getElementById('status'); if (bar) bar.textContent = `Page error: ${e.message} (${String(e.filename ?? '').split('/').pop()}:${e.lineno})`; });
window.addEventListener?.('unhandledrejection', (e) => { const bar = document.getElementById('status'); if (bar) bar.textContent = `Page error: ${e.reason?.message ?? e.reason}`; });
let graphs = [];
let network = null;
let current = null;
let chosen = null;
let versions = [];
let saved = null;
let mode = 'auto';
let editing = false;
let draft = null;
let livePositions = null;
let isOwner = false;
let tools = [];
let kindsAnswer = null;                               // round 05 CP21: GET /api/v2/kinds, the editor profile per kind of graph
const kindInfo = () => profileFor(kindsAnswer, editing && draft ? draft : current?.graph);   // {editable, reason, profile} of the open graph (round 06: types from its header)
const hasTool = (type) => (kindInfo().profile?.node_types ?? []).some((t) => t.type === type && t.fields.some((f) => f.list === 'toolbox'));
let history = null;
let storeStatus = null;
let changeLog = [];
let reasons = new Map();
let overlay = null;                                   // a playback or comparison: {graph, marks, edgeMarks, lines, note}; the picture is read-only then
let playback = null;                                  // {record, list, k, ok}
const MARK = { added: '#1b7f3b', removed: '#b3261e', changed: '#b45309' };

const viewGraph = () => (overlay ? overlay.graph : editing && draft ? draft : current.graph);
const kindOf = (id) => viewGraph().nodes.find((n) => n.id === id)?.data?.type;
const infoOf = (id) => {
  const type = kindOf(id);
  if (editing && hasTool(type)) {        // while editing the marks follow the tool chosen in the working copy (round 05: a type whose profile has a tool field)
    const tool = tools.find((t) => t.id === viewGraph().nodes.find((n) => n.id === id)?.data?.toolbox_id);
    return { kind: type, trust: tool?.trust ?? 'untrusted', lifecycle: tool?.lifecycle ?? null, code: current.steps[id]?.code ?? false };
  }
  return current.steps[id] ?? { kind: type };
};
const localProblems = (graph) => { const ids = new Set(graph.nodes.map((n) => n.id)); return graph.edges.flatMap((e) => ['from', 'to'].filter((end) => !ids.has(e[end])).map((end) => ({ problem: 'missing_step', connection: e.id, step: e[end], end }))); };
const problemsOf = () => (overlay ? localProblems(overlay.graph) : editing ? localProblems(draft) : current.problems);
let storage = null;
try { storage = window.localStorage; } catch { storage = null; }
const settings = loadSettings(storage);

const api = async (path, options) => {
  const res = await fetch(path, { credentials: 'same-origin', ...options });
  if (res.status === 401) { show('login'); throw new Error('login needed'); }
  if (res.status === 503) { storeStatus = { split: true, live: 'unreachable', lag: null }; refreshStoreNote(); }
  return res;
};

function show(which) {
  $('login').hidden = which !== 'login';
  $('viewer').hidden = which !== 'viewer';
}

$('login-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const res = await fetch('/api/login', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ user: $('user').value, password: $('password').value }) });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const reasons = { bad_credentials: 'The name or the password is wrong.', throttled: 'Too many wrong tries; wait a minute.', bad_origin: 'The server refused this address (bad_origin).', insecure_channel: 'A password may only be sent over HTTPS or from this machine.' };
    $('login-error').textContent = reasons[body.error] ?? `The login failed (${res.status} ${body.error ?? ''}).`;
    return;
  }
  $('login-error').textContent = '';
  start();
});

$('logout').addEventListener('click', async () => { await fetch('/api/logout', { method: 'POST', credentials: 'same-origin' }); show('login'); });

function renderList() {
  const shown = filterGraphs(graphs, $('filter').value);
  $('list').replaceChildren(...shown.map((g) => {
    const li = document.createElement('li');
    li.textContent = entryLabel(g);                              // text, never markup
    li.setAttribute('role', 'option');
    li.setAttribute('aria-selected', String(g.id === chosen));
    li.tabIndex = 0;
    li.addEventListener('click', () => open(g.id));
    li.addEventListener('keydown', (e) => { if (e.key === 'Enter') open(g.id); });
    return li;
  }));
}
$('filter').addEventListener('input', renderList);

function colors() {
  const style = getComputedStyle(document.documentElement), c = (n) => style.getPropertyValue(n).trim();
  return { data: c('--data'), process: c('--process'), line: c('--line'), text: c('--fg') };
}

async function open(id, version) {
  chosen = id;
  renderList();
  const q = version ? `?version=${version}` : '';
  if (storeStatus?.split) await loadStoreStatus();
  const [res, arr, vs, log] = await Promise.all([api(`/api/v2/graphs/${encodeURIComponent(id)}${q}`), api(`/api/v2/graphs/${encodeURIComponent(id)}/arrangement`), api(`/api/v2/graphs/${encodeURIComponent(id)}/versions`), api(`/api/v2/graphs/${encodeURIComponent(id)}/changes`)]);
  current = await res.json();
  saved = await arr.json();
  versions = await vs.json();
  changeLog = await log.json();
  mode = 'auto';
  overlay = null; playback = null;
  if (!editing) $('rules').replaceChildren();
  renderHistory();
  draw();
}

function renderHistory() {
  const entries = historyEntries(versions, current.version);
  const items = entries.map((e) => {
    const li = document.createElement('li');
    li.textContent = e.text;                                     // text, never markup
    li.setAttribute('role', 'option');
    li.setAttribute('aria-selected', String(e.version === current.version));
    li.tabIndex = 0;
    li.addEventListener('click', () => open(chosen, e.version));
    li.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); open(chosen, e.version); } });
    return li;
  });
  $('history').replaceChildren(...items);
  $('how').replaceChildren(...explain(changeLog.find((r) => r.version === current.version)).map((text) => { const li = document.createElement('li'); li.textContent = text; return li; }));
  $('cmp-with').replaceChildren(...versions.filter((v) => v.version !== current.version).map((v) => { const o = document.createElement('option'); o.value = String(v.version); o.textContent = `version ${v.version}`; return o; }));
  $('compare').disabled = versions.length < 2;
  $('play').disabled = false;
  $('prev').disabled = neighbour(versions, current.version, 'previous') === null;
  $('next').disabled = neighbour(versions, current.version, 'next') === null;
}
$('prev').addEventListener('click', () => { const v = neighbour(versions, current.version, 'previous'); if (v !== null) open(chosen, v); });
$('next').addEventListener('click', () => { const v = neighbour(versions, current.version, 'next'); if (v !== null) open(chosen, v); });

// a selected step in the viewing mode: its fields, and for the owner the form that copies it into another graph (FR-94)
function showStep(step, info) {
  renderPanel(document, $('detail'), step, info);
  if (!isOwner || editing || overlay || !step || info?.kind === 'missing' || step.data?.type === 'missing' || !kindInfo().editable) return;   // round 05 CP22: no copy out of a kind the editor cannot change
  renderCopyPanel(document, $('detail'), step, graphs, chosen, {
    onCopy: async ({ target, name }) => {
      const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/copy-step`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ step: step.id, target, name, version: current.version }) });
      const body = await res.json().catch(() => ({}));
      $('status').textContent = copyMessage(res.status, body, step.id, target);
      if (res.ok) { graphs = await (await api('/api/v2/graphs')).json(); renderList(); await loadStoreStatus(); $('sync').classList.toggle('attention', Boolean(storeStatus?.lag)); }
    },
  });
}

function pick(id) {
  const step = viewGraph().nodes.find((x) => x.id === id);
  if (editing) showEditor(step); else showStep(step, infoOf(id));
  network?.selectNodes([id]);
}

function draw() {
  const { graph, named, missing } = withProblemMarks(viewGraph(), problemsOf());
  const layered = visData(graph);
  const placed = mode === 'layers' ? { nodes: layered.nodes, fixed: true } : applyPositions(layered.nodes, editing ? livePositions : saved?.positions);
  const nodes = placed.nodes;
  const edges = layered.edges;
  for (const n of nodes) {
    n.group = missing.has(n.id) ? 'missing' : groupOf(kindOf(n.id));
    n.label = missing.has(n.id) ? `missing: ${n.id}` : labelOf(n.id, infoOf(n.id));
    if (infoOf(n.id).trust !== undefined && (infoOf(n.id).kind === 'transform' || infoOf(n.id).kind === 'master') && infoOf(n.id).trust !== 'trusted') n.shapeProperties = { borderDashes: [3, 3] };
  }
  for (const n of nodes) {
    const m = overlay?.marks[n.id];
    if (!m) continue;
    n.label = `${n.label}\n${markText(m)}`;
    n.borderWidth = 4;
    n.color = m === 'removed' ? { border: MARK[m], background: 'transparent' } : { border: MARK[m] };
    if (m === 'removed') n.shapeProperties = { borderDashes: [6, 4] };
  }
  const dashed = new Set(problemsOf().filter((p) => p.problem === 'missing_step').map((p) => p.connection));
  for (const e of edges) if (dashed.has(graph.edges[Number(e.id.slice(1))]?.id)) { e.dashes = true; e.color = { color: '#b3261e' }; }
  for (const e of edges) {
    const m = overlay?.edgeMarks[graph.edges[Number(e.id.slice(1))]?.id];
    if (!m) continue;
    e.color = { color: MARK[m] }; e.width = 3; e.label = markText(m); e.dashes = m === 'removed';
  }
  const options = visOptions(colors());
  options.edges.smooth = edgeSmooth(settings);
  options.interaction.keyboard = true;
  const untrusted = new Set(nodes.filter((n) => infoOf(n.id).trust !== undefined && infoOf(n.id).trust !== 'trusted' && (infoOf(n.id).kind === 'master' || infoOf(n.id).kind === 'transform')).map((n) => n.id));
  const c = colors();
  options.groups.master = { shape: 'custom', ctxRenderer: makeHexagonRenderer({ fill: c.process, line: c.line, text: c.text }, untrusted) };   // a hexagon with its name inside
  options.groups.missing = { shape: 'box', color: { background: 'transparent', border: '#b3261e' }, shapeProperties: { borderDashes: [5, 5] } };
  options.physics = { enabled: settings.physics && !placed.fixed, solver: 'barnesHut', stabilization: { enabled: true, iterations: 250, fit: true } };
  network?.destroy();
  network = new vis.Network($('view'), { nodes: new vis.DataSet(nodes), edges: new vis.DataSet(edges) }, options);
  network.on('stabilizationIterationsDone', () => network.setOptions({ physics: { enabled: false } }));
  network.on('click', ({ nodes: [n], edges: [e] }) => {
    if (n !== undefined) { const step = viewGraph().nodes.find((x) => x.id === n); if (editing && step) showEditor(step); else if (step) showStep(step, infoOf(n)); else renderPanel(document, $('detail'), { id: n, data: { type: 'missing' } }, infoOf(n)); }
    else if (e !== undefined) { const link = viewGraph().edges[Number(e.slice(1))]; if (editing) showConnectionEditor(link); else renderPanel(document, $('detail'), link, null, true); }
    else renderPanel(document, $('detail'), null);
  });
  renderStepList(document, $('steps'), viewGraph(), Object.fromEntries(viewGraph().nodes.map((n) => [n.id, infoOf(n.id)])), pick);
  $('status').textContent = overlay ? `${current.graph.id}: ${overlay.note}` : `${current.graph.id}, ${editing ? 'WORKING COPY of ' : ''}${versionNote(current.version, current.current)} (${current.author}): ${nodes.length - missing.size} steps, ${edges.length} connections` + (named.length ? `; ${named.length} problem(s)` : '') + liveNote(current.graph.id);
  $('arr-note').textContent = arrangementNote(saved, mode);
  $('problems').replaceChildren(...named.map((text) => { const li = document.createElement('li'); li.textContent = text; return li; }));
  renderPanel(document, $('detail'), null);
  if (editing && history) refreshUndo();
  $('restore').hidden = !(isOwner && !editing && !overlay && current.version !== current.current && kindInfo().editable);   // round 05 CP22: no restore of a kind the editor cannot change
  $('replay-bar').hidden = !overlay;
  $('edit-toggle').disabled = !canEdit(storeStatus) || Boolean(overlay) || !kindInfo().editable;
  if (!kindInfo().editable) { $('edit-toggle').title = kindInfo().reason; $('kind-note').textContent = kindInfo().reason; } else $('kind-note').textContent = '';
}

// settings menu: opens under its button, closes with Escape, a click outside or the button again; every change applies at once and is remembered
const button = $('settings-button'), menu = $('settings');
const setOpen = (open) => { menu.hidden = !open; button.setAttribute('aria-expanded', String(open)); };
button.addEventListener('click', () => setOpen(menu.hidden));
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !menu.hidden) { setOpen(false); button.focus(); } });
document.addEventListener('click', (e) => { if (!menu.hidden && !menu.contains(e.target) && e.target !== button) setOpen(false); });
$('physics').checked = settings.physics;
$('edges').value = settings.edges;
$('physics').addEventListener('change', () => { settings.physics = $('physics').checked; saveSettings(storage, settings); network?.setOptions({ physics: { enabled: settings.physics } }); });
$('edges').addEventListener('change', () => { settings.edges = $('edges').value; saveSettings(storage, settings); network?.setOptions({ edges: { smooth: edgeSmooth(settings) } }); });
$('layers').addEventListener('click', () => { mode = 'layers'; if (current) draw(); });
$('use-saved').addEventListener('click', () => { mode = 'auto'; if (current) draw(); });
// the arrangement is saved from the settings menu and from the editor; it is not a version of the graph (FR-74)
async function saveArrangement() {
  if (!current || !network) return;
  const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/arrangement`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ positions: positionsOf(network.getPositions()) }) });
  const say = (text) => { $('arr-note').textContent = text; $('edit-note').textContent = text; };
  if (res.status === 403) { say('Only the owner can save an arrangement.'); return; }
  if (!res.ok) { say(`The arrangement was not saved (${res.status}).`); return; }
  const kept = await res.json();
  saved = await (await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/arrangement`)).json();
  if (editing) livePositions = positionsOf(network.getPositions());
  mode = 'auto';
  say(`${arrangementNote(saved, mode)} ${kept.saved} step place(s) saved; no new version of the graph.`);
}
$('save-arr').addEventListener('click', saveArrangement);
$('save-arr-edit').addEventListener('click', saveArrangement);

function renderSessionChanges() {
  const list = sessionChanges(history);
  $('session-changes').replaceChildren(...list.map((c) => {
    const li = document.createElement('li');
    li.textContent = describeChange(c);                          // text, never markup
    const input = document.createElement('input');
    input.setAttribute('aria-label', `reason for: ${describeChange(c)}`); input.setAttribute('placeholder', 'reason (optional)');
    input.value = reasons.get(changeKey(c)) ?? '';
    input.addEventListener('input', () => reasons.set(changeKey(c), input.value));
    li.append(document.createElement('br'), input);
    return li;
  }));
}
function refreshUndo() { $('undo').disabled = !hist.canUndo(history); $('redo').disabled = !hist.canRedo(history); $('undo-note').textContent = hist.note(history); renderSessionChanges(); }
function stepHistory(fn) {
  if (!editing || !history) return;
  if (network) livePositions = positionsOf(network.getPositions());
  history = fn(history);
  draft = history.present;
  fillEnds();
  draw();
  checkRules();
  renderPanel(document, $('detail'), null);
}
$('undo').addEventListener('click', () => stepHistory(hist.undo));
$('redo').addEventListener('click', () => stepHistory(hist.redo));
document.addEventListener('keydown', (e) => {
  if (!editing || !(e.ctrlKey || e.metaKey) || ['INPUT', 'TEXTAREA'].includes(e.target?.tagName)) return;
  const key = String(e.key).toLowerCase();
  if (key === 'z' && !e.shiftKey) { e.preventDefault(); stepHistory(hist.undo); }
  else if ((key === 'z' && e.shiftKey) || key === 'y') { e.preventDefault(); stepHistory(hist.redo); }
});

const behind = () => (storeStatus?.split && storeStatus.lag > 0 ? ' - the copy shows it after the sync' : '');
const liveNote = (id) => (storeStatus?.behind?.[id] ? ` - the live store already has version ${storeStatus.behind[id].live}: sync the copy to see it` : '');
function refreshStoreNote() {
  $('store-note').textContent = storeNote(storeStatus);
  $('sync').hidden = !(isOwner && storeStatus?.split);
  $('edit-toggle').disabled = !canEdit(storeStatus) || (current && !kindInfo().editable);
  $('edit-toggle').title = canEdit(storeStatus) ? (current && !kindInfo().editable ? kindInfo().reason : '') : 'The live store cannot be reached.';
  $('restore').disabled = !canEdit(storeStatus);
}
async function loadStoreStatus() {
  try { storeStatus = await (await fetch('/api/v2/status', { credentials: 'same-origin' })).json(); } catch { storeStatus = { split: true, live: 'unreachable', lag: null }; }
  refreshStoreNote();
}
$('sync').addEventListener('click', async () => {
  const res = await api('/api/v2/sync', { method: 'POST' });
  const body = await res.json();
  if (res.ok) { $('status').textContent = syncMessage(body); await loadStoreStatus(); $('sync').classList.remove('attention'); if (chosen) await open(chosen); return; }
  $('status').textContent = res.status === 503 ? 'The live store cannot be reached: nothing was synced.' : `The sync was refused: ${JSON.stringify(body.graphs ?? body.error)}`;
});
$('restore').addEventListener('click', async () => {
  if (!current || current.version === current.current) return;
  const shown = current.version;
  const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/restore`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ version: shown }) });
  const body = await res.json();
  if (res.ok) {
    await loadStoreStatus();
    await open(chosen);
    $('status').textContent = body.changed
      ? `Version ${shown} was restored as version ${body.version}.${body.synced === false ? ` It is in the live store, but the copy could not be updated (${body.sync_problem}): you are looking at the copy (version ${current.version}).` : ''}`
      : `Version ${shown} has the same content as the current version (${body.version}): nothing was restored.`;
    $('sync').classList.toggle('attention', Boolean(storeStatus?.lag));
    return;
  }
  $('status').textContent = res.status === 503 ? 'The live store cannot be reached: nothing was restored.' : `The restore failed (${res.status} ${body.error ?? ''}).`;
});

// ---- playback and comparison (CP12, FR-78, FR-79): read-only views on the shown version ----
const lineItems = (lines) => lines.map((text) => { const li = document.createElement('li'); li.textContent = text; return li; });
function leaveOverlay() { overlay = null; playback = null; draw(); }
function showPlayback() {
  const { record, list, k, ok } = playback, entries = record.entries;
  const view = k === 0 ? { graph: list[0], marks: {}, edgeMarks: {}, lines: [] } : compareView(list[k - 1], list[k]);
  const e = k > 0 ? entries[k - 1] : null;
  const bar = playbackState(record, k, ok);
  overlay = { ...view, note: `Playback of version ${record.version} - ${bar.note}` };
  draw();
  $('overlay-lines').replaceChildren(...lineItems(e ? [`${k}. ${describeChange(e)} - ${e.reason ? `reason: ${e.reason}` : 'no reason given'}`] : []));
  $('rp-back').disabled = bar.backDisabled; $('rp-fwd').disabled = bar.fwdDisabled; $('rp-back').textContent = bar.backLabel; $('rp-fwd').textContent = bar.fwdLabel;
  $('rp-note').textContent = `kept by ${record.author}, ${record.time}`;
}
$('play').addEventListener('click', async () => {
  const record = changeLog.find((r) => r.version === current.version);
  if (!record || record.kind === 'before_the_record') { $('status').textContent = `Version ${current.version} was made before the record of changes existed: there is nothing to play back. "Compare" shows what differs from another version.`; return; }
  const get = async (n) => (await (await api(`/api/v2/graphs/${encodeURIComponent(chosen)}?version=${n}`)).json()).graph;
  const start = await get(record.from_version);
  const earlier = {};
  for (const e of record.entries) if (e.op === 'restore') earlier[e.target] = await get(e.target);
  let list;
  try { list = states(start, record.entries, (n) => earlier[n]); } catch (error) { $('status').textContent = `The playback failed: ${error.message}`; return; }
  playback = { record, list, k: 0, ok: sameGraph(list[list.length - 1], current.graph) };
  showPlayback();
});
$('rp-fwd').addEventListener('click', () => { if (playback && playback.k < playback.record.entries.length) { playback.k += 1; showPlayback(); } });
$('rp-back').addEventListener('click', () => { if (playback && playback.k > 0) { playback.k -= 1; showPlayback(); } });
$('rp-leave').addEventListener('click', leaveOverlay);
$('compare').addEventListener('click', async () => {
  const other = Number($('cmp-with').value);
  if (!other || !current) return;
  const theirs = (await (await api(`/api/v2/graphs/${encodeURIComponent(chosen)}?version=${other}`)).json()).graph;
  const [from, to, a, b] = other < current.version ? [other, current.version, theirs, current.graph] : [current.version, other, current.graph, theirs];
  playback = null;
  const view = compareView(a, b);
  overlay = { ...view, note: compareNote(from, to, view) };
  draw();
  $('overlay-lines').replaceChildren(...lineItems(view.lines));
  $('rp-back').disabled = true; $('rp-fwd').disabled = true; $('rp-back').textContent = 'Back one change'; $('rp-fwd').textContent = 'Forward one change'; $('rp-note').textContent = '';
});

// ---- a run is tried behind the checks (CP4, FR-64): refused before any step runs, every broken part named ----
$('run-try').addEventListener('click', async () => {
  if (!current) return;
  const typed = parseInputs($('run-inputs').value);
  if (typed.error) { $('status').textContent = typed.error; return; }
  const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/run`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(editing && draft ? { inputs: typed.values, graph: { nodes: draft.nodes, edges: draft.edges } } : { inputs: typed.values, version: current.version }) });
  const body = await res.json().catch(() => ({}));
  $('status').textContent = (editing ? 'Working copy: ' : '') + runMessage(res.status, body);
  $('rules').replaceChildren(...brokenLines(body.broken).map((text) => { const li = document.createElement('li'); li.textContent = text; return li; }));
});

// ---- editing (CP8): a working copy, the rules asked after every change, the change kept as a new version ----
const editBar = $('edit-bar');
function fillEnds() {
  for (const id of ['conn-from', 'conn-to']) {
    const select = $(id);
    select.replaceChildren(...draft.nodes.map((n) => { const o = document.createElement('option'); o.value = n.id; o.textContent = n.id; return o; }));
  }
  fillRelations();
}
// round 06 CP28: a relation list (`list: 'relations'`) offers only the relations allowed between the two chosen steps
function fillRelations() {
  const role = (kindInfo().profile?.connection_fields ?? []).find((f) => f.input === 'choice' && f.options);
  if (!role || role.list !== 'relations' || !draft) return;
  const allowed = relationsBetween(draft, $('conn-from').value, $('conn-to').value);
  $('conn-role').replaceChildren(...allowed.map((v) => { const o = document.createElement('option'); o.value = v; o.textContent = v; return o; }));
  $('add-conn').disabled = allowed.length === 0;
  $('add-conn').title = allowed.length ? '' : 'No relation of this graph joins these two kinds of step.';
}
$('conn-from').addEventListener('change', fillRelations);
$('conn-to').addEventListener('change', fillRelations);
function note(text) { $('edit-note').textContent = text; }

async function checkRules() {
  const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}/check`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ graph: { nodes: draft.nodes, edges: draft.edges, ...headerOf(draft) } }) });
  if (res.status === 503) { note('The live store cannot be reached: editing is not possible now.'); $('keep').disabled = true; return; }
  const { rules } = await res.json();
  $('rules').replaceChildren(...rules.map((r) => { const li = document.createElement('li'); li.textContent = `${r.rule}: ${r.text} (${r.parts.join(', ')})`; return li; }));
  $('keep').disabled = rules.length > 0;
  note(rules.length ? `${rules.length} broken rule(s): the change cannot be kept yet.` : 'Every rule holds.');
}

function change(next) {
  if (network) livePositions = positionsOf(network.getPositions());
  history = hist.push(history, next);
  draft = history.present;
  fillEnds();
  draw();
  checkRules();
}

function showEditor(step, errors = {}) {
  renderStepEditor(document, $('detail'), step, {
    errors, tools, profile: kindInfo().profile,
    onApply: ({ data, errors: found }) => {
      if (Object.keys(found).length) { showEditor(step, found); return; }
      const r = changeStep(draft, step.id, data);
      if (r.error) note(r.error); else { change(r.graph); showEditor(r.graph.nodes.find((n) => n.id === step.id)); }
    },
    onRemove: () => { change(removeStep(draft, step.id)); renderPanel(document, $('detail'), null); },
  });
}
function showConnectionEditor(link) {
  // round 06 CP28: the relation choice offers the relations allowed between the two ends (and keeps the stored one, so it can be seen and changed)
  const p = kindInfo().profile;
  const allowed = relationsBetween(draft, link.from, link.to);
  const stored = (link.data ?? {}).relation;
  const profile = p && { ...p, connection_fields: (p.connection_fields ?? []).map((f) => (f.list === 'relations' ? { ...f, options: [...new Set([...(stored ? [stored] : []), ...allowed])] } : f)) };
  renderConnectionEditor(document, $('detail'), link, {
    profile,
    onApply: (values) => { const r = changeConnection(draft, link.id, values, kindInfo().profile); if (r.error) note(r.error); else change(r.graph); },
    onRemove: () => { change(removeConnection(draft, link.id)); renderPanel(document, $('detail'), null); },
  });
}

function startEdit() {
  if (overlay) { $('status').textContent = 'Leave the playback or comparison first.'; return; }
  if (!current || current.version !== current.current) { $('status').textContent = 'Only the current version can be edited: open the current version first.'; return; }
  if (!kindInfo().editable) { $('status').textContent = kindInfo().reason; return; }
  fillEditChoices(kindInfo().profile);
  editing = true;
  draft = JSON.parse(JSON.stringify(current.graph));
  history = hist.create(draft);
  reasons = new Map();
  livePositions = network ? positionsOf(network.getPositions()) : null;
  editBar.hidden = false;
  $('edit-toggle').hidden = true;
  fillEnds();
  draw();
  checkRules();
}
function stopEdit() {
  editing = false; draft = null; history = null; editBar.hidden = true; $('edit-toggle').hidden = !isOwner; $('rules').replaceChildren(); $('session-changes').replaceChildren();
  renderPanel(document, $('detail'), null);
}
// round 05 CP21: the choices of the edit bar come from the profile (types of step; the choice fields of a connection)
function fillEditChoices(profile) {
  $('new-kind').replaceChildren(...nodeTypes(profile).map((t) => { const o = document.createElement('option'); o.value = t.type; o.textContent = t.name; return o; }));
  const role = (profile?.connection_fields ?? []).find((f) => f.input === 'choice' && f.options);
  $('conn-role-label').textContent = role ? role.label : '';
  $('conn-role').hidden = !role;
  $('conn-role').replaceChildren(...(role ? role.options : []).map((v) => { const o = document.createElement('option'); o.value = v; o.textContent = v || '(none)'; return o; }));
  $('conn-role').dataset.field = role ? role.name : '';
  // round 06 CP28: a text field of the connection (the source note of a context graph) gets the text input of the edit bar
  const text = (profile?.connection_fields ?? []).find((f) => f.input === 'text');
  $('conn-text-wrap').hidden = !text;
  $('conn-text-label').textContent = text ? text.label : '';
  $('conn-text').dataset.field = text ? text.name : '';
  $('edit-header').hidden = profile?.types_from !== 'header';      // round 06 CP29: only a kind whose types live in the graph's header
}
function showHeaderEditor() {
  const sources = graphs.filter((x) => x.kind === 'context' && x.id !== chosen).map((x) => x.id);
  renderHeaderEditor(document, $('detail'), headerOf(draft), {
    sources,
    onApply: (text) => { const r = setHeader(draft, text); if (r.error) note(r.error); else { change(r.graph); fillEditChoices(kindInfo().profile); showHeaderEditor(); } },
    onCopy: async (from, cats, rels) => {
      const res = await api(`/api/v2/graphs/${encodeURIComponent(from)}`);
      if (!res.ok) { note(`The graph ${from} could not be read.`); return; }
      const r = copyDefinitions(draft, (await res.json()).graph, cats, rels);
      if (r.error) note(r.error); else { change(r.graph); fillEditChoices(kindInfo().profile); showHeaderEditor(); }
    },
  });
}
$('edit-header').addEventListener('click', showHeaderEditor);
$('edit-toggle').addEventListener('click', startEdit);
$('discard').addEventListener('click', () => { stopEdit(); draw(); });
$('add-step').addEventListener('click', () => {
  const r = addStep(draft, $('new-name').value, $('new-kind').value, kindInfo().profile);
  if (r.error) { note(r.error); return; }
  $('new-name').value = '';
  change(r.graph);
});
$('add-conn').addEventListener('click', () => {
  const field = $('conn-role').dataset.field, textField = $('conn-text').dataset.field;
  const values = { ...(field ? { [field]: $('conn-role').value } : {}), ...(textField ? { [textField]: $('conn-text').value } : {}) };
  const r = addConnection(draft, $('conn-from').value, $('conn-to').value, values, kindInfo().profile);
  if (r.error) note(r.error); else change(r.graph);
});
$('keep').addEventListener('click', async () => {
  const res = await api(`/api/v2/graphs/${encodeURIComponent(chosen)}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ graph: { nodes: draft.nodes, edges: draft.edges, ...headerOf(draft) }, expected_version: current.version, changes: withReasons(sessionChanges(history), reasons) }) });
  const body = await res.json();
  if (res.ok) { stopEdit(); note(''); await loadStoreStatus(); await open(chosen); $('status').textContent = body.changed ? `Kept as version ${body.version} with ${body.entries} recorded change(s)${body.logged === false ? ' (the record could not be written)' : ''}.${body.synced === false ? ` It is in the live store, but the copy could not be updated (${body.sync_problem}): you are looking at the copy (version ${current.version}).` : ''}` : 'Nothing had changed: no new version.'; $('sync').classList.toggle('attention', Boolean(storeStatus?.lag)); return; }
  if (res.status === 409) { note(`The graph changed meanwhile (now version ${body.current}). Nothing was overwritten; discard the changes and open it again.`); return; }
  if (res.status === 422 && body.rules) { note('The change breaks a rule and was not kept.'); $('rules').replaceChildren(...body.rules.map((r) => { const li = document.createElement('li'); li.textContent = `${r.rule}: ${r.text} (${r.parts.join(', ')})`; return li; })); return; }
  if (res.status === 503) { note('The live store cannot be reached: nothing was kept. Editing is not possible now.'); return; }
  note(`The change was not kept (${res.status} ${body.error ?? ''}).`);
});

async function start() {
  const who = await (await fetch('/api/whoami', { credentials: 'same-origin' })).json();
  if (!who.user && !who.account) { show('login'); return; }
  $('who').textContent = who.user ?? who.account;
  isOwner = (await (await api('/api/v2/me')).json()).owner;
  if (isOwner) [tools, kindsAnswer] = await Promise.all([api('/api/v2/toolbox').then((r) => r.json()), api('/api/v2/kinds').then((r) => r.json())]);
  await loadStoreStatus();
  $('edit-toggle').hidden = !isOwner || editing;
  $('run-box').hidden = !isOwner;
  show('viewer');
  graphs = await (await api('/api/v2/graphs')).json();
  renderList();
  if (graphs.length && !chosen) open(graphs[0].id);
}

start().catch(() => show('login'));
