# Requirements: Workflow management (N-2.3, low level)

**Parent:** `specs/mia/nodes/N-2-backend/requirements.md` (N-2)   **Decomposition:** `specs/mia/decomposition.yaml`   **Status:** Draft (Plan, 2026-10-25)

The library of workflows and skills as versioned data, the graph rules, specification and benchmark records, context graphs, schedule and estimate, character variants. Provides IF-203; consumes IF-202 (measured costs) and IF-102. Refines the top-level requirements named in each `Parent`; the details of low-level nodes follow when this node is cut. Numbers marked *Plan* are fixed in the node that owns the measurement.

## Requirements

### REQ-WFM-001 – Skills as tasks
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall perform each kind of work as a task defined by a skill file and a pipeline selectable by every user.
- Rationale: refines REQ-BE-033
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: the selectable list shows each skill; a selected skill runs its pipeline
- Verified by: TC-WFM-001
- Status: Verified
- History: –

### REQ-WFM-002 – Versioned workflow library
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep every pipeline and workflow as validated data in a library with the lifecycle draft, tested, trusted and retired and store every edit as a new immutable version with author and time.
- Rationale: refines REQ-BE-035
- Parent: REQ-BE-035
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-10, AC-16: an edit creates version n+1 and leaves version n unchanged (exact)
- Verified by: TC-WFM-002
- Status: Verified
- History: –

### REQ-WFM-003 – No cycles
- Level: low   Subject: TaskRuntime
- Text: When a workflow is saved and before it runs, the Workflow management shall check by an algorithm that its graph has no cycle and name a cycle that it finds.
- Rationale: refines REQ-BE-036
- Parent: REQ-BE-036
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-27: a workflow with a cycle is refused with the cycle named; property test on generated graphs: every accepted graph has a topological order
- Verified by: TC-WFM-003
- Status: Verified
- History: –

### REQ-WFM-004 – Graph rules
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall refuse a workflow with two adjacent data nodes or a session node without a maximum number of cycles or a maximum time.
- Rationale: refines REQ-BE-037
- Parent: REQ-BE-037
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-27: each of the three violations is refused with the rule named (exact)
- Verified by: TC-WFM-004
- Status: Verified
- History: –

### REQ-WFM-005 – Model proposals stay drafts
- Level: low   Subject: TaskRuntime
- Text: When a model proposes a library entry, the Workflow management shall keep it as a draft until a user approves it, shown as a diff and tried on the test set.
- Rationale: refines REQ-BE-038
- Parent: REQ-BE-038
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-10: a proposed entry has status draft and cannot be run as trusted
- Verified by: TC-WFM-005
- Status: Verified
- History: –

### REQ-WFM-006 – Specification before trust
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep a workflow without specification and benchmark in draft status and refuse to promote it.
- Rationale: refines REQ-BE-039
- Parent: REQ-BE-039
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-10: promotion of a workflow lacking its specification or its benchmark is refused (exact)
- Verified by: TC-WFM-006
- Status: Verified
- History: v1 reworded, A-16 (owner 2026-10-27: the context graph and the baseline of the benchmark are checked on the shipped workflows by inspection, TC-MIA-009, TC-MIA-010; the gate of the library checks specification and benchmark, as IF-203 says)

### REQ-WFM-007 – Time from idea to promotion
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall record the time from the idea of a skill to its promotion.
- Rationale: refines REQ-BE-040
- Parent: REQ-BE-040
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-9: the record has two time stamps for each promoted skill
- Verified by: TC-WFM-007
- Status: Verified
- History: –

### REQ-WFM-008 – Context graphs
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep one context graph per workflow and one for the chat and give each step the view that fits its token budget.
- Rationale: refines REQ-BE-041
- Parent: REQ-BE-041
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-10: the view of a step stays within its budget in tokens (exact on the recorded lookup run)
- Verified by: TC-WFM-008
- Status: Verified
- History: –

### REQ-WFM-009 – Workflow schedule and estimate
- Level: low   Subject: TaskRuntime
- Text: When a workflow is about to run, the Workflow management shall compute its order, critical path and an estimate of time, calls and tokens from its graph and the measured costs, and refuse a run whose estimate exceeds its budget.
- Rationale: refines REQ-BE-042
- Parent: REQ-BE-042
- Priority: Should
- Verification method: Test, Measurement
- Acceptance criterion: AC-28: on the recorded lookup runs the estimate is within the factor set in Plan of the measured time
- Verified by: TC-WFM-009
- Status: Verified
- History: –

### REQ-WFM-010 – Character variant per workflow
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let a workflow name a character variant and send it to the frontend while the workflow runs.
- Rationale: refines REQ-BE-043
- Parent: REQ-BE-043
- Priority: Could
- Verification method: Test
- Acceptance criterion: AC-17: a run with a variant sends the variant name; a run without sends none
- Verified by: TC-WFM-010
- Status: Verified
- History: –

### REQ-WFM-011 – Code checks first
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow verify as a library entry whose model steps come after every code check that exists for the claim.
- Rationale: refines REQ-BE-046
- Parent: REQ-BE-046
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-2: in the run log the code checks precede the first model call of each claim
- Verified by: TC-WFM-011
- Status: Verified
- History: –

### REQ-WFM-012 – Unclear without evidence
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow verify so that a claim with a number and no evidence gets the verdict unclear without a model call.
- Rationale: refines REQ-BE-047
- Parent: REQ-BE-047
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-2: for 10 claims with a number and no evidence there are 0 model calls and the verdict is unclear (exact)
- Verified by: TC-WFM-012
- Status: Verified
- History: –

### REQ-WFM-013 – A failed check informs the judge
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow verify so that a failed code check reaches the judgement step as a contradiction found by code.
- Rationale: refines REQ-BE-048
- Parent: REQ-BE-048
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-2: the judge input contains the check line (exact); the verdict is the judge's
- Verified by: TC-WFM-013
- Status: Verified
- History: –

### REQ-WFM-014 – Judgement quality
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow verify so that on the holdout it passes fewer wrong claims than the single voice and loses no more true claims among those with evidence.
- Rationale: refines REQ-BE-049
- Parent: REQ-BE-049
- Priority: Must
- Verification method: Measurement
- Acceptance criterion: AC-2: decided with the rule of the agent-app workflow against the baseline
- Verified by: TC-WFM-014
- Status: Verified
- History: –

### REQ-WFM-015 – Stable verdicts
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflows verify and lookup so that a repeated run on the same input and the same sources gives the same verdicts and the same set of facts.
- Rationale: refines REQ-BE-050
- Parent: REQ-BE-050
- Priority: Must
- Verification method: Measurement
- Acceptance criterion: AC-2: stability limit 0.90 (lower bound of the 95 % interval, at least) on the dev suites (REQ-VER-005, REQ-VER-006)
- Verified by: TC-WFM-015
- Status: Verified
- History: –

### REQ-WFM-016 – Lookup with sources
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow lookup as a library entry that answers a factual question with the sources and verbatim quotes that back it, or with unknown when nothing backs an answer.
- Rationale: refines REQ-BE-051
- Parent: REQ-BE-051
- Priority: Must
- Verification method: Test, Measurement
- Acceptance criterion: AC-2: every answer of the lookup suite carries a source and a quote or the verdict unknown
- Verified by: TC-WFM-016
- Status: Verified
- History: –

### REQ-WFM-017 – Search command
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the search command as a library entry that lists the findings of the metasearch (title, address, short text) without composing or verifying an answer.
- Rationale: refines REQ-BE-052
- Parent: REQ-BE-052
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-23: /search returns the list and starts no pipeline
- Verified by: TC-WFM-017
- Status: Verified
- History: –

