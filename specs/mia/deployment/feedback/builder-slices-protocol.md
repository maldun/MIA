# Feedback protocol: G-V4.BUILDER, slices 1 and 2 together

Written 2026-12-01 at the end of T-09. Slice 1 (after T-07) was not held; its questions are folded in here (plan.md, "Feedback slices"). The owner runs it, on their own documents; it is feedback, not verification.

## Where
- After the merge into `goal/v4`: the living MVP (http://127.0.0.1:8686, https://localhost:8687), refreshed by the post-merge hook.
- Before the merge, for a look: `deploy/deploy-current.sh <commit of goal/v4.builder>` puts the commit on the same port (no release, no tag). It replaces what the living MVP shows: ask the sessions that use it first (TINY's Validate, reviews).
- Ollama up (`curl http://127.0.0.1:11434/api/tags`); MP-light for the builds.

## Slice 1: the command (FR-110, VAL-014, VAL-015)
1. Pick three to five of your own documents (.md, .txt, .pdf), one of them long (several pages).
2. Make a throw-away context graph in the editor (or use one you do not mind changing).
3. `python tools/build_context.py --url http://127.0.0.1:8686 --graph <id> <file or folder>` (the living MVP's port; the default is 8585; login asked once).
4. Note per document: what it printed (saved, refused and why, the limit, a warning); the time it took.
5. Open the graph in the viewer: are the proposed items dashed and named "proposed"? Do the refusals make sense?

Questions:
- Q1 (VAL-014): did a document hit the limit of 300 proposals or 600 s? Was that too early, too late, about right?
- Q2 (VAL-015): relations are kept only when both ends are in the passage or its neighbouring sentences. Did you miss relations you expected? Did any wrong one get through?
- Q3: was the warning on instruction-like text (if any) right, too eager, missing?

## Slice 2: the editor and a skill (OC-2, OC-3)
1. Open the graph in the editor. Confirm some items one by one, some by a selection (Ctrl or Cmd click), change the name of one, delete what is wrong, then "confirm all proposed" for the rest; keep.
2. Check that connections between confirmed items are no longer marked (REQ-GA-209) and that the panel shows source, passage and "confirmed by".
3. "Build from file" in the editor's actions row on one more document; read the warning (if any) and the summary.
4. If a workflow with a read stage exists for you: run it and look at what the model step was given (the run record names graph and version).

Questions:
- Q4: was confirming quick enough for a real document (about how many items per minute)?
- Q5: is "source and original" enough to judge a proposal without opening the document?
- Q6: anything that surprised you, or that you would want before using it daily.

## Record
Write the answers (or dictate them) into `specs/mia/deployment/feedback/builder-slices-<date>.md`; the agent turns them into FB items and, where understood, into tests.
