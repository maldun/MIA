# Goal G-V4.CHATPIPE.LEARN – The chat workflow learns from feedback through weights on its graph (DRAFT, research-grade)

Proposed 2026-12-05 by the owner (maldun) in the Explore of G-V4.CHATPIPE. Draft: no requirements, IDs or tests yet. `D-TBD` and `A-TBD` come from the owner's blocks. This goal starts with a spike; the plan is written only after the spike and after G-V4.CHATPIPE.RECORD has produced data.

- Kind: subgoal
- Parent: G-V4.CHATPIPE
- Statement: The chat workflow is a graph with weights that judging ("debating") nodes use to decide, and the owner's feedback in the chat adjusts those weights in small, bounded, reversible steps, without a new runner.
- Exit criterion: to be set in Plan after the spike
- Supervision: supervised
- Accepted by: [ ] Stefan Reiterer (owner)
- Line of work: goal/v4.chatpipe.learn (to be cut when it starts)
- Depends on: G-V4.CHATPIPE slice 1 (the chat is a stored graph with edges), G-V4.CHATPIPE.RECORD (labelled sessions and a holdout)
- Order: last of four (CHATPIPE, EMOTION, RECORD, LEARN)
- Status: Proposed

## Owner's decisions of 2026-12-05 (record numbers D-TBD)
1. The workflow is a fuzzy graph with weights on nodes and edges; joining nodes judge by those weights; no re-implementation of the runner.
2. **Weights are stored on the edges of the chat graph** (the owner's choice; the agent had recommended a separate weights record).
3. Feedback is the existing thumbs up and down (G-V4.CHATPIPE.RECORD).
4. TTS stays as it is.

## What the read-only spike of 2026-12-05 showed (throwaway script in the agent's scratchpad, temp folder, no model)
- A workflow graph accepted `data.weight` on its edges and returned it unchanged on reading; edge data is a free object (`graph_tables.py`, `graph_edges`).
- Node data is a closed schema (`type` plus the fields of its type); a `weight` on a node was refused (`schema_break`). Data nodes have `value` and `parameters` fields; a weight there was **not tested**.
- Every saved change is a new graph version (second save gave version 2): a learning step per vote would flood the version list. Updates must be batched.
- Rules R1 to R5 allow weights (they ignore extra edge data) and keep the graph a DAG, which fits a small feed-forward judging graph; there is no gradient training in the graph model.
- `verification.py` has `experts` and `tally`; `tally` takes a confidence per vote but decides by plain majority. A weighted `code.debate` would be a new library node, not a change of the runner.

## Facts that limit the design
- **The chat is not a stored graph with edges today.** `library/pipelines/chat/1.json` has one code node, and the chat is not among the converted skills (`eval-spec.md:137`). Weights on edges need the router and sub-skills of CHATPIPE slice 1 first. Whether the graph runner hands edge data to a node was **not examined**.
- **Data is thin.** 62 plain messages in 10 days; thumbs almost unused (see RECORD). To tell a 19 % slip rate from 9 % at plus or minus 10 points takes about 58 answers (3.84 times 0.15 divided by 0.01), roughly 10 days of chat per comparison. Only a handful of weights (5 to 10) can be learned, from priors the owner sets.
- **A weight update is a graph change.** `CLAUDE.md` says to bump the version of a pipeline with every change of graph. Weights must be treated as state with their own **weights version** that every run record pins, not as a new pipeline version per update; Plan has to write this rule down, and the owner and the learner share one version history because the weights sit on the edges (learned versions get their own author name).

## Guards proposed (to be fixed in Plan)
- Only runtime code with a bounded update rule changes weights; a model's output never does, and the coding agent never tunes them. A debating node may call a model to judge; its output only chooses an answer.
- Evals run on a frozen snapshot of the weights, with holdout cases that never feed an update.
- Bounds: a weight stays inside a range, steps are small, updates are batched (for example once per session), and one action restores an earlier version.
- BF-2 guards against sycophancy and reward hacking: thumbs up must not reward flattery; the plan names a check for it.
- Owner-set priors; learning is a slow adjustment, never a replacement.

## Spike first (Plan step 0)
1. Does the graph runner pass edge data to the node it feeds? Does a weight in a data node's `value` work as well?
2. Replay the recorded, labelled sessions of RECORD offline on frozen weights: is there any signal at all in the owner's feedback?
3. Result decides whether this goal is planned, shrunk or parked.

## Phases
| Phase | State | Record or reason |
|---|---|---|
| Explore | open | the spike above; this record is the starting text |
| Plan | open | after the spike |
| Implement | open | – |
| Verify | open | – |
| Commit | open | – |
| Deploy | open | empty expected |
| Validate | open | – |