### REQ-WFM-018 – Review report
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow review (keywords, search per keyword with the question's core concept, snowballing from the found works, ordering, collection, screening, review of each work, report) as a library entry that produces a report with the keywords and the query of each search, a flow count (found, duplicates, dropped before screening, excluded at the abstract and at the full text with reasons, included), for each work its keywords, decision, grade and notes with verbatim anchors, and the open gaps (keywords without an included work).
- Rationale: refines REQ-BE-053
- Parent: REQ-BE-053
- Priority: Should
- Verification method: Measurement
- Acceptance criterion: AC-3: per tier source recall and precision against the baseline
- Verified by: TC-WFM-018
- Status: Verified
- History: A-18 reworded (narrow variant: a literature review in fixed stages, flow count as in PRISMA 2020; was: findings per sub-question, conflicts); A-342 search steps shared with G-V4.CTXQUALITY (D-1017; was: search per keyword), TC-WFM-018 to be re-verified

### REQ-WFM-019 – Review in stages, run mode and slices
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow review so that it works in stages, gives an intermediate report with a recommendation after the stage of the abstract screening and goes on to the full-text stage only when the requesting user agrees; in the mode run (default, REQ-WFM-034) it asks no question at a used-up limit but at a hard cap, where the user decides to continue, to summarize or to stop, in the mode slice (option `slice`) it also works in time slices, gives an intermediate report at the end of each slice and continues only when the user agrees.
- Rationale: refines REQ-BE-054
- Parent: REQ-BE-054
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-3: after the abstract screening the run waits for agreement in both modes; in slice mode it waits for agreement after the first slice (60 s); in run mode no question comes at a used-up limit below the cap (exact)
- Verified by: TC-WFM-019
- Status: Verified
- Quality: functional suitability measure: share of review runs that end with a named end reason (complete, user, stopped, or the cap that ended it); target: 100 %; context: the owner's local model, runs of minutes to hours
- History: A-18 reworded (checkpoint before the full-text stage); A-23 reworded (run mode, slice as option); A-27 reworded (the question at a hard cap)

### REQ-WFM-020 – Review stops by a code check
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflow review so that it ends when a code check finds every collected work decided and no approved keyword left to search, or a budget is used up.
- Rationale: refines REQ-BE-055
- Parent: REQ-BE-055
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-3: with a fake model that always says done, the run still continues until the code check holds
- Verified by: TC-WFM-020
- Status: Verified
- History: A-18 reworded (was: every sub-question answered)

### REQ-WFM-021 – Source records and cut-off
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflows lookup and review so that they record where a source comes from and how far it is trusted, keep the users' edits of that trust and honour a time cut-off strictly.
- Rationale: refines REQ-BE-056
- Parent: REQ-BE-056
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: 0 violations of the cut-off; retracted works are dropped and listed (exact)
- Verified by: TC-WFM-021
- Status: Verified
- History: –

### REQ-WFM-022 – Method transfer
- Level: low   Subject: TaskRuntime
- Text: Where method transfer is switched on, the Workflow management shall deliver the example workflow method_transfer as a library entry that offers few ranked candidate methods marked as hypotheses unless an executable test on a toy instance passed.
- Rationale: refines REQ-BE-057
- Parent: REQ-BE-057
- Priority: Could
- Verification method: Measurement
- Acceptance criterion: AC-26: the known method is in the top 3 on the retro-discovery cases
- Verified by: TC-WFM-022
- Status: Approved
- History: –

### REQ-WFM-023 – Confidence by code
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflows so that confidence figures are computed by tool calls of code from anchored evidence and the limits are reported with every result.
- Rationale: refines REQ-BE-066
- Parent: REQ-BE-066
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: each result shows its limits
- Verified by: TC-WFM-023
- Status: Verified
- History: v1 interpreted, A-17 (owner 2026-10-27): "limits" are what a reader must know about a result: the limits of the evidence (no source retrieved, sources not reachable, no reputable source, evidence cut, quotes removed) and the basis of its confidence figure; each is a {code, text} made by code. The number gate verify.number_gate@5 reports the ones it can see (evidence given with the claim, cut, number check not applicable or inconclusive, what stands behind the verdict); the source-related ones belong to lookup and the research pipelines

### REQ-WFM-024 – No invented source
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the example workflows so that no source appears in an answer that a tool did not retrieve.
- Rationale: refines REQ-BE-067
- Parent: REQ-BE-067
- Priority: Must
- Verification method: Measurement
- Acceptance criterion: AC-3: 0 invented references and 100 % of cited quotes found in their source
- Verified by: TC-WFM-024
- Status: Verified
- History: –

### REQ-WFM-025 – State only through the storage interface
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep and read workflows and context graphs only through the storage interface IF-102.
- Rationale: refines REQ-BE-074
- Parent: REQ-BE-074
- Priority: Must
- Verification method: Inspection, Test
- Acceptance criterion: AC-15: no database driver is imported outside the storage client
- Verified by: TC-WFM-025
- Status: Verified
- History: –

### REQ-WFM-026 – Workflow and graph API
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall list, read, save as a new version, show the history and diff of, and restore workflows and context graphs through IF-203, and refuse an invalid graph with the broken rule named.
- Rationale: refines REQ-BE-076
- Parent: REQ-BE-076
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-16: with the fake storage each of the six operations works; an invalid graph is refused with the rule named (exact)
- Verified by: TC-WFM-026
- Status: Verified
- Frozen: G-V4
- History: –

## Interface requirements

Owned by this node as provider (or, for an external provider, as the consumer that depends on it). The details are in `contracts/`; the mock and the contract suite are in `tests/helpers/mocks/` and `tests/acceptance/contract/`.

### IF-203 – Workflow library
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall provide the API and accounts, the Chat agent and the Workflow execution with the library interface IF-203 as specified in contracts/IF-203-workflow-library.md (list, read, save as a new version, history, diff, restore, the lifecycle status, and the estimate of a run).
- Rationale: interface between sibling nodes, decided by N-0 (decomposition.yaml)
- Parent: REQ-BE-035, REQ-BE-076
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-10, AC-16, AC-28: the contract suite test_if_203_workflow_library.py passes against the mock (stage 1) and the Workflow management (stage 2)
- Verified by: TC-IF-203-01..04
- Frozen: G-V4
- Status: Verified
- History: v0, amendment 5/7 (2026-10-25); frozen by G-V4 (D-393, 2026-11-20) after G-V2 closed

### REQ-WFM-027 – Keyword extension with approval
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall, in the example workflow review, count by code the terms that occur in the screened works and are not in the keyword set, propose every term that occurs in at least N works (N = 3, to be optimised) and extend the search with it only after the requesting user approves.
- Rationale: refines REQ-BE-053; the search follows the vocabulary of the field and not only the words of the question
- Parent: REQ-BE-053
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-3: a term below N works is never proposed; a proposed term is searched only after approval; without approval the keyword set is unchanged (exact)
- Verified by: TC-WFM-027
- Status: Draft
- History: A-18 new

### REQ-WFM-028 – Staged screening with decision and grade
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall, in the example workflow review, screen each work in two stages, the abstract against the research question and the written inclusion and exclusion criteria, then each section of the open full text and its fit with the conclusion, so that each stage gives two independent judgements, the relevance of the work to the research question as a grade 0 to 3 and the eligibility as include, maybe or exclude with a reason code of a criterion, each with a short statement and a verbatim quote, code combines the stage grades by a fixed rule, no rule derives the eligibility from the grade, and a work without open full text keeps its abstract judgements marked as abstract only.
- Rationale: refines REQ-BE-053; screening with criteria and reasons is the practice of systematic reviews (PRISMA 2020), the four-point graded relevance scale is the one of information retrieval evaluation (Järvelin and Kekäläinen 2002); the two judgements have different purposes (a historic work can be highly relevant and still be excluded as outdated)
- Parent: REQ-BE-053
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-3: every statement quotes its source (checked by code); the combined grade follows the rule on scripted stage results; a grade 3 work can be excluded and a grade 0 work cannot be included by the grade alone; a work without full text is marked abstract only (exact)
- Verified by: TC-WFM-028
- Status: Draft
- History: A-18 new

### REQ-WFM-029 – Skill id is the command
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall give every skill one unique id that is at the same time the name of its command in the chat, the name of its skill file and the id of its library entry, shall refuse a second skill with an id that is already in use, and shall build the list of commands from the library and not from a list in the code.
- Rationale: refines REQ-BE-033; with many skills (lookup, search, review, ...) a command that is not the id of a skill is a second name to keep in step (owner 2026-10-29)
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: the list of commands shows each skill under its id; a second skill with the same id is refused with the id named; a new skill file appears in the list without a change of code (exact)
- Verified by: TC-WFM-029
- Status: Draft
- History: A-23 new

### REQ-WFM-030 – Options of a skill
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let every skill declare its options (name, type, default, a short text), accept them in the chat as `/<id> options <name>[=<value>] ... -- <argument>`, list them with their defaults for `/<id> options` alone, apply the defaults of the configuration key `skill_options` for the skills named there, and refuse an unknown option or a value of the wrong type with the options of the skill named.
- Rationale: refines REQ-BE-033; options belong to the skill, not to the chat (owner 2026-10-29: `/review options slice`, the same pattern for every later skill)
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: `/review options slice -- q` runs with slice and the argument q; `/review options` lists the options and defaults; an unknown option is refused and nothing runs; a configured default applies and is overridden by the call (exact)
- Verified by: TC-WFM-030
- Status: Draft
- History: A-23 new

### REQ-WFM-031 – Task monitor
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let every task report its state while it runs, the phase, budget figures (used and limit) for time, tokens, model calls, API requests and the budgets of its own, and counts of its own, and shall send them to the Skill run view in the event task_status at most twice per second, and once more with the final figures when the task has ended.
- Rationale: refines REQ-BE-033; a long task shows numbers and not only a sign of life (owner 2026-10-29); the Skill run view renders any budget and count the task reports, so every later task has the same monitor; no card in the chat (A-131)
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: a task that reports sends exactly the figures it reported; two reports within half a second give one event; the final figures are sent once more with done true; a task that reports nothing sends the time only (exact); the display is checked at REQ-CLV-032
- Verified by: TC-WFM-031
- Status: Verified
- Quality: performance efficiency measure: status updates of one task per second; target: at most 2; context: a task that reports after every step, for example one screening step per work
- History: A-23 new; A-131 (proposed 2026-11-08): the place of status is the Skill run view, not a card in the chat

### REQ-WFM-032 – Figures of the review
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall report for the example workflow review at least the sources on the list, the sources processed and the sources still to process, the sources included, maybe and excluded, the sources dropped before the screening, and the limits for time, tokens, model calls, API requests, sources screened and sources read with what is used of each.
- Rationale: refines REQ-BE-053; the figures of the owner's hand review 2026-10-29
- Parent: REQ-BE-054
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: on a scripted run after every step on the list = processed + still to process; included + maybe + excluded = processed; every limit shows used and limit (exact)
- Verified by: TC-WFM-032
- Status: Draft
- Relaxed: TD-03
- Target: the tokens used are the counts reported by the model server, not an estimate
- History: A-23 new

### REQ-WFM-033 – Pause and resume
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let the requesting user pause a running task and resume it, a paused task shall not start a new step and shall not use time of its budget, and stop shall end a paused task.
- Rationale: refines REQ-BE-033; a run without questions must still be controllable (owner 2026-10-29)
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: after pause no step starts and the used time stays constant for 5 s; after resume the task goes on from the same step; stop ends a paused task with the report as it stands (exact)
- Verified by: TC-WFM-033
- Status: Draft
- Quality: reliability measure: seconds of the time budget used while a task is paused; target: 0, and stop ends a paused task every time; context: a long run that the owner pauses and resumes
- History: A-23 new

### REQ-WFM-034 – Run mode, hard caps and slicing
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run a task with a budget in the mode run by default, without a question at a used-up limit and bounded by hard caps, a time cap of 30 minutes of work time (the time of a pause and the time the user needs to answer a question do not count; configurable) and, for each count, the limit times a configurable factor (default 10); at a hard cap it shall ask the user whether to continue for another cap, to summarize what has been read, or to stop with the result as it stands, and a missing answer summarizes; in the mode slice, set by the option `slice` or by the class of the model, it works with the limits as slices and a question at each of them.
- Rationale: refines REQ-BE-054; local models cost no money, so asking at every limit is tedious; paid models need the slices (owner 2026-10-29)
- Parent: REQ-BE-054
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: in run mode no question is asked below the cap; the time cap is 1800 s of work time and a waiting for the user does not use any of it; at the cap the question names the cap and the three answers; continue adds one more cap, summarize ends the search and writes the summary of what is read, stop gives the report without a summary, no answer summarizes; in slice mode the question comes at each limit as before (exact)
- Verified by: TC-WFM-034
- Status: Draft
- History: A-23 new; A-27 reworded (time cap 30 minutes of work time, question at the cap; owner's hand test 2026-10-29)

### REQ-WFM-035 – Class of the model
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep for each model whether it is local or paid, ask the user once whether a model is paid when the model has not been used before and is not clearly local, never ask again for a model that is known, change the class only on the user's command `/model paid <name>` or `/model local <name>`, and give a warning at the start of a task with a paid model and use the mode slice by default for it.
- Rationale: refines REQ-BE-054; commercial models must not run without slices unawares (owner 2026-10-29)
- Parent: REQ-BE-054
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: a new model is asked once, the second use is not asked; a paid model gives the warning and slice; `/model local <name>` changes the stored class; the asking and the change are shown in the chat (exact)
- Verified by: TC-WFM-035
- Status: Draft
- Quality: flexibility measure: questions about the class of one model; target: 1 for each model, ever (a known model is never asked again); context: switching between local models and an occasional paid one
- History: A-23 new

### REQ-WFM-036 – Summary at the end of the chat
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall, when a task has ended, publish one summary of its result, worded by the digest step that is asked to keep it to at most 1200 characters, as a new message at the end of the chat with a link to the run in the Skill run view, and, when the task fails, a message that says what failed with the same link.
- Rationale: refines REQ-BE-033; the end of the chat holds a short spoken summary and a link, the full result lies in the Skill run view (owner 2026-11-07, A-131); the summary is worded by the digest step of G-V3.CHAT
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: on a scripted review with two questions the summary message has a later position in the history than the last question and its answer and contains the link to the run; a task that fails leaves a message that contains the reason and the link (exact); the wording is checked in G-V3.CHAT
- Verified by: TC-WFM-036
- Status: Verified
- History: A-23 new; A-27 reworded (a failure is a visible result); A-131 (proposed 2026-11-08): the full result leaves the chat, a short summary with a link takes its place; A-152 (proposed 2026-11-15, owner by questionnaire): the 1200 characters are a request in the prompt of the step, not a cut (REQ-CHA-052, 063)

### REQ-WFM-037 – Files in a volume
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let a task store generated files in a dedicated volume (a folder that the configuration can move to another volume, by default on the disk of MIA) with a limit for one file and a limit for the whole volume from the configuration, refuse and say so when a limit would be crossed, never delete a file by itself, list the files of the volume for every signed-in user with a download, and add the files of a task to its result as download links.
- Rationale: refines REQ-BE-033; generated files (report, later more) need a place that is not a button on one message (owner 2026-10-29: a files area, deleted by the user in the volume)
- Parent: REQ-BE-033
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-23: a stored file is listed with name, size, time and task and is downloaded byte for byte; the result of the task ends with a link for each file it stored; a name with a path or a type that is not allowed is refused; a file over the limit is not written and the task says so; a file deleted in the volume is gone from the list (exact)
- Verified by: TC-WFM-037
- Status: Draft
- Quality: security measure: files outside the files volume that a task can write or read through the interface; target: 0 (a name with a path or a type that is not allowed is refused); context: the files list for the trusted users
- History: A-23 new; A-27 reworded (links in the result; owner's hand test 2026-10-29)

### REQ-WFM-038 – Report as a record
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store the finished report of the example workflow review as a record in the database through the storage interface IF-102 with the question, the skill id and version, the account, the model pin and the structured report (flow figures, works with decisions, grades and notes, keywords, limits and the end reason), and shall render the files of the report (markdown and LaTeX, English headings) from this record and name them in the run record of REQ-WFM-130.
- Rationale: refines REQ-BE-053; a record can be used for further reference and for benchmarks, the files are a view of it (owner 2026-10-29)
- Parent: REQ-BE-053
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-3: the record read back has the same figures and works as the report; the markdown and the LaTeX file made from it contain every work with its decision; the LaTeX special characters are escaped (exact)
- Verified by: TC-WFM-038
- Status: Verified
- History: A-23 new; A-131 (proposed 2026-11-08): the files of the report are the targets of the links in the Skill run view, one run record for every skill is REQ-WFM-130

### REQ-WFM-039 – Skills are self-contained extensions
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall load each skill that runs as a task from a folder of its own (a manifest with the id, the text, the options, the phases worth telling and what the task needs from the core, the skill files and the code of the skill), so that a new skill needs no change of the chat service, the web application or the page, except a skill that adds an output view of its own, which belongs to the core.
- Rationale: refines REQ-BE-033; lookup and review are the models (owner 2026-10-29: skills are extensions, only a substantial addition such as a new output window goes into the core)
- Parent: REQ-BE-033
- Priority: Should
- Verification method: Test, Inspection
- Acceptance criterion: AC-23: a folder added to the extensions folder appears in the list of commands, its options are parsed and its task runs; no file of the core names the id of a skill (inspection, exact)
- Verified by: TC-WFM-039
- Status: Verified
- Quality: maintainability measure: files of the core that name the id of a skill in code; target: 0; context: adding a skill
- Relaxed: TD-04
- Target: the code of a skill lies in its folder; what several skills share is a library of the core with its own name
- History: A-24 new; A-131 (proposed 2026-11-08): the manifest also declares the phases worth telling; a skill without phases declares none

## Iteration 2 (goal G-V2, skill rework: foundation)

## Groups
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | SK | Skill record: the skill as one versioned record (FR-36) | REQ-WFM-040, REQ-WFM-041, REQ-WFM-042 |
| 2 | GM | Graph model: data, transform and master nodes and their rules (FR-37) | REQ-WFM-043, REQ-WFM-044, REQ-WFM-045, REQ-WFM-046, REQ-WFM-047, REQ-WFM-048, REQ-WFM-049 |
| 3 | TB | Toolbox and trust: transforms by ID, status, import and export (FR-38) | REQ-WFM-050, REQ-WFM-051, REQ-WFM-052, REQ-WFM-053, REQ-WFM-054, REQ-WFM-055, REQ-WFM-056, REQ-WFM-067, REQ-WFM-090, REQ-WFM-091, REQ-WFM-092, REQ-WFM-093, REQ-WFM-094, REQ-WFM-095 |
| 4 | CV | Conversion: moving today's skills onto the records, one by one (FR-45) | REQ-WFM-057, REQ-WFM-058, REQ-WFM-059, REQ-WFM-060, REQ-WFM-068, REQ-WFM-069, REQ-WFM-070, REQ-WFM-110, REQ-WFM-111, REQ-WFM-112, REQ-WFM-113, REQ-WFM-114, REQ-WFM-115 |
| 5 | SN | Snapshots: the skill set kept and restored (FR-47) | REQ-WFM-061, REQ-WFM-062, REQ-WFM-063, REQ-WFM-064, REQ-WFM-065, REQ-WFM-066 |

### REQ-WFM-040 – Skill record
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store each skill as one versioned record of an ID, a command, a workflow graph ID and a context graph ID.
- Rationale: refines FR-36
- Parent: FR-36
- Group: SK
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a skill record is stored, read back and equal to the stored one (exact); an edit is a new version
- Verified by: TC-WFM-040
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-041 – Skill taken from its record
- Level: low   Subject: TaskRuntime
- Text: While a skill has a skill record, the Workflow management shall take its command, workflow graph and context graph from that record and not from its skill file, extension manifest or pipeline reference.
- Rationale: refines FR-36; the old form is replaced one skill at a time (FR-45)
- Parent: FR-36
- Group: SK
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: with the old skill file of a converted skill removed, the skill is listed and runs unchanged (exact)
- Verified by: TC-WFM-041
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-042 – Command used once
- Level: low   Subject: TaskRuntime
- Text: If a skill record names a command that a skill with another ID already uses, then the Workflow management shall refuse the record and name that skill.
- Rationale: refines FR-36; two skills with one command would make the chat command ambiguous (REQ-WFM-029); a new version of the same skill ID may keep its command. Suggestion of the agent, not in the HLS text; the owner decided at review (2026-11-07): Must, as in OC-2 of G-V2.MODEL.
- Parent: FR-36
- Group: SK
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a second record with the command of the first is refused with the first skill's ID (exact); a new version of the same skill keeps its command and is accepted (exact)
- Verified by: TC-WFM-042
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-043 – Three node types
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall accept a workflow graph only if every node is a data node, a transform node or a master node.
- Rationale: refines FR-37
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a graph with a node of another type is refused naming the node (exact)
- Verified by: TC-WFM-043
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-044 – Graph description
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep with each workflow graph an ID, the ID of its context graph, the ID of its testbench and a description.
- Rationale: refines FR-37; the testbench ID may be empty until the testbench exists (FR-44, a later goal)
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: the four fields are read back as stored; an empty testbench ID is accepted
- Verified by: TC-WFM-044
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-045 – Data and transform alternate
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall refuse a workflow graph that has an edge between two data nodes or between two nodes that are not data nodes.
- Rationale: refines FR-37; the owner's note: between all nodes there is a transform, a nil transform if need be; this is rules R2 and R3 of FR-7 with the new node types
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: an edge data-data and an edge transform-master are refused naming the edge (exact)
- Verified by: TC-WFM-045
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-046 – One writer per data node
- Level: low   Subject: TaskRuntime
- Text: If a data node is written by more than one transform or master node, then the Workflow management shall refuse the workflow graph and name the data node.
- Rationale: refines FR-37; several transforms may read a data node
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: two writers of one data node are refused with its ID; two readers are accepted (exact)
- Verified by: TC-WFM-046
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-047 – No cycle
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall refuse a workflow graph that has a cycle and name the cycle.
- Rationale: refines FR-37 and REQ-WFM-003; the rule stays as in FR-7
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a graph with a cycle is refused with the cycle as ids, first id repeated at the end (exact); every accepted graph has a topological order (property test)
- Verified by: TC-WFM-047
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-048 – Master node stops
- Level: low   Subject: TaskRuntime
- Text: If a master node has neither a maximum number of repetitions nor a maximum time, then the Workflow management shall refuse the workflow graph and name the node.
- Rationale: refines FR-37; rule R4 of FR-7 for master nodes (R4 says 'cycles'; a repetition of the master node itself, not a cycle of the graph, which REQ-WFM-047 refuses)
- Parent: FR-37
- Group: GM
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-31: a master node without a stopping criterion is refused; with a maximum of 1 repetition it is accepted (exact)
- Verified by: TC-WFM-048
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-049 – Parameters of a data node
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall let each data node hold its parameters, such as a folder to store into, in a field apart from its value.
- Rationale: refines FR-37; the owner's note: output nodes can hold parameters like a folder, so there should be a dedicated field Suggestion of the agent, not in the HLS text; the owner decides at review.
- Parent: FR-37
- Group: GM
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-31: a data node with parameters is stored and read back with the parameters apart from the value (exact)
- Verified by: TC-WFM-049
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-050 – Transforms by ID
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall keep every transform in a toolbox under an ID that is unique in the toolbox.
- Rationale: refines FR-38
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: a second transform with an existing ID and a version that is not higher is refused (exact); a higher version is REQ-WFM-092
- Verified by: TC-WFM-050
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-051 – Trust status of a transform
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall give every transform in the toolbox the trust status untrusted or trusted.
- Rationale: refines FR-38; trust is about security (may it run at all); performance is the separate lifecycle of REQ-WFM-067 (owner 2026-11-07)
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: a transform has one of the two trust statuses; any other value is refused (exact)
- Verified by: TC-WFM-051
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-052 – Imported means untrusted
- Level: low   Subject: TaskRuntime
- Text: When a transform is imported from outside MIA, the Workflow management shall store it with the status untrusted.
- Rationale: refines FR-38; SC-09
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: a transform imported with the field status set to trusted is stored untrusted (exact)
- Verified by: TC-WFM-052
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-053 – Import runs no code
- Level: low   Subject: TaskRuntime
- Text: When a transform is imported, the Workflow management shall not run any code of the transform.
- Rationale: refines FR-38; TB-exchange
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: the marker side effect in the imported transform does not happen on import (exact)
- Verified by: TC-WFM-053
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-054 – Only the owner trusts
- Level: low   Subject: TaskRuntime
- Text: If an account other than the owner asks to set the status of a transform to trusted, then the Workflow management shall refuse the change.
- Rationale: refines FR-38; exception to CON-6 (A-89, owner 2026-11-05): everyone edits data nodes and graphs, only the owner marks a transform trusted
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: the owner's account sets trusted, any other account is refused and the status stays; any account sets trusted back to untrusted (exact)
- Verified by: TC-WFM-054
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-055 – Exchange form
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall export a transform as one JSON file that holds its ID, version, input and output schemas and its code as text, and import the same file.
- Rationale: refines FR-38 ('a form that can be stored and exchanged outside MIA'); the file format is the agent's proposal, the sandbox for the code text is TD-24 Suggestion of the agent, not in the HLS text; the owner decides at review.
- Parent: FR-38
- Group: TB
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-32: export then import into an empty toolbox gives a transform with the same ID, version and schemas (exact)
- Verified by: TC-WFM-055
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-056 – Shipped transforms
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall seed the toolbox with the transforms that MIA ships, each with the status trusted and marked as shipped.
- Rationale: refines FR-38 and FR-45; the nodes of `library/nodes` are MIA's own code and the converted skills need them to run Suggestion of the agent, not in the HLS text; the owner decides at review.
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: after a first start every shipped node is in the toolbox once, as trusted and marked shipped, with its highest version that is not retired (exact)
- Verified by: TC-WFM-056
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-090 – The reason is shown
- Level: low   Subject: TaskRuntime
- Text: When someone looks up an untrusted transform, the Workflow management shall show the reason it is untrusted.
- Rationale: refines FR-38; OC-1 of G-V2.TOOLBOX ('shown as untrusted, with the reason')
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32a: the look-up of an imported transform names that it came from outside MIA and has not been reviewed (exact)
- Verified by: TC-WFM-090
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08

### REQ-WFM-091 – Baseline of a retired untrusted transform
- Level: low   Subject: TaskRuntime
- Text: Where the owner allowed it when retiring an untrusted transform, the Workflow management shall run it as the baseline of a check, until the transform leaves retirement or a newer version replaces its code.
- Rationale: refines FR-38 and REQ-WFM-068 (owner 2026-11-08: a retired transform may be a baseline, an untrusted one only by the owner's allowance, so that OC-1 stays true)
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32c: a retired untrusted transform with the allowance runs when a check names it; without the allowance it is refused as baseline; in no case does it run in a graph; an allowance given with another lifecycle than retired is refused, and leaving retirement or a replace by a higher version takes the allowance back (exact)
- Verified by: TC-WFM-091
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08; changed by D-229 (Verify finding F1/F2, owner 2026-11-12)

### REQ-WFM-092 – A newer version replaces the code
- Level: low   Subject: TaskRuntime
- Text: When a transform arrives with the ID of an entry and a higher version, the Workflow management shall replace the code of the entry, keep its trust status and lifecycle, and clear the owner's baseline allowance of REQ-WFM-091.
- Rationale: refines FR-38 (owner 2026-11-08: one entry per ID, the latest version; trust carries over); risk: new code runs without a new decision, therefore REQ-WFM-093
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32b: after version 2 replaces a trusted version 1, the entry is version 2, still trusted, and runs the new code, and an allowance of the old version is cleared (exact)
- Verified by: TC-WFM-092
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08; changed by D-229 (Verify finding F1/F2, owner 2026-11-12)

### REQ-WFM-093 – A replaced trusted transform leaves a trace
- Level: low   Subject: TaskRuntime
- Text: When the code of a trusted transform is replaced by a newer version, the Workflow management shall record an event with the ID, the old and the new version and the author in the run log of the agent, or hand it to the event receiver that the set-up of the services gives instead.
- Rationale: refines FR-38; the owner can see afterwards that trusted transforms changed (owner 2026-11-08); the record's place is named, and nobody is told of it (owner 2026-12-22)
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32b: one event per replace of a trusted transform with the four fields; none when the replaced transform is untrusted; where the set-up gives no event receiver of its own, the event is one line of kind `transform_replaced` with `id`, `old_version`, `new_version`, `author` and `created` (the time) in the run files of the agent's run log (exact)
- Verified by: TC-WFM-093
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08; A-369 2026-12-22, text, rationale and acceptance criterion: where the event is recorded (drafted by the agent; in force when the owner installs A-369)

### REQ-WFM-094 – A shipped transform is not exported
- Level: low   Subject: TaskRuntime
- Text: If an export is asked for a shipped transform, then the Workflow management shall refuse it.
- Rationale: refines FR-38 and REQ-WFM-055 (owner 2026-11-08: shipped nodes are in the toolbox, flagged shipped; they are modules of MIA and have no code text)
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: the export of a shipped transform is refused and says why; an imported transform exports (exact)
- Verified by: TC-WFM-094
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08

### REQ-WFM-095 – Only the owner allows a baseline
- Level: low   Subject: TaskRuntime
- Text: If an account other than the owner asks to allow an untrusted retired transform as a baseline, then the Workflow management shall refuse the allowance.
- Rationale: refines FR-38 and REQ-WFM-054; the allowance is a second owner-only act (owner 2026-11-08)
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32c: the owner's account sets the allowance, any other account is refused and the allowance stays unset (exact)
- Verified by: TC-WFM-095
- Status: Draft
- History: G-V2.TOOLBOX Plan step 3 (2026-11-08), new, from the toolbox prototype and the owner's answers of 2026-11-08

### REQ-WFM-057 – Old runner until proven
- Level: low   Subject: TaskRuntime
- Text: While the converted version of a skill has not passed its equivalence check, the Workflow management shall run the skill from its old skill file and pipeline.
- Rationale: refines FR-45 and AC-34: a skill with a failing run stays on the old runner
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: a skill marked unconverted runs on the old runner; its converted version is not used (exact)
- Verified by: TC-WFM-057
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new

### REQ-WFM-058 – Same model calls
- Level: low   Subject: TaskRuntime
- Text: When a converted skill runs on scripted model replies, the Workflow management shall make the same model calls as the old runner, in the same order with the same prompts and options.
- Rationale: refines FR-45; a deterministic first check before the eval run, so a changed prompt or step order is caught without a model. Suggestion of the agent, not in the HLS text; the owner decides at review.
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: per skill, the list of model calls of the old and the converted run on scripted replies is equal (exact, a diff is shown)
- Verified by: TC-WFM-058
- Status: Draft
- Relaxed: TD-90
- Target: a scripted proxy in front of Ollama so that the real half of the IF-103 contract suite runs (see TD-90); TD-86 and TD-89 are carried by REQ-WFM-060 and REQ-WFM-059
- History: G-V2 Plan step 1 (2026-11-07), new; Commit G-V2 (2026-11-20): Relaxed TD-90 (D-357)

### REQ-WFM-059 – Same outcomes on the suite
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall mark the converted version of a skill as accepted only if the criterion of that skill's equivalence requirement passed on the dev split with the pin MP-light.
- Rationale: refines FR-45 and AC-34; the numbers sit in the per-skill requirements REQ-WFM-110 to 115 (split per skill on the owner's decision of 2026-11-07, because one criterion line holds one suite); starting values by educated guess (owner 2026-11-07), configuration (REQ-WFM-069), a run uses one fixed version of them
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: on scripted run files, a skill whose criterion passes is accepted; a skill whose criterion fails or is not decided stays unconverted (exact)
- Verified by: TC-WFM-059
- Status: Draft
- Relaxed: TD-89
- Target: the check and the skill name the same research.escalate version (see TD-89)
- History: G-V2 Plan step 1 (2026-11-07), new; Plan step 3 (2026-11-07): the Eval criterion line did not parse (agent_check A2), so the criteria moved to REQ-WFM-110 to 114 and the text became the acceptance rule (owner: split per skill); approved text of the review of 2026-11-07 superseded, back to review; Commit G-V2 (2026-11-20): Relaxed TD-89 (D-356)

### REQ-WFM-060 – Record of the check
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall record for each skill file of the skills folder and of the core's skills folder its form (old or converted) and either the suite, run, pins and verdict of its equivalence check or the reason it has none.
- Rationale: refines FR-45 ('or stays on the old runner for a named reason', exit criterion of G-V2). Suggestion of the agent, not in the HLS text; the owner decides at review. A-307 (D-945 (3)): the rule covers any skill in the folder, not a counted list; a new skill needs no change of the requirement or of its check, only its own record or reason
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: the record of every skill file in `skills/` and in the core's skills folder, however many there are, names the form it runs on (`old` or `converted`) and either a verdict with suite, run and pins or a reason; a skill with neither is named by the check; a reason that names the user interface also says that it is revisited in another goal (exact, on a script; a person reads the reasons)
- Verified by: TC-WFM-060
- Status: Approved
- Relaxed: TD-86
- Target: converted runs read the live toolbox store of the app, trust and lifecycle included (see TD-86)
- History: G-V2 Plan step 1 (2026-11-07), new; Commit G-V2 (2026-11-20): Relaxed TD-86 (D-355); A-307 (D-945 (3), 2026-12-01): text and acceptance criterion made general (no count of 15, no list of six and nine), approved again by the owner 2026-12-02 (D-945); Approved confirmed in Emacs on 2026-12-01

### REQ-WFM-061 – Take a snapshot
- Level: low   Subject: TaskRuntime
- Text: When the owner asks for a snapshot with a name, the Workflow management shall store the skills, workflow graphs, context graphs, transforms with trust status and lifecycle, and their model pins.
- Rationale: refines FR-47; debate definitions are added when they exist (goal D)
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: a snapshot holds every item named, each with its version, trust status and lifecycle (exact)
- Verified by: TC-WFM-061
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; 2026-11-17 (owner): status Approved as in review-log, text unchanged

### REQ-WFM-062 – List snapshots
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall list the snapshots with name, time and author.
- Rationale: refines FR-47
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: two snapshots are listed with the three fields (exact)
- Verified by: TC-WFM-062
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; Plan step 3 (2026-11-07): Should raised to Must (owner: a restore asks for a name, and the snapshots of REQ-WFM-063 would be invisible without a list); 2026-11-17 (owner): status Approved as in review-log, text unchanged

### REQ-WFM-063 – Restore keeps the former state
- Level: low   Subject: TaskRuntime
- Text: When the owner restores a snapshot, the Workflow management shall first store the current state as a snapshot of its own.
- Rationale: refines FR-47; Q-5 reliability
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: after a restore of snapshot "a" a new snapshot named "before restore of a" with the state before it and the owner as author exists and can be restored (exact)
- Verified by: TC-WFM-063
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; Plan step 3 (2026-11-07): name and author of the automatic snapshot added to the criterion (owner); text unchanged; 2026-11-17 (owner): status Approved as in review-log, text unchanged

### REQ-WFM-064 – Restore gives version and statuses
- Level: low   Subject: TaskRuntime
- Text: When the owner restores a snapshot, the Workflow management shall give every item in the snapshot the version, trust status and lifecycle it had in the snapshot.
- Rationale: refines FR-47; the item's current version is moved with `set_current_version` (IF-203 v2, A-121, D-241), no version is created or deleted
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: a skill, a workflow graph, a context graph and a transform status are changed, then restored, and equal the stored ones; a transform untrusted in the snapshot is untrusted (exact)
- Verified by: TC-WFM-064
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; 2026-11-17 (owner): status Approved as in review-log, rationale names `set_current_version`, text unchanged

### REQ-WFM-065 – Restore deletes nothing
- Level: low   Subject: TaskRuntime
- Text: When the owner restores a snapshot, the Workflow management shall delete no version of any item.
- Rationale: refines FR-47 and FR-40
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: the list of versions before the restore is a prefix of the list after it (exact)
- Verified by: TC-WFM-065
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; 2026-11-17 (owner): status Approved as in review-log, text unchanged

### REQ-WFM-066 – Snapshots only by the owner
- Level: low   Subject: TaskRuntime
- Text: If an account other than the owner account, the account that creates accounts, asks to take or restore a snapshot, then the Workflow management shall refuse the request.
- Rationale: refines FR-47 ('let the owner'); consistent with owner-only editing of skills (interview 11). Suggestion of the agent, not in the HLS text; the owner decides at review.
- Parent: FR-47
- Group: SN
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-40: a non-owner account is refused for both, the state stays (exact)
- Verified by: TC-WFM-066
- Status: Verified
- History: G-V2 Plan step 1 (2026-11-07), new; Plan step 3 (2026-11-07): "owner" defined in the text as the account that creates accounts (owner, D-260 B; TC-MIA-014); 2026-11-17 (owner): status Approved as in review-log, text unchanged

### REQ-WFM-067 – Lifecycle of a transform
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall give every transform in the toolbox the lifecycle draft, tested or retired, apart from its trust status.
- Rationale: refines FR-38 (owner 2026-11-07: trusted/untrusted is about security, tested/retired about performance); a change to tested names the evidence (a check or run) that justifies it; the automatic gate by a testbench is FR-44 in goal D, until then the owner sets it
- Parent: FR-38
- Group: TB
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-32: a transform has one lifecycle value and one trust status independently of each other; any other lifecycle value is refused; a change to tested without a named evidence is refused (exact)
- Verified by: TC-WFM-067
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new, owner answer of 2026-11-07

### REQ-WFM-068 – A retired item stays usable as baseline
- Level: low   Subject: TaskRuntime
- Text: While a transform or a skill is retired, the Workflow management shall keep it runnable by a check as a baseline.
- Rationale: refines FR-38 and FR-45 (owner 2026-11-07: a retired skill may serve as baseline, for example the old form of a converted skill)
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: a retired trusted transform runs when a check names it (exact); an untrusted one only under REQ-WFM-091
- Verified by: TC-WFM-068
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new, owner answer of 2026-11-07

### REQ-WFM-069 – Settings of the equivalence check are configuration
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall read the margin, repeats and rule of the equivalence check from a versioned configuration record with defaults, and record the version used with every result.
- Rationale: refines FR-45 (owner 2026-11-07: start with educated guesses, adjustable and continuously improved by running and re-evaluating); M19 stays: a run uses one fixed version, a change is a new version that applies to later runs only and is never applied to a result already seen
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: a change of the margin creates settings version n+1, a new result names n+1 and an earlier result still names n (exact)
- Verified by: TC-WFM-069
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new, owner answer of 2026-11-07

### REQ-WFM-070 – A retired item is not offered
- Level: low   Subject: TaskRuntime
- Text: While a transform or a skill is retired, the Workflow management shall not offer it for a new graph or a new run.
- Rationale: refines FR-38 and FR-45; keeps the baseline from being used by accident
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: a retired transform is absent from the list for a new graph and a retired skill from the command list (exact)
- Verified by: TC-WFM-070
- Status: Draft
- History: G-V2 Plan step 1 (2026-11-07), new, owner answer of 2026-11-07

### REQ-WFM-110 – Same outcomes: research
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill research from its stored graph so that it behaves as expected in at least 85 % of the dev cases of EV-research.
- Rationale: refines FR-45 and AC-34; v0.1.0 baseline 0.95 (run research__escalate__20261115-173301, 20 cases, 3 repeats, 57 of 60) minus the margin 0.10, a starting guess under D-187 (REQ-WFM-069); the secondary suite EV-research_compound is run and reported, not decided
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: AC-34: the share of right cases of the skill run from its stored graph on the dev split of EV-research is at least 0.85 (3 repeats folded by majority, MP-light), decided by the rule, not by eye
- Eval criterion: suite=EV-research; select=; metric=right; min=0.85; n=20; repeats=3; pin=MP-light; rule=threshold; alpha=0.05; false_alarm=0.0003; split=dev
- Verified by: TC-WFM-110, EV-research
- Status: Approved
- Relaxed: TD-88
- Target: holdout suites for the five skills, decided once in a Verify (see TD-88)
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); A-122 (2026-11-15): floor 0.82 to 0.85 on the recorded baseline (0.95), owner approved, back in review; Commit G-V2 (2026-11-20): Relaxed TD-88 (D-355); G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-111 – Same outcomes: plan_question
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill plan_question from its stored graph so that it behaves as expected in at least 54 % of the dev cases of EV-plans.
- Rationale: refines FR-45 and AC-34; v0.1.0 baseline 0.64 (research-planners.md, 36 plans, 3 repeats, plan.free@1) minus the margin 0.10, a starting guess under D-187 (REQ-WFM-069); the baseline is low on purpose: the skill runs plan.free@1 today, the checked planner is a later change
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: AC-34: the share of right cases of the skill run from its stored graph on the dev split of EV-plans is at least 0.54 (3 repeats folded by majority, MP-light), decided by the rule, not by eye
- Eval criterion: suite=EV-plans; select=; metric=right; min=0.54; n=36; repeats=3; pin=MP-light; rule=threshold; alpha=0.05; false_alarm=0.0122; split=dev
- Verified by: TC-WFM-111, EV-plans
- Status: Approved
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-112 – Same outcomes: verify_claim
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill verify_claim from its stored graph so that it behaves as expected in at least 83 % of the dev cases of EV-verdicts.
- Rationale: refines FR-45 and AC-34; v0.1.0 baseline 0.93 (verdicts-single.md, 50 claims, 1 run, verify.single@1) minus the margin 0.10, a starting guess under D-187 (REQ-WFM-069); the baseline had one repeat and was re-recorded at 3 repeats (A-122); the suites EV-verdicts_injection and EV-verdicts_wikidata are run and reported, not decided
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: AC-34: the share of right cases of the skill run from its stored graph on the dev split of EV-verdicts is at least 0.83 (3 repeats folded by majority, MP-light), decided by the rule, not by eye
- Eval criterion: suite=EV-verdicts; select=; metric=right; min=0.83; n=50; repeats=3; pin=MP-light; rule=threshold; alpha=0.05; false_alarm=0.0001; split=dev
- Verified by: TC-WFM-112, EV-verdicts
- Status: Approved
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved confirmed in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-113 – Same outcomes: verify_computable
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill verify_computable from its stored graph so that it behaves as expected in at least 87 % of the dev cases of EV-computable.
- Rationale: refines FR-45 and AC-34; v0.1.0 baseline 0.974 (run computable__computable2__20261115-173501, 39 cases, 3 repeats, 114 of 117) minus the margin 0.10, a starting guess under D-187 (REQ-WFM-069)
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: AC-34: the share of right cases of the skill run from its stored graph on the dev split of EV-computable is at least 0.87 (3 repeats folded by majority, MP-light), decided by the rule, not by eye
- Eval criterion: suite=EV-computable; select=; metric=right; min=0.87; n=39; repeats=3; pin=MP-light; rule=threshold; alpha=0.05; false_alarm=0.0000; split=dev
- Verified by: TC-WFM-113, EV-computable
- Status: Approved
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); A-122 (2026-11-15): floor 0.82 to 0.87 on the recorded baseline (0.974), owner approved, back in review; G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-114 – Same outcomes: extract_claims
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill extract_claims from its stored graph so that it behaves as expected in at least 59 % of the dev cases of EV-extraction.
- Rationale: refines FR-45 and AC-34; v0.1.0 baseline 0.69 (extraction-llm-light.md, 51 texts, 1 run, extract.llm@1) minus the margin 0.10, a starting guess under D-187 (REQ-WFM-069); the baseline had one repeat and was re-recorded at 3 repeats (A-122)
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Evaluation
- Acceptance criterion: AC-34: the share of right cases of the skill run from its stored graph on the dev split of EV-extraction is at least 0.59 (3 repeats folded by majority, MP-light), decided by the rule, not by eye
- Eval criterion: suite=EV-extraction; select=; metric=right; min=0.59; n=51; repeats=3; pin=MP-light; rule=threshold; alpha=0.05; false_alarm=0.0064; split=dev
- Verified by: TC-WFM-114, EV-extraction
- Status: Approved
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-115 – Same outputs: extract_claims_rules
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall run the skill extract_claims_rules from its stored graph so that it gives the same output as the old runner on every dev case of EV-extraction.
- Rationale: refines FR-45 and AC-34; the skill is rule-based, no model: the same input gives the same output, so equality is checked instead of a rate (owner, D-477 (1), D-478)
- Parent: FR-45
- Group: CV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-34: the 51 outputs from the stored graph and of the old runner on the dev cases of EV-extraction are equal (exact, a diff is shown)
- Verified by: TC-WFM-115
- Status: Approved
- History: G-V2 Plan step 3 (2026-11-07), new, split from REQ-WFM-059 (owner); G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, changed: run from the stored graph (HR-007, D-473 (3)); criterion, eval line and relaxation unchanged; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28); text replaced here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge").

## Iteration 2 (goal G-V3.PANEL, Skill run view: run records and status)

## Groups of G-V3.PANEL
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | RV | Run record and the run that is shown for the Skill run view (FR-46) | REQ-WFM-130, REQ-WFM-131, REQ-WFM-132, REQ-WFM-133, REQ-WFM-134, REQ-WFM-135, REQ-WFM-136, REQ-WFM-137, REQ-WFM-138 |

### REQ-WFM-130 – Run record of every skill run
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store one record per skill run, lookup and search included, in the table skill_runs through IF-102 with skill id, version, account, start, end, state and phases.
- Rationale: refines REQ-BE-033; the Skill run view is the history of the run (FR-46, owner 2026-11-07)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: a scripted run of each of lookup, search and review leaves one record with the six fields; the record read back equals the one stored (exact)
- Verified by: TC-WFM-130
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-131 – Figures and reason in the run record
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store the final figures of a run and, for a run that failed or was stopped, its reason in the run record when the run ends.
- Rationale: refines REQ-BE-033; the view shows the final figures after a reload (OC-3 of G-V3)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: a run that ends in done, failed and stopped leaves the figures it reported last, and the reason in the two last cases (exact)
- Verified by: TC-WFM-131
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-132 – Result and material in the run record
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store the full result, the material found on the way and the names of the files in the run record when the run ends.
- Rationale: refines REQ-BE-033; the full result leaves the chat (A-131)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: the record of a scripted review holds the full result text, the material and the names of its files (exact)
- Verified by: TC-WFM-132
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-133 – Answers in the run record
- Level: low   Subject: TaskRuntime
- Text: When a user answers a question of a running skill, the Workflow management shall append the answer with its time to the run record in the order given.
- Rationale: refines REQ-BE-033; the view confirms each answer given (FR-46)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: two answers to a scripted review appear in the record in order with their times (exact)
- Verified by: TC-WFM-133
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-134 – Run that is shown
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall name as shown the run started most recently while skills run and the run ended last when none runs, and no earlier run.
- Rationale: refines REQ-BE-033; owner Q-2 and Q-8 of 2026-11-07 (D-271, D-273)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: with two scripted runs started in turn the second is named; after both end the one that ended last is named; a third earlier run is never named (exact)
- Verified by: TC-WFM-134
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-135 – Chat history deleted
- Level: low   Subject: TaskRuntime
- Text: When a history record is deleted in the storage, the Workflow management shall delete the run record whose run id equals the id of that history record, and no other run record, and keep the files of the files volume.
- Rationale: refines REQ-BE-033; owner decision of 2026-11-07 (OC-3 of G-V3)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: after one history record is deleted through IF-102 the run with its id is gone and is named by skill_run_changed, every other run of the same and of another account is still read, and every file of the volume is still listed (exact)
- Verified by: TC-WFM-135
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new; reworded after approval in batch 1 (owner 2026-11-08: no operation deletes the chat history today, the trigger is the delete of history records in the storage, notified by IF-102 `subscribe`); A-144 (approved 2026-11-13, F-08 of the first Verify run: one history record deletes the run of that record only; the id of the history record is the run id)

### REQ-WFM-136 – Runs without knowledge of the view
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall create the run record and send task_status for every skill from the events the skill sends today, without a change of the skill.
- Rationale: refines REQ-BE-033; OC-7 of G-V3: the view does not depend on the implementation of the skills
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: a scripted skill that sends only the events of today gets a record and a view; no skill file or manifest changes for it (exact, inspection of the stand-in)
- Verified by: TC-WFM-136
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new

### REQ-WFM-137 – Texts of a run are stored as data
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall store the texts of a run (result, material, answers, reason) unchanged as text, and the run report as text with its state line on top and the text of the skill unchanged below it, and never execute or interpret any of them.
- Rationale: refines REQ-BE-033; NFR-3, boundary TB-result of FB-01 (OC-8 of G-V3)
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: a result with an instruction and a script tag is stored and read back byte for byte and starts no tool call (exact)
- Verified by: TC-WFM-137
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new; A-154 (approved 2026-11-16, D-340): the report is stored as data too; Draft until re-verified; A-157 (approved 2026-11-17, D-342, Verify finding V-4): the report is stored with the state line of the runtime on top and the skill's text unchanged below it; the first wording said `unchanged` for the whole report

### REQ-WFM-138 – Elements of a skill passed on
- Level: low   Subject: TaskRuntime
- Text: Where a skill reports elements of its own, the Workflow management shall pass them as label and text pairs in the event task_status and store them in the run record, without changing the skill's interface.
- Rationale: refines REQ-BE-033; owner at the review of 2026-11-08: skill specific elements can be added per skill; OC-7 stays: a skill that reports none works as before
- Parent: REQ-BE-033
- Group: RV
- Priority: Should
- Verification method: Test
- Acceptance criterion: AC-39: a scripted skill that reports two elements has them in `task_status` and in the run record; a skill that reports none has an empty list and the other checks of the group pass unchanged (exact)
- Verified by: TC-WFM-138
- Status: Verified
- History: A-131 (proposed 2026-11-08, G-V3.PANEL), new; owner at review of batch 2: skill specific elements can be added per skill

### REQ-WFM-139 – Every run ends with a report
- Level: low   Subject: TaskRuntime
- Text: When a skill run ends (done, stopped or failed), the Workflow management shall make sure that the run has a run report, a Markdown file of the files volume whose first line says whether the run succeeded, was stopped or failed, with the reason where there is one, also when the run gave no output; a skill writes its own report, and where it wrote none the Workflow management writes a short one from the run record (state, reason, result, figures).
- Rationale: refines REQ-BE-033; one place for what a run found, equal for every skill (owner 2026-11-16, FB-08); a run that gives nothing still says so
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: a scripted run of each registered skill (lookup, review, search) that is done, one that is stopped and one that fails each leave a report file in the files volume whose first line names the state; a scripted skill that writes no report and gives no output still gets a report that says so (exact)
- Verified by: TC-WFM-139
- Status: Verified
- History: A-154 (proposed 2026-11-16, FB-08), new

### REQ-WFM-140 – The run record names the report
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall hold the name of the run report in the field `report` of the run record when the run ends, and nothing in that field while the run is not over.
- Rationale: refines REQ-BE-033 and REQ-WFM-130; the Skill run view needs to know which of the files of a run is its report (a first `.md` file would be a guess); IF-101 v18
- Parent: REQ-BE-033
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: the record of a running run has `report` empty; after the end it holds the name of the report file, which is one of the names in `files` and can be read from the files volume (exact)
- Verified by: TC-WFM-140
- Status: Verified
- History: A-154 (proposed 2026-11-16, FB-08), new; interface change IF-101 v17 to v18: one new field `report` (string or null) of the run record, no route changes

### REQ-WFM-141 – Addresses and texts in a report
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall write a web address in a run report as a link only where it is an http or https address without spaces, and write every other text that came from the web, a model or a user (answer, quote, title, reason) escaped, so that it forms no link, image, tag or script in a Markdown reader.
- Rationale: refines REQ-BE-033 and REQ-WFM-137; NFR-3; the sources are web text (TB-web, TB-result, OC-8 of G-V3); the file is also opened outside MIA
- Parent: REQ-BE-033
- Group: UT
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: reports of scripted runs whose sources and quotes are `javascript:alert(1)`, `data:text/html,...`, `file:///etc/passwd`, an address with `>` and a second link behind it, and the five hostile strings of TR-PANEL-005 contain no link whose target does not start with http:// or https://, and no unescaped tag or image (exact)
- Verified by: TC-WFM-141
- Status: Verified
- History: A-154 (proposed 2026-11-16, FB-08), new; first code: `research_chat.format_report` (36cc3a9)

### REQ-WFM-142 – The result of the review is short
- Level: low   Subject: TaskRuntime
- Text: The Workflow management shall deliver the review with a result that holds the question, the cut-off, the way the run ended, the summary (coverage, what was found, gaps) and the flow count, and no list of works, while the full report stays unchanged in the run report, the record of the report and the files.
- Rationale: refines REQ-BE-053, REQ-WFM-018 and REQ-WFM-139; owner 2026-11-18 (A-160, decision C): the end message is worded from the result (REQ-WFM-036); a result with every screened work made about 17 digest calls and a cut end message in the first real /review; the report is read in the Skill run view and the files as before
- Parent: REQ-BE-053
- Group: RV
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-39: with a scripted review of 400 screened works the returned result holds the question, the summary and the flow line, none of the sections `Included`, `Maybe` and `Excluded although closely related`, and is shorter than 8000 characters; the run report and the `.md` file are the same texts as before (exact)
- Verified by: TC-WFM-142
- Status: Verified
- History: A-160 (owner 2026-11-18, plan gate), new

## Iteration 4 (goal G-V4.GRAPHSTORE.CORE, one stored truth for graphs; moved at the merge 2026-11-22, D-408)
Requirements of the subgoal G-V4.GRAPHSTORE.CORE (goal record `specs/mia/goals/G-V4.GRAPHSTORE.CORE/`: plan, test requirements TR-CORE-001 to 009, verification report). Verified 2026-11-22, with the accepted deviations V-1, V-2, V-3 (D-414).

## Groups of G-V4.GRAPHSTORE.CORE
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | SC | Steps belong to one graph: what a record ID says and what a step's history lists (FR-60) | REQ-WFM-160, REQ-WFM-144, REQ-WFM-145 |
| 2 | SV | Saving a graph: order of writes, what is written, refused and interrupted saves (FR-57, NFR-16) | REQ-WFM-146, REQ-WFM-147, REQ-WFM-148, REQ-WFM-149, REQ-WFM-150, REQ-WFM-151 |
| 3 | CG | Context graphs: the same save path for the second kind of graph (FR-57), the kind of a graph | REQ-WFM-152, REQ-WFM-153, REQ-WFM-154, REQ-WFM-155, REQ-WFM-161, REQ-WFM-156, REQ-WFM-157 |
| 4 | RD | Reading, history and both places: versions, who and when, a version as it was saved, the same refusals on files and database (FR-57) | REQ-WFM-158, REQ-WFM-159 |

### REQ-WFM-144 – Local IDs on reading
- Level: low   Subject: TaskRuntime
- Group: SC
- Text: When a graph is read, the Workflow management shall return the IDs of its steps and connections without the graph ID.
- Rationale: refines FR-60; the caller sees `step.write`, the store holds `lookup/step.write`
- Parent: FR-60
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-04: a graph saved with local IDs is read back with the same local IDs, also for the ends of connections (exact)
- Binding: fixed
- Verified by: TC-WFM-162
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-145 – History of a step in its graph
- Level: low   Subject: TaskRuntime
- Group: SC
- Text: When the history of a step is asked, the Workflow management shall list the versions that the headers of that graph pin, oldest first, with account and time of each.
- Rationale: refines FR-60 and HR-004; two graphs with a step `step.write` of different content have separate histories (finding S1); versions left by an interrupted save are not listed
- Parent: FR-60
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-05 (accepted case AC-002): changing `step.write` in `lookup` adds one version to its history and none to the history of the other graph (exact)
- Binding: fixed
- Verified by: TC-WFM-163
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-146 – Whole graph checked first
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: When a graph is saved, the Workflow management shall check all its steps, connections and header against the rules before it writes the first record.
- Rationale: refines NFR-16 and HR-002; a refusal found after the first write would leave unused versions
- Parent: NFR-16
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-06: a graph with a broken connection at its last position leaves the record counts of every table as they were (exact)
- Binding: fixed
- Verified by: TC-WFM-164
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-147 – Header written last
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: When a graph is saved, the Workflow management shall write the steps and connections before the header.
- Rationale: refines NFR-16 and HR-002; the header makes a graph visible, so a graph is listed only when all its members are stored
- Parent: NFR-16
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-07 (accepted case AC-003): a save interrupted after each of its writes never lists a graph with a missing step or connection (every write position, files and database)
- Binding: fixed
- Verified by: TC-WFM-165
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-148 – Changed members only
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: When a graph is saved, the Workflow management shall write a step or connection as a new version only if its content differs from its newest version.
- Rationale: refines FR-57, FR-60; ASM-2 of round 02; the history of a step lists real changes only
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-08 (accepted case AC-001): saving a graph with one changed step writes exactly one new step version and one new header version (exact)
- Binding: fixed
- Verified by: TC-WFM-166
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408). Accepted deviation V-1 (D-414): after an interrupted save, an unchanged save writes a new version.

### REQ-WFM-149 – Unchanged graph, no version
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: When a graph is saved whose steps, connections and header fields equal its newest version, the Workflow management shall write no record and answer with the newest version.
- Rationale: refines FR-57; an unchanged save is not an edit
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-09 (accepted case AC-001): the same graph saved twice has one version; the second answer names it and no table grew (exact)
- Binding: fixed
- Verified by: TC-WFM-167
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408). Accepted deviation V-1 (D-414): after an interrupted save, an unchanged save writes a new version.

