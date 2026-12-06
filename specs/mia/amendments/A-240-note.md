# A-240: IF-203 v4, stored graphs in snapshots (G-V4.GRAPHSTORE.MIGRATION Plan, 2026-11-28)

Status: **drafted (D-561 (1), (2), D-565); a joint amendment at G-V4 (IF-203 is frozen, D-393); for the consumers' agreement and the owner's install and approval.**

- From: OC-2 of MIGRATION (FR-47 on the stored form). Snapshots know only the library kinds (`snapshot_store.KINDS`), and their restore moves the `current_versions` pointer, which no reader of the stored form honours (`GraphModel.read_graph`, `graph_api_v2`, `Core._stored_graph` read the newest version).
- Owner (questionnaire, 2026-11-28, D-561): (1) a snapshot names every stored graph's newest version; a restore saves the named content as a new version, as the v2 restore route does (REQ-API-041), with a `restore` entry; (2) an item of an old kind whose record was removed restores the stored version whose `migrate` entry (IF-302 v16, A-241) names it.
- Text: `A-240/IF-203-workflow-library.md` (v4): one operations row for the graph items, two error rows, golden examples 13 to 16 (16 from CONTEXT's notes, D-567), the version row. Operations, errors and examples of v0 to v3 unchanged.
- Requirements: REQ-WFM-222 to 225 (goal `requirements.md`, group SN).
- Consumers and their agreement (Joint amendments, `G-V4/goal.md`): N-2.1 (graph API v1 and v2: no snapshot operation used; VIEW's agreement taken by delegation, D-565), N-2.4 (no snapshot operation), G-V4.CONTEXT (agreed, reported by its session, D-568; its notes in the text, D-567), G-V4.EDIT (agreed by the owner, D-573).
- Comes with step 4 of MIGRATION's Plan: the suite rows TC-IF-203-18 to 21 (TC-IF-203-10 to 17 are the v2 suite's) in the new suite file `tests/acceptance/contract/test_if_203_v4_graph_snapshots.py` and the mock `tests/helpers/mocks/if_203_graph_snapshots.py`, staged in `goals/G-V4.GRAPHSTORE.MIGRATION/red-tests/`, installed with the text, A-241 and MIGRATION's red tests by the owner's script `tools/apply_amendment_a240.sh` (D-570).
