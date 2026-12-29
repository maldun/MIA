# A-231: TC-GTB-068 and REQ-GTB-072 check the `to` end of a relation (G-V4.CONTEXT Verify V-1, 2026-11-30)

Status: **drafted by the agent (D-860); installed (`676ae61d`) and approved (`6348fd38`) by the owner 2026-11-30.** Draft in `specs/mia/amendments/A-231/` in the layout of the repository; installed by `tools/apply_amendment_a231.sh` (look by default, `--report` runs the changed check and the planted defect on a scratch copy, `--do` installs). Written outside the implementing session.

## What
- **REQ-GTB-072** (not protected, changed in place in `specs/mia/goals/G-V4.CONTEXT/requirements.md`): the acceptance criterion gets a `to`-end case: "`about` from `topic` to `topic` where `about` allows `from` `topic` and only `to` `claim` names `e1`". The text is unchanged. `Status: Draft (proposed change; in force until it is approved: <the approved criterion>)`, History line naming D-860.
- **TC-GTB-068** (not protected, changed in place in `specs/mia/goals/G-V4.CONTEXT/test-spec.md`): the row and the scenario get the same third graph ("the first three name `e1`"); History line on the scenario.
- **The protected check** `tests/acceptance/test_context_rule_set.py` (TC-GTB-068, `test_the_relation_rule`): one more case, golden 39 with the category `claim` added and `relations = [{"name": "about", "from": ["topic"], "to": ["claim"]}]`; `e1` (from `t1` to `t1`, both topics) is expected under `relation`. No existing assertion or expected value changes.
- **The defect** `specs/mia/goals/G-V4.CONTEXT/a231-defects.json` (new, not part of TR-CONTEXT-007's set): in `graph_rule_set.py` `_relation`, `(start not in relation["from"] or end not in relation["to"])` becomes `(start not in relation["from"])`; checks `tests/acceptance/test_context_rule_set.py` and `tests/acceptance/contract/test_if_301_v6_context.py`.

## Why
Verify V-1 (`specs/mia/goals/G-V4.CONTEXT/verification-report.md`): with the `to` end removed from the relation rule no acceptance, contract, unit, API or browser check failed (NOT CAUGHT, twice). REQ-GTB-072 says "does not allow its ends' categories", but its criterion and TC-GTB-068 used only a wrong `from` end (`about` from `claim` only). The code (`graph_rule_set.py:274`) is right; the gap is in the check. D-860: amend before Commit, no deferral.

The case keeps the start allowed (`topic` in `from`) so that only the `to` end can name `e1`. The report's wording "`about` from `claim` to `claim`" would make both ends wrong on golden 39's `e1` (topic to topic) and stay green under the defect; the case here is the mirror of the existing `from` case instead.

## The diff (protected file)
```diff
@@ def test_the_relation_rule(self):
-        """TC-GTB-068: the relation knows and a relation about allowing only claims as its start, used from topic to topic, each name e1; golden 40 and 41 do not.
+        """TC-GTB-068: the relation knows, a relation about allowing only claims as its start and one allowing only claims as its end, each used from
+        topic to topic, each name e1; golden 40 and 41 do not.
@@
         from_claim["relations"] = [{"name": "about", "from": ["claim"], "to": ["topic"]}]
+        # A-231 (D-860): the start topic is allowed, only the end is not, so this case fails when the rule stops judging the `to` end
+        to_claim = golden39_graph()
+        to_claim["categories"].append({"id": "claim", "fields": []})
+        to_claim["relations"] = [{"name": "about", "from": ["topic"], "to": ["claim"]}]
         cases = [  # label, the graph, the relation items
             ("relation knows", knows, [item("relation", ["e1"])]),
             ("about from claim only, used topic -> topic", from_claim, [item("relation", ["e1"])]),
+            ("about to claim only, used topic -> topic", to_claim, [item("relation", ["e1"])]),
```

## Evidence (2026-11-30, scratch copies, venv `/home/maldun/prog/Python/venvs/mia312`)
- `bash tools/apply_amendment_a231.sh --report` (draft installed on a scratch copy): `tests/acceptance/test_context_rule_set.py` 7 of 7 OK (TC-GTB-068 green on today's code), `tests/acceptance/contract/test_if_301_v6_context.py` 12 of 12 OK.
- `tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/a231-defects.json` with the draft installed: **caught** by `test_the_relation_rule` (TC-GTB-068). The same run on a scratch copy without the draft: **NOT CAUGHT** (V-1 reproduced). The tool restored the file each time.
- TR-CONTEXT-007's ten defects (`tr-context-007-defects.json`) with the draft installed: all ten caught, the same failing checks as in the verification report (run 5, the rule `relation` removed, now fails three subtests of TC-GTB-068, the new case among them).
- `trace_check.py --spec-dir specs/mia --tests-dir tests`: the same findings as HEAD (no new error); `test_doc_check.py` on the draft: 0 errors.

## Test requirements
TR-CONTEXT-007 (Applies to TC-GTB-063 to 068) and TR-CONTEXT-001 (exact values) are unchanged and hold for the added case. TR-CONTEXT-008 lists the changed protected checks **of v1 to v5** and EDIT's files; `test_context_rule_set.py` is CONTEXT's own v6 check (as `test_if_301_v6_context.py`, changed by A-228 without a TR-CONTEXT-008 entry), so `test-requirements.md` is not changed or staged. Verify's check of the protected material ("every changed protected file has a draft") is met by the draft under `specs/mia/amendments/A-231/`.

## What the script writes (every path)
| Installed path | Change |
|---|---|
| `tests/acceptance/test_context_rule_set.py` | TC-GTB-068: the `to`-end case (above) |

`--report` writes only into a temporary folder (removed at the end); `--do` also runs `tools/plant_defects.py`, which changes `graph_rule_set.py` for the length of one run and restores it byte for byte.

## Install (owner)
```
cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-context
bash tools/apply_amendment_a231.sh --report
bash tools/apply_amendment_a231.sh --do
git add tests/acceptance/test_context_rule_set.py
git commit -m "plan: A-231 installed (TC-GTB-068 checks the relation's to end)"
```
Then: REQ-GTB-072 and TC-GTB-068 to Approved, and a short re-verify of TC-GTB-068 with `a231-defects.json` (D-860).

## Sign-off
- [X] A-231 approved and installed by the owner (maldun). Date: 2026-11-30