### REQ-WFM-150 – Refused save writes nothing
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: If a save is refused, then the Workflow management shall write no record, count no version and name every broken rule in registry order with its parts.
- Rationale: refines NFR-16 and HR-004; finding 2: with the rule set a refused save names every broken rule, not the first group; the CORE text ("names") already allows it, the change makes it checkable (OC-1). TC-WFM-168 stays as it is (prototype CP17); the new case goes to TC-WFM-180
- Parent: NFR-16
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-10 (accepted case AC-003) unchanged, plus: the AC-017 graph (a cycle and a second writer) names `single_writer` and then `cycle`, each with its parts, and no table grew (exact)
- Binding: fixed
- Verified by: TC-WFM-168, TC-WFM-180
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408); text and acceptance criterion changed by G-V4.GRAPHAPI.RULES (Plan step 1b, 2026-11-22, approved by the owner 2026-11-22; basis: prototype round 04, finding 2); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and changed here at the merge (plan.md, "At the merge").

### REQ-WFM-151 – An interrupted save is finished by repeating it
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: If a save is interrupted after any write, then the Workflow management shall complete the same graph when the same save is repeated, with exactly one new graph version.
- Rationale: refines NFR-16 and HR-005; unused step versions of the first attempt are pinned again when equal
- Parent: NFR-16
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-11 (accepted case AC-003): for every write position the repeated save gives the full graph and one new header version (exact)
- Binding: fixed
- Verified by: TC-WFM-169
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-152 – Kind of a graph selects the tables
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: Where a graph has the kind `context`, the Workflow management shall store its steps and connections in the context tables and its header with the kind `context`.
- Rationale: refines FR-57 for both kinds and HR-003; the member tables exist since A-98
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-12: a context graph's members are in `context_nodes` and `context_edges` under `<graph>/<local>`, none in `graph_nodes` (exact)
- Binding: fixed
- Verified by: TC-WFM-170
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-153 – No kind means workflow
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: Where a graph has no kind, the Workflow management shall treat it as a workflow graph.
- Rationale: ASM-5 of round 03; all callers before the kind existed save workflow graphs
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-13: a graph saved without a kind is stored with the kind `workflow` (exact)
- Binding: fixed
- Verified by: TC-WFM-171
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-154 – Unknown kind refused
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: If a graph names a kind that is neither `workflow` nor `context`, including an empty kind (`null`), then the Workflow management shall refuse the save and name the field `kind`.
- Rationale: refines FR-57; states CORE's V-2 as implemented and accepted (D-414); REQ-WFM-153 ("no kind means workflow") then covers only a graph without the field `kind`
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-14 unchanged (kind `swarm` refused naming `kind`, nothing stored), plus: `"kind": None` is refused naming `kind` and nothing is stored (exact)
- Binding: fixed
- Verified by: TC-WFM-172, TC-WFM-183
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408); text and acceptance criterion changed by G-V4.GRAPHAPI.RULES (Plan step 1b, 2026-11-22, approved by the owner 2026-11-22): states CORE's V-2 as implemented and accepted (D-414); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and changed here at the merge (plan.md, "At the merge").

