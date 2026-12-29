# A-365 – protected checks follow the core into mia_kokoro

G-V4.KOKORO.FOLDER T-11 to T-19 moved the core into `mia_kokoro/` (and `mia_kokoro/web/`) and left root stand-ins. Checks that parse a file by path or match a module name now look at a stub, or past the module, and pass whatever the code does. No check is weakened; no expected value of behaviour changes.

## Files (9)
| Check | File | Was | Now |
|---|---|---|---|
| TC-RUN-043 | `test_run_graph_order.py` | searches root `graph_run.py` | `mia_kokoro/graph_run.py` |
| TC-RUN-049 | same | imports of 4 stand-ins | the 4 modules and their 7 split parts; the parts are inside the allowed set |
| TC-GTB-051 | `test_graph_loader.py` | root `graph_rule_set.py` | `graph_rule_set.py` and `graph_rule_checks.py` of the package |
| TC-GTB-012 | `test_graph_records.py` | closure from the stand-in | closure from the package module, relative imports followed |
| TC-EVL-011 | `test_eval_platform.py` | root `eval_platform.py` | the package module; a relative import counts as a neighbour |
| TC-WFM-216 | `test_migration_writers.py` | root and extensions | also `mia_kokoro/**`; allowed writers are the package's `workflow_library.py` and `web/graph_api.py` (no root file) |
| TC-KOK-005 | `kokoro/test_kokoro_edit.py` | blocks `graph_api_v2` by first name part | also `mia_kokoro.web` and its modules |
| TC-KOK-006 | `helpers/kokoro_core.py`, `kokoro/test_kokoro_scan.py` | `from .web import ...` not seen as the web part | seen, with two new plants in the self-test |
| TC-KOK-003 | `kokoro/test_kokoro_web_part.py` | account imports of one file | of every file of `mia_kokoro/web/` |

The part lists of TC-RUN-049 extend an allowed set: `graph_rule_checks`, `graph_rule_constants`, `graph_constants`, `graph_schema_constants`, `graph_node_types`, `field_language`, `json_types` hold what was in the four modules before the split; each is inspected under the same rule.

## Audited and left as they are
- Contract loaders by path (IF-301 v1, v4, v5, v6 suites, `_real_storage_module`, `_real_graph_tables`): a stand-in takes over every attribute of the package module. Planted `raise` in the package's `graph_rule_set.py`, `graph_tables.py`, `storage.py`: the suites fail.
- TC-RUN-065 (`web_app.py`), skill, extension, data and CSS walks, `test_kokoro_defaults.py` (reads the package): not affected.
- TC-RCX-013 (known red on the branch) is not part of this.

## Validity (git clones of 188cdcbd, 2026-12-22)
All drafted files OK unplanted. For each row one planted violation in the package: the installed check passes it, the draft fails.
Plants: `graph["nodes"]` in graph_run; `from . import graph_model` in graph_tables and in graph_rule_checks; `def _find_cycle` in graph_rule_checks; `import pickle` in graph_constants; `from . import library` in eval_platform; `put("workflows", ...)` in core; `from .web import stores` in `restore_snapshot` and in core; `import accounts` in web/access.
