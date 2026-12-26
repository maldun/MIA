# A-362 – TC-KOK-009: the core's own tests run without MIA

G-V4.KOKORO.FOLDER, plan item "Checks written later" (before T-18). Verifies REQ-KOK-039. One new protected file: `tests/acceptance/kokoro/test_kokoro_own_tests.py`.

## What it does
It copies the repository twice, removes MIA's modules from the second copy, runs the listed tests (`CORE_TESTS`, 54 files) in both and compares: all pass, same number run and skipped.
MIA's modules are computed, not listed: every root `*.py` that is not the old name of a module of `mia_kokoro`, plus root `constants.py`, `graph_api.py`, `graph_api_v2.py` and `tests/helpers/mia_agent.py`.
About 40 to 90 s.

## The list (measured on 188cdcbd)
Of 84 test files that import only core modules, 57 pass without MIA and 27 fail. On the list: 51 of the 57 and 3 of the 27.
- Left off although they pass (they test MIA's library entries and eval suites): compound_suites, memory_write_skill, research_suite, seed_workflows, skills_as_tasks, verify_workflow.
- On the list and red until T-18 (written in T-13, T-17, T-19): context_characterization, graph_web_access, workflow_library_characterization. They take MIA's registrations through `tests/mia_storage.py` or `mia_registrations`; T-18 gives them a neutral fixture (those files are not protected).

## Owner decision
The other 24 failing files are not on the list, among them tests of core modules (storage, toolbox, graph_model_*, context_builder, context_graph, workflow_library, library_snapshots, script_checks and others) that borrow MIA's registrations or read her files.
The plan's line ("the list of the core's tests from T-11 to T-19") does not ask for them; REQ-KOK-039 ("the core's test suite") can be read to. Adding them means adding their names to the list and rewriting their fixtures in T-18.

## Also to know
The listed tests import the old root names; the stand-ins stay in the second copy. In the core's own repository (REPO) the tests have to import `mia_kokoro`.

## Validity (scratch copies of 188cdcbd, 2026-12-22)
- With the draft: 1 test, red, exactly the three named files fail.
- The three taken off the list: OK.
- Planted `import persona` in the listed `test_toolbox_namespace.py`: red, that file named.