### REQ-WFM-155 – Rules of a context graph on save
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: When a context graph is saved, the Workflow management shall refuse it if it breaks a rule of the kind `context`, naming the broken rules with their parts.
- Rationale: refines FR-57 and HR-001; Q-3 (rule 4 in full) and finding 7: the same definitions refuse an empty step ID and two identical connections, which CORE's `context_problems` accepts; the rules come from the registry (D-404), CONTEXT may add rules by amendment (FR-75, ASM-4)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-15 unchanged (each of the three faults refused naming the ID, nothing written), plus: two identical connections with different IDs and an empty step ID are each refused naming the rule (exact)
- Binding: fixed
- Verified by: TC-WFM-173, TC-WFM-184
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408); text, title and acceptance criterion changed by G-V4.GRAPHAPI.RULES (Plan step 1b, 2026-11-22, approved by the owner 2026-11-22; basis: prototype round 04, finding 7, Q-3); binding open → fixed (RULES binding map: the context rule set is now the registry's, CONTEXT changes it by amendment); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and changed here at the merge (plan.md, "At the merge").

### REQ-WFM-156 – No workflow rules for a context graph
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: When a context graph is saved, the Workflow management shall not apply the order, alternation, writer and stop-limit rules of workflow graphs.
- Rationale: in force, text unchanged; the acceptance criterion changes because the graph of AC-CORE-16 has no categories and no source notes and is now refused by `category` and `source_note` (A-225)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-16 with a header that lists the category and a relation allowing it, and a source note on every item: two connected steps of the same category and a cycle are accepted by this check (exact)
- Binding: open
- Verified by: TC-WFM-174
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408); G-V4.CONTEXT Plan step 1b, 2026-11-28, acceptance criterion changed (A-225); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and the approved change written here at the merge (plan.md, "At the merge"); the Status stays Verified (the behaviour of the earlier text is kept or tightened, the checks are green).

