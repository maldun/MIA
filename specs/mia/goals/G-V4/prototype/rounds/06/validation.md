# Prototype validation: G-V4, round 06 (G-V4.CONTEXT)

<!-- Written for the owner after CP29, filled during and after the session. The owner, not the agent, judges. One row per outcome of the scope, one per open decision. -->

Validated by: Mal'Dun Finsterschreck
Date: 2026-11-28 · Prototype state: branch prototype/g-v4 · Where it ran: –

How to start the page (throw-away store; the two context graphs of the round are put in first):

```bash
cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4
/home/maldun/prog/Python/venvs/mia312/bin/python - <<'EOF'
import sys; sys.path[:0] = ["."]
import graph_context_proto as gc
from storage import Storage
from storage_files import FileBackend
from proto_checks.make_sample_store import populate
from proto_checks.cp26_check_fixtures import lookup, other
be = FileBackend("/tmp/r06/s"); populate(be)
m = gc.ContextGraphModel(Storage(be), author="owner"); m.save_graph(lookup()); m.save_graph(other())
EOF
/home/maldun/prog/Python/venvs/mia312/bin/python graph_proto_app.py --store files:/tmp/r06/s --accounts /tmp/r06/a --user owner:secret --port 8801
```
Then open http://127.0.0.1:8801/ in Firefox and log in as `owner` / `secret`.

## Outcomes
| Item | What the user tried (Given / When from the outcome) | What was observed | Result (met / partly / not met / not tried) | Finding |
|---|---|---|---|---|
| FR-75, AC-1 | Given `ctx.lookup`: Edit; add a step of kind `claim`; see the rules named; fill the claim and its source note; connect it to `t.water` (only `about` is offered); keep; then restore version 1 | |met | |
| FR-75 (rules) | While editing: give `c.boil` a confidence of `-1` (the form refuses it) or clear its claim; clear a step's source note; under "Categories and relations" set the budget to 0, or let `supports` start only from `topic` (then `e1` is named); each is named, Keep stays disabled | |met | |
| FR-75 (categories) | Under "Categories and relations": copy `person` and `knows_about` from `ctx.other`; add a step of kind `person`; keep. Then make the field `confidence` of `claim` required and see `c.freeze` named | |met | |
| OC-1 | Given the steps above: the same versions, history and restore as for a workflow graph | |met | |

## Open decisions found (see `prototype-report.md`)
| # | Question | Agent's recommendation | Owner's decision |
|---|---|---|---|
| F2 | An empty tool: tighten `TYPE_SCHEMAS` (`toolbox_id` not empty), or let `required` mean "present" only? | tighten (IF-301) | as recommended (D-639) |
| F4 | Context graphs kept before this design (no categories): no migration, stated and checked at Deploy? | yes, none exist in the live store | as recommended (D-639) |
| F6 | A header problem named first: an eighth rule `header` in the context set, or the header check in the check route? | an eighth rule `header`, first in the list | as recommended (D-639) |
| F7 | Header changes in the record of changes: a `change_header` entry, or accept versions without entries? | a `change_header` entry | as recommended (D-639) |
| F9 | Shape, words and colour per category in the picture: VIEW (FR-50) or CONTEXT? | CONTEXT, from a page-side table (D-429 (6)) | as recommended (D-639) |
| F10 | Categories open (fields beyond the list kept as "other" text), workflow types closed? | yes | as recommended (D-639) |
| F11 | How much category editing is CONTEXT's: JSON text plus copy (this round), or a form per category? | JSON text plus copy; the form with BUILDER | as recommended (D-639) |

## Carry-over
Decided in `prototype-report.md`, section "Carry-over", by the owner before Plan step 1b.
