# Spike: does a dependency graph find broken tests better than grep? (2026-12-28)

Rule fixed before the run: `~/.local/state/mia-live/ctxquality/impact/plan.md` (script `impact.py`, `result.json`, `run.log`). The graph is built by a parser from the repository; no model.

**Verdict by the rule: not passed, the graph is not built.** It finds more, but selects more than twice as much.

29 commits since 2026-10-25 that touched `skills/` or `library/`; 20 test modules broke (pass on the parent, fail with the commit's product files over the parent's tests, confirmed by a second run).

| | grep for the changed names | graph |
|---|---|---|
| Broken modules found | 16 of 20 (0.80) | 20 of 20 (1.00) |
| Modules selected, median | 6 | 37 |

Without the three commits seen before the rule was written: grep 14 of 17, graph 17 of 17, medians 6 and 33.

**After the run, not part of the verdict:** 37 of roughly 100 to 400 modules could still be worth running before a commit. A narrower graph would have to be tested on other commits.

**Limits:** no network and no containers, so breaks visible only there are not counted; 4 grep misses are few; five flaky modules were left out.