### REQ-WFM-157 – Kind on reading
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: When a context graph is read, the Workflow management shall return it with the kind `context`.
- Rationale: refines FR-57 and FR-48 (a graph is listed with its kind)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-17: a context graph read at any version carries the kind `context`; a workflow graph keeps the shape it had before (exact)
- Binding: fixed
- Verified by: TC-WFM-175
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-158 – Versions with who and when
- Level: low   Subject: TaskRuntime
- Group: RD
- Text: When the versions of a graph are asked, the Workflow management shall list every version, oldest first, each with the account that stored it and the time.
- Rationale: refines FR-57 and HR-003
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-18 (accepted case AC-001): a graph saved by three accounts lists versions 1 to 3 with the three accounts and a time each (exact)
- Binding: fixed
- Verified by: TC-WFM-176
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-159 – A version as it was saved
- Level: low   Subject: TaskRuntime
- Group: RD
- Text: When a graph is read at a given version, the Workflow management shall return the steps, connections and header fields exactly as they were saved at that version.
- Rationale: refines FR-57 and HR-003; no version is deleted (REQ-GTB-013)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-19 (accepted case AC-001): each of three saved versions reads back equal to what was saved, for a workflow graph and a context graph (exact)
- Binding: fixed
- Verified by: TC-WFM-177
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-160 – No slash in a graph ID
- Level: low   Subject: TaskRuntime
- Group: SC
- Text: If a graph with at least one step is saved under an ID that contains a slash, then the Workflow management shall refuse the save and name the rule `unscoped_id`.
- Rationale: refines HR-001 and ASM-001; the record ID of its steps would name another graph; seen in the prototype: a graph `look/up` is refused naming `look/up/a`
- Parent: FR-60
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-21: a graph with steps saved under the ID `look/up` is refused naming `unscoped_id` and nothing is stored (exact); a graph without steps is not caught by this rule (D-410)
- Binding: fixed
- Verified by: TC-WFM-178
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 1b, 2026-11-21, new (basis: prototype round 03); narrowed to graphs with steps, the slash caught through the steps as in the prototype (owner's choice D-410, Plan step 4, 2026-11-21); verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

### REQ-WFM-161 – An empty context graph is stored
- Level: low   Subject: TaskRuntime
- Group: CG
- Text: When a context graph without steps and connections is saved, the Workflow management shall store it as one header version.
- Rationale: refines FR-57; a context graph is built up step by step, so an empty one is a valid start; the owner kept this case of TC-WFM-173 and asked for its requirement (review 2026-11-21)
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: AC-CORE-22: an empty context graph is accepted and has exactly one header version and no member record (exact)
- Binding: open
- Verified by: TC-WFM-173
- Status: Verified
- History: G-V4.GRAPHSTORE.CORE Plan step 3, 2026-11-21, new (from the review of TC-WFM-173); approved by the owner in the group review of CG, 2026-11-21; verified (G-V4.GRAPHSTORE.CORE verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHSTORE.CORE/requirements.md` at the merge (D-408).

## Iteration 4 (goal G-V4.GRAPHAPI.RULES, one rule set for graphs; moved at the merge 2026-11-22)
Requirements of the subgoal G-V4.GRAPHAPI.RULES (goal record `specs/mia/goals/G-V4.GRAPHAPI.RULES/`: plan, test requirements TR-RULES-001 to 009, verification report). Verified 2026-11-22 (verdict ticked by the owner); Verify findings decided in D-461: V-1 fixed (`f478e040`), V-2 corrected in the contract (A-185), V-4 accepted as stated, V-3, V-6, V-7 noted. The rule set is offered through IF-301 v4 (`contracts/IF-301-graph-tables.md`, A-170, A-185).

Terms (kind, rule report, run check): see the section "Terms of G-V4.GRAPHAPI.RULES" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`. The three changed requirements REQ-WFM-150, REQ-WFM-154 and REQ-WFM-155 keep their place in the section of G-V4.GRAPHSTORE.CORE above, with the new texts.

## Groups of G-V4.GRAPHAPI.RULES
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 4 | SV | Saving with the rule set: the save path of the Workflow management, and V-2, V-3 of CORE (FR-63, HR-004) | REQ-WFM-162, REQ-WFM-163, REQ-WFM-164, REQ-WFM-165; changed in place above: REQ-WFM-150 (group SV of CORE), REQ-WFM-154, REQ-WFM-155 (group CG of CORE) |

### REQ-WFM-162 – Save with the rule set of the graph's kind
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: When a graph is saved, the Workflow management shall check it with the rule report of IF-301 for the graph's kind.
- Rationale: refines HR-001 and HR-004; replaces CORE's `check_graph` (five rules, first broken group) and `context_problems` in the save path (prototype CP17: TC-WFM-164 and TC-WFM-168 stay green, finding 2)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: a workflow graph with two identical connections (a rule the five older rules lack) is refused on save naming `duplicate_connection`; the same graph checked through IF-301 gives the same items (exact)
- Binding: fixed
- Verified by: TC-WFM-179
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: prototype round 04, CP17); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-163 – A refused save carries the rule report
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: If a save is refused for broken rules, then the Workflow management shall return the rule report with the refusal.
- Rationale: refines HR-002 and HR-004; the editor shows rules with their sentences, the IDs alone lose the rule names (ASM-8, `SaveResult.rules`)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the graph of AC-017 (a cycle and a second writer) saved gives a refusal whose rule report equals the report of IF-301 for the same graph, item by item (exact)
- Binding: fixed
- Verified by: TC-WFM-180
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: prototype round 04, CP17, ASM-8); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-164 – The flat list of named IDs
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: The Workflow management shall offer the check of a workflow graph as a flat list of the parts of every broken rule, in the registry's order, keeping repeated IDs.
- Rationale: refines HR-002; `check_graph` stays (HLS section 1): three protected acceptance tests call `check_graph(graph) == []`; repeats are kept so a cycle keeps its first step at the end (finding 3)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a sound graph gives `[]`; `d1 → t1 → d1` gives `["d1", "t1", "d1"]`; the AC-017 graph gives the parts of `single_writer` before those of `cycle` (exact)
- Binding: fixed
- Verified by: TC-WFM-181
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: prototype round 04, finding 3); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

