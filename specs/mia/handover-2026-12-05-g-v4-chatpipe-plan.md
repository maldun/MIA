# Handover: G-V4.CHATPIPE, Phase 2 (Plan), in a fresh session (2026-12-05)

For the session that plans G-V4.CHATPIPE. Read `CLAUDE.md`, load `dev-workflow`, `plan-phase`, `agent-app`, `agent-app-plan`. **Do not start Plan yet if G-V4.KOKORO is not finished: the owner wants KOKORO done first (see "Order").** Stop and ask on real judgment (a protected test, an interface, a trust boundary).

## Order (owner 2026-12-05, after the Explore) – read first
- Earlier the same day the owner decided "CHATPIPE after BUILDER, before KOKORO". **Later the owner said: finish KOKORO before the CHATPIPE Plan.** The later statement counts; the goal records `G-V4.CHATPIPE/goal.md` ("Order" line and decision 4) still carry the earlier order and must be corrected by the session that starts (decision number D-TBD from the owner's block).
- **SETTLED later the same day (owner 2026-12-05, D-TBD): KOKORO both stages first; KOKORO waits for REPLAY and EDITPLUS but not for CHATPIPE and its three children; the goal records of CHATPIPE and KOKORO were corrected to say so. The conflict text below is kept as history; the emotion quick fix is not done now, it waits for EMOTION. The streaming-model-nodes question stays open for the Plan.**
- **Conflict (history, now settled).** `G-V4.KOKORO/goal.md` says it depends on "every other G-V4 subgoal merged" (D-756 (2): done in one go after them). Since 2026-12-05 `G-V4/goal.md` lists G-V4.CHATPIPE among the subgoals, and `goal/v4.replay` (55 commits ahead) and `goal/v4.editplus` (31 ahead) are not merged either. Options for the owner: (a) change D-756 (2) so KOKORO does not wait for CHATPIPE and its three children (EMOTION, RECORD, LEARN), and decide whether it waits for REPLAY and EDITPLUS; (b) let KOKORO wait for all of them and CHATPIPE Plan waits too (circular: not possible); (c) keep the earlier order. Ask the owner with a questionnaire before anything else; the agent does not decide.
- KOKORO state: `Proposed`, Explore not started (first look of 2026-12-01 only), repository of stage 2 `https://github.com/maldun/MIA-Kokoro.git` (only the owner pushes). Stage 1 = a folder of the MIA repository, stage 2 = its own repository.

## What KOKORO changes for the CHATPIPE Plan
- The runner (router, call node, any streaming change) would live in MIA-kokoro, not in the MIA repository: requirement subjects, module paths and the 83 protected chat tests (IF-101 41, `test_chat_skill_turns` 26, IF-201 16) must be planned against the layout KOKORO leaves. Protected acceptance tests find the repository by `storage.py`; `__file__` paths and the import fallbacks are what KOKORO touches.
- KOKORO's first look names the MIA-specific modules the core pulls in: `chat_log`, `persona`, `skill_digest`, `behaviour`, `constants`. CHATPIPE touches `behaviour` (silent repair), `persona` and the chat log. How KOKORO cuts them (handed in from outside) decides where CHATPIPE's pieces go. Read KOKORO's Explore and Plan results first.
- The Explore had put "streaming model nodes" out of scope because KOKORO stage 2 would move the runner. With KOKORO done first, that reason is gone; ask the owner whether to reconsider it (not decided).

## State of the CHATPIPE records (all committed and pushed, `goal/v4` at `9df96874`)
- Goal records: `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/goals/G-V4.CHATPIPE/goal.md` (owner ticked `Accepted by`), and the siblings `G-V4.CHATPIPE.EMOTION`, `G-V4.CHATPIPE.RECORD`, `G-V4.CHATPIPE.LEARN` (boxes empty). Order of the four: CHATPIPE slice 1, EMOTION, RECORD, LEARN.
- Amendment draft (not approved, not installed): `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/amendments/draft-chatpipe-internet-setting/amendment-draft.md`. Owner: decide in this Plan; if approved, the switch lasts one session and is off at the next start. Until decided, slice 1 has no internet skills from chat.
- No requirements, IDs, tests, branch or worktree exist for CHATPIPE. Decision and amendment numbers are `D-TBD` and `A-TBD`; take new IDs only through `/home/maldun/prog/Python/MIA/id_registry.py`, D, A and TD only from the owner's blocks.

## Owner's decisions so far (all to be recorded with numbers)
- Slice 1 = rule router + sub-skill files; `Communicator` keeps persona, history, dreaming, emotion mapping, voice callbacks; one parametrised `converse` code node still streams. No model router yet. TTS unchanged.
- Four goals in order CHATPIPE, EMOTION, RECORD, LEARN. EMOTION: tolerant reading and silent repair, retire the punishment, new emotions auto-added after repeats with undo (guards listed in its record). RECORD: the existing thumbs (IF-201 votes) as feedback. LEARN: weights on the edges of the chat graph, starts with a spike.
- Consequence for slice 1: the chat must become a stored graph with real edges (router to sub-skills); today it is one code node and not a converted skill (`eval-spec.md:137`).

## Facts the Plan can build on (read-only, 2026-12-05; details in the goal records)
- Plain chat already runs `core.run("chat")`; slash commands are routed by rule in `chat_service.py`. No router node, no sub-skill call node; `branch` is two-way. Model nodes do not stream (`pipeline_model.py:131`). The internet gate `reaches_internet(skill)` checks the top-level skill only (`pipeline.py:344-345`): a call node must repeat it with `started_by` inherited.
- Owner's data (counts only, logs end 2026-11-20): 94 user messages in 10 days, 62 plain; 14 of 74 plain answers (19 %) show `disagree!` + `emotion_forgotten`; history 50 messages, about 5.9k tokens by chars/4, up to 101 messages allowed against `num_ctx` 8192; no persona file (`calibration.txt`, 265 characters); no context graph in the live store; 605 votes, 604 from one day (load test), none negative.
- Spike: `data.weight` on workflow-graph edges is stored and read back unchanged; node data is a closed schema (a `weight` on a node was refused); every save is a new graph version. Not examined: whether the graph runner passes edge data to a node; a weight in a data node's `value`.
- Not examined at all: the wording of IF-101 and IF-201 on penalties; `reproduce.py` and `run_explain.py reproduce` for RECORD; the live run logs after 2026-11-20; how Ollama truncates an over-long history.

## To do in the Plan (after the order is settled and KOKORO is done)
1. Update the goal records for the order (owner decision D-TBD), then Plan step 0: scope, outcome criteria, split check of slice 1 only (EMOTION, RECORD, LEARN plan later).
2. Step 1a: HLS items (router, sub-skill files, token budget, context read); the token split proposed in the record is a starting point, to be checked with Z3 (`agent-app-plan`).
3. Step 1b: requirements in EARS form with groups: router, sub-skill files, token budget, context read, no regression (IF-101, IF-201, `test_chat_skill_turns`; `converse` keeps its signature), internet setting only if approved. Review in groups with the owner.
4. Eval material: a routing suite of about 40 to 60 cases and answer-quality cases. **The owner labels; drafts go to `specs/mia/eval-drafts/`; the agent never sets labels and never touches the holdout.** The first routing mix is in the CHATPIPE record (counts: greeting 15, explain 15, yes/no 21 of which 8 answer a pending question, expression 5, command-like 5, memory 1).
5. Test spec with scenarios, test requirements, red tests, task plan with an early deploy task; threat model entries for the router and the call node (THR, red-team cases).
6. Amendments: any change of a protected test or of REQ-RUN-001 goes through `amendments.py` as a proposal; the owner installs it.

## Rules and traps
- Run every Python with `/home/maldun/prog/Python/venvs/mia312/bin/python`; never create a venv in the repo or a worktree. Name paths in every `git add`. The owner pushes (`git push -4`, `-u` if no upstream); never push.
- A new branch and worktree only after the order is settled: `git worktree add .claude/worktrees/chatpipe -b goal/v4.chatpipe` from `goal/v4` (the peer session asked for no CHATPIPE branch before BUILDER was merged; BUILDER is merged at `e195f436`).
- Real model runs only after `ListAgents` and a message to the running sessions; the Ollama server is shared.
- Owner's data is private to the machine: no message text in files; counts and categories only.
- Privacy-only findings rank low (memory); untrusted web text still matters.

## Start prompt
```
Plan G-V4.CHATPIPE (Phase 2). Read CLAUDE.md and
/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/handover-2026-12-05-g-v4-chatpipe-plan.md,
then /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4/specs/mia/goals/G-V4.CHATPIPE/goal.md and its three siblings. First check with the owner (questionnaire)
that G-V4.KOKORO is finished or that its order against CHATPIPE is settled (D-756 (2)); if not, stop. Load dev-workflow, plan-phase, agent-app, agent-app-plan.
Plan step 0 for slice 1 only. Do not merge, tag or push. New IDs only through /home/maldun/prog/Python/MIA/id_registry.py. Never label eval cases.
```
