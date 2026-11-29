# Plan: G-V4 (the iteration goal's own tasks)

**Goal:** `specs/mia/goals/G-V4/goal.md`   **Status:** Approved (2026-11-29, written by the agent, for the owner's approval)   **Decisions:** D-750

G-V4's work is done in its subgoals; this plan holds only the tasks that belong to the line `goal/v4` itself. So far one: the living MVP (D-750).

## Deployment and feedback (M51)
- **Environment:** the owner's host (Fedora, podman), beside the release instance of `deploy/compose.yaml` (port 8585, loopback). The living MVP is a second compose project with its own port and its own store; it shares the Ollama server (one model server, no queue between users: its model calls are the owner's use, not test runs).
- **Deploy command:** `deploy/deploy-current.sh [<commit>]` (default: the head of `goal/v4`), built by T-LIVE-01.
- **Cadence:** after each merge into `goal/v4`, by a post-merge hook or by the session that merges; on request; never blocking the fast stages (M27).
- **Record:** `specs/mia/deployment/current-state.md`, overwritten at each refresh.
- **What it can show:** `specs/mia/goals/G-V4/prototype/status.md` (mock / working / real / not yet per part), brought up to date by T-LIVE-01 and at each merge.

## Tasks
| Task | Implements | Green when | Depends on |
|---|---|---|---|
| T-LIVE-01 The living MVP: deploy the head of `goal/v4` on a copy of the live store | D-750 (M51) | the done list below | – |

### T-LIVE-01: The living MVP
- **What it delivers:**
  1. `deploy/deploy-current.sh [<commit>]`: builds the image from a clean checkout of exactly that commit (a temporary worktree, never the owner's folders), tags it `localhost/mia:dev-<short commit>` and `localhost/mia:dev`, copies the live store into the living MVP's own store with the existing whole-store move of `graph_store_transfer.py` (G-V4.GRAPHSTORE.TRANSFER; read only on the live store), starts it as compose project `mia-live` on its own loopback port (proposed 8686) with `MIA_IMAGE=localhost/mia:dev`, waits until it answers, runs the smoke checks that need no model, and rewrites `specs/mia/deployment/current-state.md` (commit, date, port, store copy time, result). One command, repeatable, no manual steps; a failed build or smoke leaves the previous living MVP running.
  2. The label `dev+<commit>` visible on the running page (footer or status bar) and in `--version`, passed into the image at build time; the release build keeps its tag.
  3. A post-merge hook for `goal/v4` (`tools/hooks/post-merge-living-mvp`, installed by the owner, agent configuration is the owner's: M20) that runs `deploy/deploy-current.sh` in the background and logs to a file; plus the same call as the last step of the merge handovers.
  4. `specs/mia/goals/G-V4/prototype/status.md` brought up to date with what is real on `goal/v4` today (VIEW, CORE, RULES, RUN, TRANSFER, MIGRATION as merged; EDIT after its merge), each row with the merge commit.
- **Must not:** write the live store or the release instance's volumes; pull images (bases pinned by digest, as `deploy/build.sh`); change `deploy/compose.yaml`'s release behaviour (an override file or `-p mia-live` with env only); add a dependency; touch protected material.
- **Checks (test first):** a shell test of `deploy-current.sh` on a throw-away store and port (the image built from a commit, the copy taken, the page answers with `dev+<commit>`, the live store's files unchanged by checksum, a second run replaces the first, a broken commit leaves the old one running); the existing smoke checks of the stack; `bash tools/regress.sh` unchanged.
- **Open points for the owner (asked before the code, as a questionnaire):** the port; files or database for the copy (TRANSFER's gate "live store to the database", D-460 (1), is open); whether the hook may also run when a merge comes from a pull.
- **Done when:** the checks green; one real refresh on the owner's host from the head of `goal/v4`, recorded in `current-state.md`; `status.md` current.

## Plan gate
- [X] Plan approved by the owner. Date: 2026-11-29