### REQ-WFM-165 – History of a graph that was never stored
- Level: low   Subject: TaskRuntime
- Group: SV
- Text: If the versions of a graph or the history of one of its steps are asked for a graph ID that was never stored, then the Workflow management shall answer `not_found`.
- Rationale: states CORE's V-3 as implemented and accepted (D-414: "to be stated by the next amendment that touches the CORE requirements")
- Parent: FR-57
- Priority: Must
- Verification method: Test
- Acceptance criterion: `graph_versions("never")` and `step_history("never", "a")` each fail with the reason `not_found` and store nothing (exact)
- Binding: fixed
- Verified by: TC-WFM-182
- Status: Verified
- History: G-V4.GRAPHAPI.RULES Plan step 1b, 2026-11-22, new (basis: CORE verification report V-3, D-414); verified (G-V4.GRAPHAPI.RULES verification report, verdict ticked by the owner 2026-11-22) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RULES/requirements.md` at the merge (plan.md, "At the merge").

## Iteration 4 (goal G-V4.GRAPHAPI.RUN, the stored graph as one graph for the order, the rules and the run; moved at the merge 2026-11-28)
Requirements of the subgoal G-V4.GRAPHAPI.RUN (goal record `specs/mia/goals/G-V4.GRAPHAPI.RUN/`: plan, test requirements TR-RUN-001 to 012, verification report). Verified 2026-11-28 (both boxes ticked by the owner, the first Verify and the re-verify); Verify findings: V-1 closed (tag set), V-2 by A-192, V-3 fixed (`6895ad44`, D-492), V-4 deferred as TD-99, V-5 closed (REQ-RUN-048 Approved, TD-96 to TD-98 signed off), V-6 accepted as known (D-494). The texts are those of the goal file with the approved changes in force (A-188 to A-192, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (loaded graph, ready, stored-graph path, graph of a skill, the six skills, run record): see the section "Terms of G-V4.GRAPHAPI.RUN" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`.

## Groups of G-V4.GRAPHAPI.RUN
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 3 | OR | The order of steps on the loaded graph, ties in the order steps became ready (FR-65, HR-002) | REQ-WFM-166, REQ-WFM-167, REQ-RUN-016 (changed) |
| 6 | EQ | The six skills give the same results from their stored graph (NFR-17, HR-007) | REQ-WFM-168, REQ-WFM-110 (changed), REQ-WFM-111 (changed), REQ-WFM-112 (changed), REQ-WFM-113 (changed), REQ-WFM-114 (changed), REQ-WFM-115 (changed) |

REQ-WFM-110 to 115 (group EQ, changed: the skill runs from its stored graph) are replaced in place above, in the section of G-V2; REQ-RUN-016 (group OR, changed) in place in N-2.4.1.

### REQ-WFM-166 – Every step after the steps it reads from
- Level: low   Subject: TaskRuntime
- Group: OR
- Text: When the order of a workflow graph is asked, the Workflow management shall list every step of its loaded graph once, each after every step it reads from.
- Rationale: refines FR-65 "every step runs after the steps it reads from" and HR-001 (the order reads the loaded graph); today `order_of` builds its own view
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: for the 15 converted skill graphs and the acyclic ones of the 500 random graphs, the order holds every step once and every edge points from an earlier to a later step (exact)
- Verified by: TC-WFM-185
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-WFM-167 – Ties in the order steps became ready
- Level: low   Subject: TaskRuntime
- Group: OR
- Text: When the order of a workflow graph is asked, the Workflow management shall list first the steps that read from no step, in their position in the stored form, and then each further step as soon as the last step it reads from is listed, in the order in which the steps became ready.
- Rationale: refines FR-65 "the same graph with the same inputs runs the same steps in the same order" and HR-002 (owner, D-475 (2): today's order stays); the rule is today's first-ready-first order (a queue), not "lowest position among the ready": that rule gives another order for 62 of the 159 acyclic random graphs and for research and verify_computable (found writing the red tests, D-480), so the walk over the loaded graph is a queue, not networkx `lexicographical_topological_sort`
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a graph with two independent steps listed `b`, `a` orders `b` before `a`; listed `a`, `b` it orders `a` before `b`; steps listed `x`, `y`, `z` where `x` reads from `z` order `y`, `z`, `x`; steps listed `x`, `y`, `z` where `x` reads from `y` order `y`, `z`, `x` (`x` became ready after `z` was already waiting); for the 15 converted skill graphs and the acyclic random graphs the order equals the order today's `order_of` gives, recorded before the change (0 differences, exact)
- Verified by: TC-WFM-186
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; review 2026-11-24 (D-478): text rewritten, the pairwise rule could not be met by the sort and could contradict indirect reads; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

### REQ-WFM-168 – The same model calls from the stored graph
- Level: low   Subject: TaskRuntime
- Group: EQ
- Text: When one of the six skills runs from its stored graph on scripted replies, the Workflow management shall make the model calls of the old runner, in order, with equal prompts and options.
- Rationale: refines HR-007 and REQ-WFM-058 for the stored-graph path; a cheap check without a model that catches a changed order or wiring before the suite runs
- Parent: HR-007
- Priority: Must
- Verification method: Test
- Acceptance criterion: per skill of the six, on the scripted replies of REQ-WFM-058, the list of model calls from the stored graph equals that of the old runner (exact, a diff is shown)
- Verified by: TC-WFM-187
- Status: Approved
- History: G-V4.GRAPHAPI.RUN Plan step 1b, 2026-11-24, new; Approved in batch in Emacs on 2026-11-24; verified (G-V4.GRAPHAPI.RUN verification report and re-verify, both boxes ticked by the owner 2026-11-28) and moved here from `specs/mia/goals/G-V4.GRAPHAPI.RUN/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

## Iteration 4 (goal G-V4.EDIT, the graph editor and the IF-104 v3 backend; moved at the merge 2026-11-29)
Requirements of the subgoal G-V4.EDIT (goal record `specs/mia/goals/G-V4.EDIT/`: plan, test requirements TR-EDIT-001 to 010, page interface note, verification report). Verified 2026-11-29 (both boxes ticked by the owner, the first Verify and the re-verify of T-08 and A-213); Verify findings decided in D-680 to D-685: V-1 and V-2 deferred as TD-120, V-3 closed by A-213 and T-08, V-4 to V-9 decided in D-683 and D-684, V-10 and V-11 written down at the merge (D-685), V-12 records for the owner. The routes are offered through IF-104 v3 (`contracts/`, A-210 with A-226, A-213). The texts are those of the goal file with the approved changes in force (A-210 to A-213, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (editing session, working copy, kinds answer, profile, field, other fields, editable kind, rule report, entry, side panel, actions row, edit state): see the section "Terms of G-V4.EDIT" in `specs/mia/nodes/N-2-backend/nodes/N-2.1-api-and-accounts/requirements.md`.

## Groups of G-V4.EDIT (N-2.3)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 3 | RD | A stored graph of an unknown kind can be read (D-614 (3)) | REQ-WFM-172 |

### REQ-WFM-172 – A stored graph of an unknown kind can be read
- Level: low   Subject: TaskRuntime
- Group: RD
- Text: When a version of a stored graph of an unknown kind is read, the Workflow management shall give its stored kind, header, steps and connections, each member from the known table holding its record.
- Rationale: refines HR-002 and FR-72, FR-73 (the graph is shown before a change is refused); round 05 finding 7: `read_graph` raised `KeyError`, route 4 answered 500; D-614 (3); such a graph appears only in a store written by a newer program
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: golden 14: `odd.plan` (kind `plan`, two versions, written into the store's files) is listed with `kind: "plan"`, and `read_graph` of each version gives its steps and connections with `kind: "plan"` and no error, on the files and the PostgreSQL backend (exact)
- Verified by: TC-IF-104-31, TC-WFM-192
- Status: Approved
- History: G-V4.EDIT Plan step 1b, 2026-11-28, new (basis: prototype round 05 CP22, finding 7); accepted by group RD (D-625), Status for the owner to set; Approved in batch in Emacs on 2026-11-28; verified (G-V4.EDIT verification report and re-verify, both boxes ticked by the owner 2026-11-29) and moved here from `specs/mia/goals/G-V4.EDIT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.

## Iteration 4 (goal G-V4.CONTEXT, context graphs in the graph app; moved at the merge 2026-11-30)
Requirements of the subgoal G-V4.CONTEXT (goal record `specs/mia/goals/G-V4.CONTEXT/`: plan, test requirements TR-CONTEXT-001 to 010, verification report). Verified 2026-11-30 (all boxes ticked by the owner, the first Verify and the re-verify after A-231); Verify findings decided in D-860 to D-864: V-1 closed by A-231, V-2, V-5, V-6 accepted (D-861 to D-863), V-9 accepted as a deviation (D-864), V-3 and V-7 done at the merge, V-4 and V-8 records for the owner. The header, the field language and the eight rules of the context kind are offered through IF-301 v6 (`contracts/IF-301-graph-tables.md`, A-225, A-228); the context profile and the header in the body through IF-104 v3 (A-226 in A-210, A-230). The texts are those of the goal file with the approved changes in force (A-225, A-227 to A-231, the plan gate); the Status lines stay Approved until the owner sets Verified. Terms (context graph, header, category, relation, budget, field list, source note, working copy, rule report): see the section "Terms of G-V4.CONTEXT" in `specs/mia/nodes/N-3-database/nodes/N-3.2-workflows-and-context-graphs/requirements.md`.

## Groups of G-V4.CONTEXT (N-2.3)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | HD | The header of a context graph: what it may hold, kept and versioned with the graph (HR-001) | REQ-WFM-169, REQ-WFM-170 |
| 2 | FL | One description of a type of step: the schema derived from the field list (HR-002, HR-008) | REQ-WFM-171 |
| 3 | RS | The eight rules of the context kind (HR-003) | changed in place above: REQ-WFM-156 (group CG of CORE) |

### REQ-WFM-169 – The header is kept with the graph
- Level: low   Subject: TaskRuntime
- Group: HD
- Text: When a context graph is saved, the Workflow management shall write its `categories`, `relations` and `budget` into the header of the new version.
- Rationale: refines HR-001; the product's save path dropped them (prototype finding 3); a change of the header alone makes a new version, like a change of a step
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: saving `ctx.lookup` with a changed `budget` and no other change gives version 2 whose header holds the new budget, version 1 keeps the old one; saving it again unchanged gives no new version (exact)
- Verified by: TC-WFM-189
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26, `ContextGraphModel._write`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

### REQ-WFM-170 – The header is read with every version
- Level: low   Subject: TaskRuntime
- Group: HD
- Text: When a version of a context graph is read, the Workflow management shall give its `categories`, `relations` and `budget` as stored with that version, at the top level of the graph.
- Rationale: refines HR-001; the editor and the rules read them where `read_graph` gives them (A-225 item 3, D-642)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the save of REQ-WFM-169, reading version 1 gives the old budget and reading version 2 the new one; a context graph saved without them reads without the three keys (exact)
- Verified by: TC-WFM-190
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, `ContextGraphModel.read_graph`); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

