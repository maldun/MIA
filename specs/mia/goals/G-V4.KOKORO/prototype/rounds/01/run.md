# Prototype run 01: G-V4.KOKORO (a minimal second agent on a seamed core)

<!-- Authorization of ONE prototype run (dev-workflow/references/prototyping.md section 3, M46). Accepted by the owner as D-967.
     Prepared by the agent on 2026-12-11 with its recommended values; the owner checks or changes them and signs the
     authorization (Authorized by, Date, the fingerprint row). The agent never authorizes itself.
     Precondition met: TLS approved by the owner (commit 61c814a1); spec_check.py shows no TS errors. -->

**Kind:** prototype
**Authorized by:** Mal'Dun Finsterschreck
**Date:** 2026-12-11
**Level:** MVP        <!-- the minimum that already works end to end; no polish; nothing new beyond what the outcomes in scope need -->
**Scope:** FR-112 and NFR-029 (a minimal second agent built on the core alone), with FR-114, FR-115 and NFR-027 as far as that agent needs them (the seams of findings 2, 3, 4, 5, 6 and 14, cut in the worktree), FR-116 for one change made both ways, and FR-113 as an indication only (MIA's unit suite on the seamed code). FR-120 (the graph pages for another agent) at mock-up level: a written walk-through of how a second agent switches them on, with no code. Out: FR-117 to FR-119, the folder and repository moves (stages 1 and 2), any protected test, eval suites, real model runs.
**Budget:** one session, at most 4 hours of agent work; the run stops there and reports
**Worktree:** /home/maldun/prog/Python/MIA/.claude/worktrees/prototype-kokoro
**Branch:** prototype/g-v4.kokoro

<!-- git worktree add .claude/worktrees/prototype-kokoro -b prototype/g-v4.kokoro <commit of this run.md> -->

## What the agent may do
- Work **only inside the worktree**, with the test venv `/home/maldun/prog/Python/venvs/mia312` (read only, no installs) and no ports of the running MIA or the living MVP.
- Cut the seams in the flat layout of the worktree, with no folder move. The edit semantics and builder runs go out of `graph_api_v2` into a pure module. The store gets its core tables and a way to register an agent's own tables, and its clock helper. The model profiles become a value. There is one set-up function (settings in, services out). MIA's own parts are registered from outside the core (speech rules, persona and digest scorers, `converse`).
- Write the minimal agent as a single script (for example `prototype/hello_agent.py` in the worktree) that uses only the core and does six things:
  1. runs one stored workflow graph on a **scripted model**;
  2. changes and versions a graph, with one rule break refused;
  3. builds a context graph from one short document with the scripted model, giving proposals only;
  4. confirms one item and reads it back;
  5. evaluates one workflow on three dev cases;
  6. opens the file store.
- Draft the developer description of NFR-029 as one page, and the FR-120 walk-through as one page.
- Run an import scan that shows whether the core closure is free of MIA and web modules. Run MIA's root unit tests (not the protected folders) as an indication for FR-113, and report the counts.
- Split the prototype into sub-nodes with explicit interfaces where that keeps rework local, recorded in a light `decomposition.yaml` in the worktree, following rule 7 of the `decomposition` skill (D-968): nodes are closed and talk only through their interfaces.

## What the agent may not do
- Change the TLS. Where an outcome looks unreachable, it proposes a change in the report.
- Touch `goal/v4`, `explore/kokoro`, any other worktree, `tests/acceptance/`, `tests/helpers/`, `tests/smoke/`, `tests/integration/`, `contracts/`, `benchmarks/`, `eval/suites/` or `eval/baselines/`, even in its own worktree. Protected tests that break are reported, not changed.
- Run a real model or Ollama call, read holdout material, use the network, add a dependency, or use production data, `data/` of the release or credentials.
- Present the result as verified, or promote any draft.

## Stop rules
Stop at the budget; when a seam would need a protected test or a contract to change; when a top-level outcome looks unreachable; or when the run would need anything not allowed above. Write `prototype-report.md` in this folder either way, with the carry-over table for the developer.

## TLS fingerprint (the protected part)
| Fingerprint | Reason | Decided by | Date |
|---|---|---|---|
| 0a904c9d8f38 | run authorized (signed by Authorized by above) | – | 2026-12-11 |
| 710402449ef2 | TLS changed during the run: FR-121 added (D-971, D-972), FR-114 relaxed (D-974); not in the scope of this run | [x] Mal'Dun Finsterschreck | 2026-12-11 |

## Validation plan
The owner validates the result with `validation.md` in this folder, one row per top-level item in scope (FR-112, FR-113 indication, FR-114, FR-115, FR-116, FR-120 mock-up, NFR-027, NFR-029). The owner tries the minimal agent and reads the two one-page descriptions. Planned within a week of the run; findings go to KOKORO's Plan, where the reuse review decides what is kept.
