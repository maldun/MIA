// The JavaScript side of REPLAY's contract check (G-V4.REPLAY, protected; TR-REPLAY-009, page-interface-note.md section 1): runs the product's
// playback and difference modules of graph_app/ (the files the page loads, no copy) under Node without a DOM, on route answers given as JSON.
// Reads one JSON list of requests on stdin and writes one JSON list of answers on stdout, in the same order:
//   {"op": "apply", "graph": G, "entries": [...]}               -> {"states": [G1, G2, ...], "refused": null | i}   (i: index of the first refused entry)
//   {"op": "difference", "before": G, "after": H}               -> {"entries": [...]}
//   {"op": "play", "records": [...], "contents": {"<v>": G}, "from": a, "to": b} -> {"steps": [...], "boundaries": [...]}
// A module or export that is not written yet is one answer {"missing": "<what>"} for every request, so the Python check fails naming it.
// Run by tests/acceptance/test_replay_contract.py and test_replay_move.py: node tests/helpers/replay_contract_runner.mjs < requests.json
import { readFileSync } from 'node:fs';

async function load() {
  const out = {};
  for (const [file, names] of [['playback.js', ['applyEntry', 'playSpan']], ['comparison.js', ['difference']]]) {
    let module;
    try {
      module = await import(new URL(`../../graph_app/${file}`, import.meta.url));
    } catch (err) {
      return { missing: `graph_app/${file} is not written yet (page-interface-note.md section 1): ${err.message}` };
    }
    for (const name of names) {
      if (typeof module[name] !== 'function') return { missing: `graph_app/${file} exports no ${name} (page-interface-note.md section 1)` };
      out[name] = module[name];
    }
  }
  return out;
}

function apply(m, { graph, entries }) {
  const states = [];
  let current = graph;
  for (const [i, entry] of entries.entries()) {
    try {
      current = m.applyEntry(current, entry);
    } catch {
      return { states, refused: i };
    }
    states.push(current);
  }
  return { states, refused: null };
}

const requests = JSON.parse(readFileSync(0, 'utf8'));
const m = await load();
const answers = requests.map((r) => {
  if (m.missing) return { missing: m.missing };
  if (r.op === 'apply') return apply(m, r);
  if (r.op === 'difference') return { entries: m.difference(r.before, r.after) };
  if (r.op === 'play') {
    const contents = Object.fromEntries(Object.entries(r.contents).map(([k, v]) => [Number(k), v]));
    const { steps, boundaries } = m.playSpan({ records: r.records, contents, from: r.from, to: r.to });
    return { steps, boundaries };
  }
  return { missing: `unknown op ${r.op}` };
});
process.stdout.write(JSON.stringify(answers));