### REQ-WFM-171 – Each context step is checked against its own graph's categories
- Level: low   Subject: TaskRuntime
- Group: FL
- Text: When a context graph is saved, the Workflow management shall check each of its steps against the categories of that graph's header and write nothing if a step is refused.
- Rationale: refines HR-002; REQ-GTB-024 leaves this check to the caller; the categories now come from the header (A-225 item 2), the prototype fed them from the header (`ContextGraphModel._first_refusal`)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a step `{"type": "topic"}` without the required `title` is refused and no version is written; the same graph with `title` is saved (exact)
- Verified by: TC-WFM-191
- Status: Verified
- History: G-V4.CONTEXT Plan step 1b, 2026-11-28, new (basis: prototype round 06, CP26); Approved in batch in Emacs on 2026-11-28; verified (G-V4.CONTEXT verification report and the re-verify after A-231, all boxes ticked by the owner 2026-11-30) and moved here from `specs/mia/goals/G-V4.CONTEXT/requirements.md` at the merge (plan.md, "At the merge"); the Status stays as approved until the owner sets Verified.; Verified confirmed in Emacs on 2026-11-30

## Iteration 4 (goal G-V4.GRAPHSTORE.MIGRATION, the move of today's graphs, skills run from their stored graph, snapshots of stored graphs; moved at the merge 2026-12-01)
Requirements of the subgoal G-V4.GRAPHSTORE.MIGRATION (goal record `specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/`: plan, test requirements TR-MIGRATION-001 to 012, verification report). Verified by the first Verify and two re-verifies; the owner ticked the verdict 2026-12-01. The texts are those of the goal file with the approved changes in force (A-240 to A-245); the Status lines stay as the goal file had them until the owner sets Verified. The groups are MIGRATION's own (MV, TR, RM, IM, SN, DW, TS; the code SN is also used by an earlier group of this file, the section name tells which). The terms are below.

## Terms of G-V4.GRAPHSTORE.MIGRATION
| Term | Meaning |
|---|---|
| old graph | a record of the table `workflows` or `context_graphs` (the document form `{nodes, edges, ...}`), with all its versions |
| old rows | every version of every record of `workflows` and `context_graphs` in one store |
| derived document | an old graph whose newest version has a key `skill` (written by `run_workflow.sync_skills`, D-112) |
| stored graph | a graph in CORE's stored form (header `graphs`, scoped steps and connections), read and saved through `GraphModel` |
| the move | the conversion of every old graph that is not a derived document into versions of a stored graph with the same ID |
| trial | the move run on a copy of the live store in a new throw-away files store |
| real move | the move run on the live store |
| report | the result of a trial or a real move: a JSON file and a readable text file of the same content (`<data>/reports/migration/<time>-<trial or real>.json` and `.txt`) |
| fingerprint (of old rows) | the SHA-256 of the canonical JSON (sorted keys, no spaces) of the list of `[table, id, version, data, author, time]` of the old rows, sorted by table, id and version |
| new names | what the move adds or moves by rule: connection IDs `e1`, `e2`, ... where a connection had none, `toolbox_id` on a transform step, the scope of step and connection IDs, the title and the notes moved into `description` |
| `migrate` entry | the entry `{"n", "op": "migrate", "source_table", "source_id", "source_version", "source_author", "source_time"}` of a `graph_changes` record |
| import | storing a skill's pipeline, converted and bound as RUN's checks convert it (`pipeline_graph.convert`, `bind_skill`, the latest library nodes), as the stored graph `<pipeline name>@<pipeline version>` |
| the six skills | research, plan_question, verify_claim, verify_computable, extract_claims, extract_claims_rules (`SUITE_OF`) |
| the nine user-interface skills | the skills `skill_converter` keeps on the old runner as part of the user interface (chat, check_speech, memory_write, review_abstract, review_full, review_keywords, review_section, review_summary, summarize) |
| answer step | the data step the skill's pipeline names as the one that holds the skill's answer (`skill_converter`'s result node) |
| graph item (of a snapshot) | an item `{"kind": "graphs", "id", "version"}` of a snapshot record |
| library store | the store that holds the library: the old rows, the snapshots and the other tables of the library (`data/db`, `web_app._votes_store`) |
| graph store | the store that holds the stored graphs and their `graph_changes` records (`web_app._live_store`): the library store on a files installation, the PostgreSQL database with `"store": "database"` (A-243, D-575) |

## Groups of G-V4.GRAPHSTORE.MIGRATION (N-2.3)
| Order | Group | What it covers | Requirements |
|---|---|---|---|
| 1 | MV | The move: every old version becomes a version of a stored graph (HR-004) | REQ-WFM-200, REQ-WFM-201, REQ-WFM-202, REQ-WFM-203, REQ-WFM-204, REQ-WFM-205, REQ-WFM-206, REQ-WFM-207 |
| 2 | TR | Trial, real move and report (HR-001, HR-002) | REQ-WFM-208, REQ-WFM-209, REQ-WFM-210, REQ-WFM-211, REQ-WFM-212 |
| 3 | RM | The old rows stay until the owner removes them (HR-003) | REQ-WFM-213, REQ-WFM-214, REQ-WFM-215, REQ-WFM-228 |
| 4 | IM | A skill's pipeline is imported once (HR-005) | REQ-WFM-216, REQ-WFM-217, REQ-WFM-218, REQ-WFM-219, REQ-WFM-221 |
| 5 | SN | Snapshots of stored graphs (HR-008, HR-009) | REQ-WFM-222, REQ-WFM-223, REQ-WFM-224, REQ-WFM-225 |
| 6 | DW | The document form gets no new rows (HR-010) | REQ-WFM-226, REQ-WFM-227, REQ-WFM-234 (A-244 |
| 7 | TS | The library and the stored graphs in two stores (HR-001, HR-003, HR-004, HR-008, HR-010; A-243, Draft) | REQ-WFM-229, REQ-WFM-230, REQ-WFM-231, REQ-WFM-232, REQ-WFM-233 |

### REQ-WFM-200 – Every old version becomes a version
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move runs, Workflow management shall save each version of each old graph that is not a derived document, oldest first, as the next version of the stored graph with the old graph's ID.
- Rationale: refines HR-004; OC-1 ("reads back as before", with its versions)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with `review` in three versions gives the stored graph `review` with versions 1 to 3 (exact); version n of `review` is made from old version n
- Verified by: TC-WFM-200
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, acceptance criterion: no context graph in the store, see REQ-WFM-206; Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-201 – A process step becomes a transform with the graph's code
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts a step of kind `process`, Workflow management shall make it a step of type `transform` whose `toolbox_id` is the old graph's `implemented_by`.
- Rationale: refines HR-004; owner's choice for `review` (D-561 (3)): its steps are carried out by `review_chat.run_review`; a transform needs a `toolbox_id` (IF-301)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: `review` as the extension writes it gives 8 transform steps, each with `toolbox_id` `review_chat.run_review`, and its 9 data steps stay of type `data` with the same IDs (exact)
- Verified by: TC-WFM-201
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-202 – Title and notes go into the description
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts an old version, Workflow management shall write the old title and one line `<step ID>: <note>` per step note into the stored graph's `description`.
- Rationale: refines HR-004 and HR-002; workflow steps are closed (IF-301), so the notes have no other place; owner's choice (D-561 (3))
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the description of `review` version 1 is `Literature review` followed by 17 lines, the first `<first step ID>: <its note>` as in `STAGES` (exact text); a version without title and notes gives an empty description
- Verified by: TC-WFM-201
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-203 – Connections keep their order and get IDs
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move converts a connection without an ID, Workflow management shall give it the ID `e<n>`, n being its position in the old list counted from 1.
- Rationale: refines HR-004; as `graph_tables.from_document` does today; stored connections need IDs (IF-301)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the 16 connections of `review` become `e1` to `e16` in the old order with the same ends (exact); a connection that had an ID keeps it
- Verified by: TC-WFM-201
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-204 – Derived documents are listed, not moved
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move meets a derived document, Workflow management shall list it in the report with its skill and that skill's stored graph, or `not imported yet`, instead of converting it.
- Rationale: refines HR-002; a derived document is a view of a skill's pipeline (D-112); the skill's import is its graph (D-562 (3))
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with derived documents of verify_claim (imported) and chat (not imported) gives no stored graph for either document and two report rows: `verify_claim → verify.single@1`, `chat → not imported yet` (exact)
- Verified by: TC-WFM-202
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-205 – Each moved version names its origin
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move saves a version, Workflow management shall write the `graph_changes` record of that version with kind `migrate` and one `migrate` entry naming the old table, ID, version, author and time.
- Rationale: refines HR-004 and HR-009 (D-561 (2)); the old author and time stay readable after the old rows are removed
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: the record `review/2` holds `kind` `migrate` and one entry with `source_table` `workflows`, `source_id` `review`, `source_version` 2 and the old author and time of that version (exact)
- Verified by: TC-WFM-200
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-206 – All or nothing
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: If any old graph cannot be converted, breaks a rule of IF-301, or has a version whose `migrate` record the record tables would refuse (IF-302 v16), then Workflow management shall save no version of any graph, naming each such graph with its rule in the report; an old context graph is always such a graph and is never moved.
- Rationale: refines HR-002 and HR-004; the risk "an old document breaks today's rules" of the high-level spec; the owner decides before anything moves; an old context graph (table `context_graphs`) has no categories, no source notes and no relation, so it never meets the rules of its kind and is refused by design; the owner rebuilds it with the context-graph builder (G-V4.BUILDER), not completed by the move (D-583: a trial that completed its header and source notes still failed `category`), so one old context graph in a store stops the move of every graph until it is rebuilt or its row removed
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with `review` and a document `bad` with a step of kind `loop` saves nothing (no header, no step record, no `graph_changes` record) and its report names `bad` with `node_identity`; a store with `a1` by the owner and `z9` with an empty author saves nothing and names `z9` with `schema` and `source_author`; the same when `z9` version 1 is by the owner and only its version 2 (other content) has an empty author: nothing saved, `z9` named with `schema` and `source_author` (A-245); a store with `review` and an old context graph `ctx` saves nothing (`review` included), and its real-move report has kind `real`, `moved` false and names `ctx` with `category` and `source_note` (A-247) (exact)
- Verified by: TC-WFM-203, TC-WFM-221
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-2), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, Text and acceptance criterion: an old context graph is refused, with its rule names; Rationale extended; Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-207 – A move run again adds nothing, an interrupted one finishes
- Level: low   Subject: TaskRuntime
- Group: MV
- Text: When the move runs on a store where versions were already moved, Workflow management shall skip each old version that a `migrate` entry names and each old version whose converted content equals that of the old version before it (not kept, REQ-WFM-211), and save only the others.
- Rationale: refines HR-004; NFR-16 (an interrupted move can be run again to finish); a stored graph with the same ID whose versions have no `migrate` entry is refused instead (REQ-WFM-208)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: running the move twice gives the same stored versions and records as running it once, also for old versions A, A, B (stored 1 = A, 2 = B, no third version) and for old versions A, B, A (stored 1 = A, 2 = B, 3 = A: only the version before counts, A-245); a move stopped after `review` version 1 (failing backend) and run again ends with versions 1 to 3 and one `migrate` entry each (exact)
- Verified by: TC-WFM-204
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-1), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-208 – A stored graph of the same name is not overwritten
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: If a stored graph has the ID of an old graph and a version that no `migrate` entry names, then Workflow management shall move nothing and name that graph in the report as `conflict`.
- Rationale: refines HR-002 and HR-004; an imported or edited graph must never get old versions on top (D-374 (2))
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with the old graph `review` and a stored graph `review` saved by hand moves nothing and reports `review` with `conflict` (exact)
- Verified by: TC-WFM-203
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-209 – The trial runs on a copy
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: When the owner runs the trial, Workflow management shall copy every record of the live store into a new throw-away files store, run the move there, and leave every record of the live store unchanged.
- Rationale: refines HR-001; FR-61 ("nothing real changes"); the real save path and its refusals run in the trial (high-level spec)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: on a files store and on a PostgreSQL store, the list of `[table, id, version, data, author, time]` of every record is the same before and after the trial, and the throw-away store holds the moved graphs (exact)
- Verified by: TC-WFM-205
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-210 – The report compares every old graph
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: When a trial or a real move ends, Workflow management shall write a report with one row per old graph comparing steps, connections and versions and listing the differences.
- Rationale: refines HR-002; FR-61 ("compares each old graph with its new one (steps, connections, versions)")
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: the report of the move of `review` has the row `review: steps 17/17, connections 16/16, versions 1/1, differences none` in the text file and the same numbers in the JSON file (exact)
- Verified by: TC-WFM-206
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-211 – What counts as a difference
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: The Workflow management shall report a difference for every step, connection or field of an old version that differs from the stored version after the new names are taken out, and for every field of an old step, connection or document that the conversion of REQ-WFM-201 to 203 does not carry.
- Rationale: refines HR-002; "no difference except the new names" (FR-61) must be checked, not assumed; a version the save path did not keep (same content as the one before) is a difference too (risk row of the high-level spec)
- Parent: HR-002
- Priority: Must
- Verification method: Test
- Acceptance criterion: `review` reports none; an old graph with two equal consecutive versions reports `version 2: not kept, same content as version 1`; a fault that drops one note reports `description: note of <step> missing`; an old step `a` with `label` and `inputs`, a connection with `label` and a document field `kind` report `step a: inputs not moved`, `step a: label not moved`, `connection e2: label not moved`, `graph: kind not moved` in this order (exact)
- Verified by: TC-WFM-206
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-4), 2026-11-29, Draft until the owner approves; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01; the Status said "Approved (changed by A-244; Approved before)")

