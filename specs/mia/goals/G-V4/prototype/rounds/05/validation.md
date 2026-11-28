# Prototype validation: G-V4, round 05 (G-V4.EDIT), CP25

<!-- Written by the agent after CP24 (D-609), filled by the owner during and after the session. The owner, not the agent, judges. One row per outcome
     tried, one row for the layout choice, one per open decision found. Nothing here is pre-filled for the owner. -->

Validated by:
Date: · Prototype state: branch `prototype/g-v4` · Where it ran:

How to start the page (a throw-away store with the converted workflow graphs, two context graphs and one graph of a kind the program does not know):

```bash
cd /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-g-v4
rm -rf /tmp/r05cp25
/home/maldun/prog/Python/venvs/mia312/bin/python - <<'EOF'
import sys; sys.path[:0] = ["."]
import graph_context_proto as gc
from storage import Storage
from storage_files import FileBackend
from proto_checks.cp2_check import populate
from proto_checks.cp26_check_fixtures import lookup, other
from proto_checks.cp22_check_fixtures import put_unknown
be = FileBackend("/tmp/r05cp25/s"); populate(be)
m = gc.ContextGraphModel(Storage(be), author="owner"); m.save_graph(lookup()); m.save_graph(other())
put_unknown(be, "odd.plan", "plan", 2)
EOF
/home/maldun/prog/Python/venvs/mia312/bin/python graph_proto_app.py --store files:/tmp/r05cp25/s --accounts /tmp/r05cp25/a --user owner:secret --port 8801
```

Then in Firefox:
1. Log in at http://127.0.0.1:8801/ as `owner` / `secret` (the old prototype page; it sets the session).
2. Layout A (in place): http://127.0.0.1:8801/edit/?layout=A
3. Layout B (side panel): http://127.0.0.1:8801/edit/?layout=B

The switch "Prototype layout" in the actions row changes the layout at any time, also while editing. The theme follows the main app's choice (`mia.theme`) or the system.

## Outcomes
| Item | What the user tried (Given / When from the outcome) | What was observed | Result (met / partly / not met / not tried) | Finding |
|---|---|---|---|---|
| CP21, FR-92, OC-5 | Given a workflow graph (e.g. `chat@1`): Edit; add a processing step; its form asks for a tool from the toolbox list with trust and lifecycle; add a loop-controlling step, clear its limits (a limit is named as needed); any other field is JSON text | |met | |
| CP22, FR-72, FR-73, OC-9 | Given `odd.plan` (a kind the program does not know): it opens, the kind is named, Edit is not offered and the reason is given; on an older version no Restore is offered | |met | |
| CP23, FR-94 | Given the old prototype page (http://127.0.0.1:8801/): the copy form of a step offers only graphs of the same kind (copy is G-V4.EDITPLUS since D-608; not placed in the two layouts) | |met | |
| CP24, FR-68, FR-69, FR-91, OC-1, OC-2, OC-4, layout A | Given `ctx.lookup` in layout A: Edit; add a `claim`; see `category` and `source_note` named and Keep disabled; fill it in the left column; connect it to `t.water` (only `about` offered); Undo and Redo; keep; open History, choose version 1, Restore |no restore  | partly | |
| CP24, the same in layout B | Given `ctx.other` in layout B: Edit; add a `person`; fill it in the side panel; connect it to `t.math`; keep; Save arrangement after moving a step | |met |A bug: after arangement saved nodes can't be moved anymore |
| CP24, NFR-18 | Without instructions: the time from opening a graph to the first kept change, in the layout you prefer (target: under three minutes, settled in Validate) | |B | |

## Layout choice (FR-68, FB-1)
| Layout                                                                                                                                               | Chosen |
|------------------------------------------------------------------------------------------------------------------------------------------------------|--------|
| A in place: actions row with all editing controls; the left column becomes rule report, form and changes                                             | [ ]    |
| B side panel: a third column right of the picture with rule report, add step, connect, form, changes, Keep, Discard; the left column stays read-only | [X]    |

Remarks on the chosen layout (what to change before it becomes a requirement):

Recorded by the agent from the owner's remarks in the session (D-616 to D-618): the editor must follow dark mode as the product page does (NFR-14); after Save arrangement the steps could not be moved any more (finding 22); drawing a connection by dragging from step to step in the picture was expected (finding 24); the way to restore was not found, in layout A nor in B (finding 23, D-619; the owner corrected the B row after the session).

## Open decisions found (see `prototype-report.md`)
| # | Question | Agent's recommendation | Owner's decision |
|---|---|---|---|
| F5 | Is the `kinds` route a read route (any logged-in account) or an owner route? | already decided: a read route (D-611 (1), A-210) | decided, nothing to fill |
| F9 | Saving the arrangement of a graph the editor cannot change (unknown kind): allowed or refused? | already decided: allowed (D-611 (3), A-210) | decided, nothing to fill |
| F14 | The rule report and Keep stay in view while the form scrolls, in the chosen layout: a requirement of EDIT? | yes || as recommended (D-616) |
| F17 | The left column's heading in edit mode (layout A only): "Editing" instead of "Selection"? | yes, if A is chosen || moot, layout B chosen (D-616) |
| F19 | The editor's hooks into VIEW's product `viewer.js` (one viewer with an editor interface) rather than a second viewer: changed in EDIT's task, VIEW's checks kept green? | yes || as recommended (D-616) |

## Carry-over (proposed by the agent; the owner decides before Plan step 1b)
| Item | Proposed | Decision |
|---|---|---|
| the chosen layout (A or B) with findings 14 to 17 and 20 applied | adapt: a requirement group of EDIT (where each control lives, rule report and Keep in view, Tab order) || as proposed (D-616) |
| the five viewer hooks (finding 19) | adapt: an interface of VIEW's `viewer.js` for the editor, specified in EDIT's requirements || as proposed (D-616) |
| `graph_app_edit/editor.js` (placing the controls, edit mode in and out, keep, restore, arrangement save) | adapt: rewritten test-first in EDIT's tasks; the layout not chosen is dropped || as proposed (D-616) |
| `graph_app_edit/api.js` (the page's client of the write routes) | adapt: VIEW's `api.js` gets the routes of IF-104 v3 || as proposed (D-616) |
| the prototype switch and `/edit/` route | drop: prototype only || as proposed (D-616) |
| `cp24.test.mjs`, `cp24_browser.py` | adapt: as the scenarios of EDIT's page checks || as proposed (D-616) |
| ASM-18 (Restore in the actions row), ASM-19 (the step list stays in edit mode) | adopt as requirements || as proposed (D-616) |

## Sign-off
- [X] Outcome rows filled and the layout chosen by the owner
- [X] Open decisions and carry-over decided by the owner

Signed by maldun / date: 2026-11-28
