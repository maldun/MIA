# A-316: wording of V-18 to V-20 (G-V4.BUILDER, 2026-12-05)

Status: **drafted; for the owner's install.** Answers of the owner (questionnaire after the re-Verify, D-951): V-18 amend the wording, V-19 amend test-spec to the real level, V-20a state the stretch rule, V-20b name `ReadTimeout` too.

- **V-18:** REQ-CGB-050 and TC-CGB-059 say the run log's status is `error` with the REQ-RUN-003 sentence; `failed` is the route's state (TC-CGB-060 already says so).
- **V-19:** TC-GA-211 and 212 get the level `js` (fake DOM, as TC-GA-210); TC-GA-212's Given is the values of the test (edge e1, document `doc.md`, original relation "points at"); TC-CGB-060 names the real route.
- **V-20a:** REQ-CGB-048 and IF-107 v1: the document side is the first stretch of whole words, else inside longer words, with the punctuation sticking to its ends.
- **V-20b:** REQ-CGB-050 names the read timeout (five errors in TC-CGB-059); no retry (D-949). Code follows in a task (test first): `pipeline_model._unreachable` names `ReadTimeout`; check that the client's read timeout is not shorter than a slow model answer, or a long answer would end the run failed.
- Install after A-315: `bash tools/apply_amendment_a316.sh`, then `--do`; commit "plan: A-316 installed". No protected test files change (TC-CGB-059 and 060 are unprotected tests). REQ-CGB-048 and 050 are `Draft` in the files: the owner approves.