### REQ-WFM-212 – The report carries the fingerprint of the rows it compared
- Level: low   Subject: TaskRuntime
- Group: TR
- Text: The Workflow management shall write into every report its kind (`trial` or `real`), its time and the fingerprint of the old rows it compared.
- Rationale: refines HR-003; the removal accepts only a real-move report of unchanged rows (REQ-WFM-213)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the fingerprint in the report equals the SHA-256 computed by hand for a store with `review` version 1 (value in the test, computed from the canonical JSON); the trial and the real move of the same rows give the same fingerprint (exact)
- Verified by: TC-WFM-206
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-213 – Removal only with a matching real-move report
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: If the owner asks to remove the old rows with anything but a real-move report carrying the current fingerprint, then Workflow management shall remove nothing and say why.
- Rationale: refines HR-003; FR-61 ("the old graphs remain until the owner confirms"); the owner removes only what he compared
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a trial report gives `refused: not a real-move report`; a real-move report followed by a new version of `review` gives `refused: the old rows changed since the report`; in both cases every old row is still there (exact)
- Verified by: TC-WFM-207
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-214 – The archive comes first
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When the owner removes the old rows, Workflow management shall write every old row with all its versions to a durable archive file before removing any row.
- Rationale: refines HR-003; nothing is lost if the owner wants an old graph back (D-562 (7))
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the archive file `<data>/reports/migration/<time>-archive.json` holds every `[table, id, version, data, author, time]` of the old rows and its fingerprint equals the report's; with a failing archive write no row is removed (exact)
- Verified by: TC-WFM-207
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-215 – A removal run again finishes
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When a removal was interrupted after its archive was written, Workflow management shall accept the same report again and remove the old rows that are left.
- Rationale: refines HR-003; NFR-16 (an interrupted step can be run again to finish)
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: a removal stopped after one of two old rows (failing backend) and run again with the same report ends with no old row and one archive file holding both (exact)
- Verified by: TC-WFM-208
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-228 – The removal touches only the old tables
- Level: low   Subject: TaskRuntime
- Group: RM
- Text: When the owner removes the old rows, Workflow management shall remove records of `workflows` and `context_graphs` only.
- Rationale: refines HR-003; the backends' `remove` is generic (TRANSFER's sync uses it on the copy), so the limit lives in the removal, not in the backends (D-569); FR-57: no version of a stored graph is deleted
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: the log of every backend `remove` during the removal of TC-WFM-207 (d) names only `workflows/review`; every record of every other table keeps its versions (exact)
- Verified by: TC-WFM-217
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 4, 2026-11-28, new (replaces REQ-SLY-041, D-569); Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, acceptance criterion: no context graph in the store, since the move refuses it (REQ-WFM-206); Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-216 – The first import stores the converted pipeline
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill that has no stored graph, Workflow management shall save its converted and bound pipeline as version 1 of the stored graph `<pipeline name>@<pipeline version>`.
- Rationale: refines HR-005; FR-62 ("a stored graph is created from it once"); the same graph as RUN's checks ran (D-476)
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: importing each of the six skills into an empty store gives version 1 of its graph, equal in steps and connections to its fixture in `tests/fixtures/graphs` (exact)
- Verified by: TC-WFM-209
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-217 – Importing again without a change adds nothing
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill whose converted pipeline equals the newest version of its stored graph, Workflow management shall save nothing and answer `unchanged`.
- Rationale: refines HR-005; FR-62 ("importing it again does not create a second copy")
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: a second import of verify_claim answers `unchanged` and the graph keeps one version (exact)
- Verified by: TC-WFM-209
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-218 – A changed import shows the differences first
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a skill whose converted pipeline differs from the newest version of its stored graph, Workflow management shall list the steps and connections added, removed and changed and save nothing.
- Rationale: refines HR-005; FR-62 ("the differences to the stored graph are shown first"); editor changes are never overwritten silently (D-374 (2))
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: after one prompt of the stored verify_claim graph is changed by hand (version 2), an import lists that step as changed with its field and keeps 2 versions (exact)
- Verified by: TC-WFM-210
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-219 – With the owner's yes a changed import adds a version
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: When the owner imports a changed skill and agrees to the listed differences, Workflow management shall save the converted pipeline as the next version of the same stored graph.
- Rationale: refines HR-005; FR-62 ("a new version of the same graph is added only after the owner agrees")
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: the import of TC-WFM-210 with the yes gives version 3 equal to the converted pipeline; versions 1 and 2 are unchanged (exact)
- Verified by: TC-WFM-210
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-221 – What the import refuses
- Level: low   Subject: TaskRuntime
- Group: IM
- Text: If the owner imports a skill whose pipeline cannot be converted or that is one of the nine user-interface skills, then Workflow management shall save nothing and name the reason.
- Rationale: refines HR-005; the nine move onto the graph path with G-V4.GRAPHAPI.SWITCH (D-474, D-562 (2)); this refusal goes with SWITCH
- Parent: HR-005
- Priority: Must
- Verification method: Test
- Acceptance criterion: importing chat answers `refused: chat stays on the old runner until G-V4.GRAPHAPI.SWITCH`; importing a skill bound to `verify.number_gate@5` answers `refused:` with the converter's reason; the store is unchanged (exact)
- Verified by: TC-WFM-211
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-222 – A snapshot names every stored graph
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner takes a snapshot, Workflow management shall add one graph item with the newest version for every stored graph to the snapshot record.
- Rationale: refines HR-008; FR-47 on the stored form; IF-203 v4 (A-240, D-561 (1)); the items of the library kinds stay as in v3
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a store with stored graphs `review` (version 3) and `verify.single@1` (version 1) gives a snapshot with the graph items `{graphs, review, 3}` and `{graphs, verify.single@1, 1}` beside its library items (exact)
- Verified by: TC-WFM-212, TC-IF-203-18
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-223 – A restore saves the named content as a new version
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner restores a snapshot, Workflow management shall save the content of each graph item's version as a new version with a `restore` entry, unless the content is unchanged.
- Rationale: refines HR-008; nothing is deleted (FR-57); the same keep path as the v2 restore route (REQ-API-041, D-561 (1)); the content is the whole stored form, for a context graph with its header's categories, relations and budget (IF-301 v6, CONTEXT's note, D-567)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a snapshot with `{graphs, review, 1}` restored while `review` is at version 3 gives version 4 equal in content to version 1 and its `graph_changes` record with one `restore` entry targeting 1; a graph already equal gets no version (exact)
- Verified by: TC-WFM-212, TC-IF-203-18
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-224 – A restore that cannot save a graph changes nothing
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: If a graph item's named version breaks a rule of IF-301, then Workflow management shall put back every item the restore already changed and refuse the restore naming the graph and the rule.
- Rationale: refines HR-008; as G-V2's restore rolls back (D-240); a put-back graph gets its content from before the restore as a new version, since no version is deleted; a context graph stored before IF-301 v6 (no categories, no source notes) is refused this way, which is expected (CONTEXT's note, D-567)
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a snapshot whose first graph item restores and whose second names a version that breaks rule `cycle` is refused with that graph and rule; the first graph's newest content equals its content before the restore (exact)
- Verified by: TC-WFM-213, TC-IF-203-19
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-225 – A snapshot from before the move still restores
- Level: low   Subject: TaskRuntime
- Group: SN
- Text: When the owner restores a snapshot item of kind `workflows` or `context_graphs` whose old row was removed, Workflow management shall restore the stored version whose `migrate` entry names that table, ID and the greatest old version up to the item's version, and skip an item whose table and ID no `migrate` entry names, listing it under `skipped` in the restore's answer.
- Rationale: refines HR-009; OC-2 ("restores either" snapshot); D-561 (2); A-244 (D-578, D-579): a version the move did not keep had the content of the version before it, and the only old graphs the move leaves without a `migrate` entry are derived documents (REQ-WFM-204), whose skill restores through its own item
- Parent: HR-009
- Priority: Must
- Verification method: Test
- Acceptance criterion: snapshot before the move (`{workflows, review, 1}`), move, a new stored version 2, removal of the old rows, restore: `review` gets version 3 equal in content to stored version 1; a snapshot naming old `review` version 2 (not kept, same content as version 1) and the derived document `verify_claim`: `review` gets the content of stored version 1 and the answer is `{kept_as, skipped: [{workflows, verify_claim, 1}]}`; an item `{workflows, gone, 1}` is skipped the same way and no graph changes; old `g` in versions A, B, B (moved: old 1 and 2), a snapshot naming old version 3: `g` gets the content of the stored version made from old 2 (B), not of old 1 (A-245) (exact)
- Verified by: TC-WFM-214, TC-IF-203-20, TC-IF-203-22
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; changed by amendment A-244 (D-578, D-579, Verify finding V-6), 2026-11-29, approved by the owner 2026-11-30; changed by amendment A-245 (D-580, re-verify finding R-1), 2026-11-30, acceptance criterion extended, Draft until the owner approves; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-226 – The review graph is seeded in the stored form
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: When the review extension starts on a store that has neither an old graph nor a stored graph `review`, Workflow management shall save `review` as a stored graph, converted as the move converts it.
- Rationale: refines HR-010; a fresh install gets the stored form; a store with the old row keeps it for the move (REQ-WFM-208 would refuse a seeded stored graph over it)
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: an empty store gets stored `review` version 1 equal to the move's result for the extension's document and no `workflows` row; a store with the old row gets no stored graph at start; a store with stored `review` gets no new version (exact)
- Verified by: TC-WFM-215
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-227 – No writer of the document form is left
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: The Workflow management shall offer no operation outside the library and the IF-104 v1 routes that writes a row of `workflows` or `context_graphs`.
- Rationale: refines HR-010; `sync_skills`, `tools/sync_workflows.py` and `tools/eval.py` stop writing derived documents (D-562 (4)); the v1 routes leave with their own amendment (D-368 (2)); a row written by them later makes the removal refuse (REQ-WFM-213)
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: a search of the production modules finds a write of kind `workflows` or `context_graphs` only in `workflow_library.py` and `graph_api.py`; `sync_skills` on a store with skills writes no `workflows` row (exact)
- Verified by: TC-WFM-216
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Plan step 1b, 2026-11-28, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-234 – A failed seed does not stop the review
- Level: low   Subject: TaskRuntime
- Group: DW
- Text: If the seed of REQ-WFM-226 fails (an error of the store, or a save that is refused), then the review extension shall log the failure and run the review on.
- Rationale: refines HR-010; the review never reads its stored graph, so a store that is down must not stop it (Verify finding V-9, D-578)
- Parent: HR-010
- Priority: Should
- Verification method: Test
- Acceptance criterion: a review run whose seed raises `ConnectionError` or `ValueError` calls the review with its question and logs one warning naming the error (exact)
- Verified by: TC-WFM-220
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION fix round, amendment A-244 (D-578, Verify finding V-9), 2026-11-29, new; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-229 – The move reads the library store and saves into the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner runs the real move, Workflow management shall read the old rows from the library store, save the moved versions and their `migrate` records into the graph store, and compute the fingerprint from the old rows of the library store.
- Rationale: refines HR-004; F-2: with `"store": "database"` the old rows stay on `data/db` while the app reads stored graphs from PostgreSQL (D-575); where both are one store (a files installation) the move is the one of REQ-WFM-200 to 208; a derived document names the stored graph found in the graph store (REQ-WFM-204)
- Parent: HR-004
- Priority: Must
- Verification method: Test
- Acceptance criterion: old `review` and a derived document of `verify_claim` in a files library store, `verify.single@1` in a PostgreSQL graph store: after the real move the graph store holds `review`, `verify.single@1` and the record `review/1`; the library store holds no record of the graph tables and its old rows are unchanged; the report's fingerprint is the one of the library store's old rows; the derived row names `verify.single@1` (exact)
- Verified by: TC-WFM-218
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, acceptance criterion: no context graph in the store, see REQ-WFM-206; Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-230 – The trial copies both stores into one throw-away store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner runs the trial on two stores, Workflow management shall copy every record of the library store and of the graph store into one new throw-away files store, run the move there, and leave every record of both stores unchanged.
- Rationale: refines HR-001; REQ-WFM-209 for two stores; one throw-away store is enough because the move then runs as on a files installation, with the real save path and the refusal of a stored graph of the same name (REQ-WFM-208)
- Parent: HR-001
- Priority: Must
- Verification method: Test
- Acceptance criterion: the stores of TC-WFM-218: the list of entries of each store is the same before and after the trial; the report kind is `trial` with the library store's fingerprint; the throw-away store holds the graphs `review`, `verify.single@1` (exact)
- Verified by: TC-WFM-218
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, acceptance criterion: no context graph in the store, see REQ-WFM-206; Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-231 – The removal works on the library store only
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner removes the old rows on two stores, Workflow management shall remove them from the library store and leave every record of the graph store unchanged.
- Rationale: refines HR-003; REQ-WFM-213 to 215 and 228 apply to the library store, whose old rows the real-move report fingerprints; FR-57: no version of a stored graph is deleted
- Parent: HR-003
- Priority: Must
- Verification method: Test
- Acceptance criterion: after the real move of TC-WFM-218, the removal with its report removes `workflows/review` and `workflows/verify_claim` from the library store; the entries of the graph store are the same before and after (exact)
- Verified by: TC-WFM-218
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01); changed by amendment A-247 (D-583, Verify finding V-13), 2026-12-05, acceptance criterion: no context graph in the store, see REQ-WFM-206; Approved by the owner in Emacs on 2026-12-06; Verified confirmed in Emacs on 2026-12-06

### REQ-WFM-232 – Snapshots name and restore the stored graphs of the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the owner takes or restores a snapshot on two stores, Workflow management shall keep the snapshot record in the library store and take the graph items from, and save the restored versions with their `restore` records into, the graph store.
- Rationale: refines HR-008; REQ-WFM-222 to 225 for two stores; the snapshot record stays with the library (IF-203 v4), the graphs it names are where the app reads them
- Parent: HR-008
- Priority: Must
- Verification method: Test
- Acceptance criterion: a library on a files store and `g1` in two versions in a PostgreSQL graph store: the snapshot names `{graphs, g1, 2}`; after a version 3 and the restore, `g1` has version 4 in the graph store with the content of version 2 and a record `g1/4` of kind `restore`; the library store holds no record of the graph tables (exact)
- Verified by: TC-WFM-219
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)

### REQ-WFM-233 – The review seed goes into the graph store
- Level: low   Subject: TaskRuntime
- Group: TS
- Text: When the review extension seeds its graph on two stores, Workflow management shall look for the old `workflows/review` in the library store and the stored `review` in the graph store, and save the stored `review` into the graph store.
- Rationale: refines HR-010; REQ-WFM-226 for two stores; the seed is written at the first `/review` run (D-576), so the start still writes nothing into the live store
- Parent: HR-010
- Priority: Must
- Verification method: Test
- Acceptance criterion: an empty files library store and an empty PostgreSQL graph store: the seed answers true, the graph store holds `review` version 1 and the library store no graph record; a library store with the old `review`: the seed answers false and the graph store stays empty (exact)
- Verified by: TC-WFM-219
- Status: Verified
- History: G-V4.GRAPHSTORE.MIGRATION Implement, amendment A-243 (D-575, F-2), 2026-11-29, new; Approved in batch in Emacs on 2026-11-29; Verified set by the agent on the owner's word on 2026-12-01 (G-V4.GRAPHSTORE.MIGRATION verification report, re-verify of the second fix round, verdict ticked by the owner 2026-12-01)
