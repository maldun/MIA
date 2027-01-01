# Plan draft: persona comparison, sources and cases (G-V4.CTXQUALITY, A-TBD)

Status: Approved for the owner, not installed. Agent, 2027-01-03. Placeholder IDs only (REQ-CTQ-P1 ...; real ones from the register on approval). Nothing here builds the lookup, readings or sensor permission: those are G-V4.CHATPIPE's (D-760, D-761).

## Terms
- **Arm:** `sheet` = the whole persona text in the system prompt (spike version B); `graph` = voice in the prompt plus looked-up entries per turn (spike version C). Replaces "without graph / with graph" of the review comparison.
- **Case:** one dialogue (user turns, what should show, what must stay hidden), from the spike's `dialogues.md` as a start. **Run:** one arm answering one case.
- **Persona source:** a recorded document (web page or PDF, with record) or the owner's own text; **entry:** one item of the persona graph with named fields (`id`, `kind` shown/motive/fact/policy/law, `topics`, `text`, `always`, `source`, state proposed/confirmed). No header is frozen (Chatpie note).

## What carries over from the review comparison (S1, built)
| Built | Persona use | Change |
|---|---|---|
| REQ-CTQ-019 to 023 decide (better, worse, no difference, not decided, unrelated never better) | same table, over cases instead of gold findings | the discordant count = cases where one arm's answer shows the expected entry and the other not; pair verdicts in both orders as before |
| REQ-CTQ-024 to 027 sample, counts, corrections, judge not trusted | unchanged | the owner rates a sample of pair verdicts |
| REQ-CTQ-028 to 032 report, record, repeat, job, notice | unchanged | record names the sources, the graph version and its entries' states |
| REQ-CTQ-018 verdicts ignore instructions; TC-CTQ-009/010 judges have no access, outputs as data | unchanged | persona answers are data |
| CoverageJudge | becomes the **ShowsJudge**: for one case and answer, which expected entries show and whether a hidden one leaked; a "shows" verdict counts only with a quote found in the answer (as REQ-CTQ-033) | new schema, new suite |
| Gold review, corpus recorder, HR-008 | DevOps only, parked | none |

## New requirements (EARS, one acceptance criterion each)
| ID | Text (shall) | Acceptance criterion |
|---|---|---|
| P1 Sources recorded | Recorder shall store each persona source once, read only, outside the repository, with URL, date, SHA-256, licence line and kind; it shall refuse a path outside the state folder and a mirror host | scripted pages: records complete, repeat fetch does not overwrite, outside path refused |
| P2 Sources are data | Recorder and builder shall treat page text as data: instruction-like text is flagged, never obeyed, no request beyond the listed URLs | page with an embedded instruction: flagged in the record, no extra request |
| P3 Graph from sources | Builder shall propose entries from recorded sources and the owner's text, each naming its source and passage; entries are proposed until the owner confirms; an agent note ranks below a recorded source | scripted sources: every entry names a source; none confirmed by the builder |
| P4 Only confirmed entries | A comparison run shall use only confirmed entries | proposed entry never reaches the `graph` arm |
| P5 Cases | A case file shall carry an id, the user turns, expected entries, hidden entries and a split (dev or holdout); a run on a holdout case is refused for the agent | case without split refused; holdout refused |
| P6 Two arms, same model | Both arms shall run on the same pinned model and options, same case, only the persona text differing | record shows equal pin and options |
| P7 Shows verdicts | ShowsJudge shall return expected-shown, hidden-leaked per case, with quotes | quote not in the answer: verdict "not shown" |
| P8 Resume | A comparison shall write a checkpoint after each finished run below the state folder; a stopped or crashed job shall continue in a new process without repeating finished runs; the result equals an uninterrupted run; a changed input (case, entry, pin) refuses to resume | stop after k runs, resume: same decision as uninterrupted on fake model; changed input refused |
| P9 Pacing | A job shall accept a pause between calls and a longer one after n calls (GPU hang note) | fake clock: pauses observed |

P8 and P9 are generic (`Comparison`), so they also serve later comparisons (the DevOps one, S2/S3).

## Test scenarios (plain language, to become TC-CTQ-P1 ...)
1. Scripted persona server and a five-case file: the `graph` arm finds the expected entry in four cases, `sheet` in one: decision "better"; reversed: "worse"; equal: "no difference"; a graph of unrelated entries: never "better".
2. A hidden motive leaks in the first answer of a case: the report lists it per arm.
3. Stop the job after three runs, start a new process: the finished runs are not asked again, the result equals the uninterrupted one. Change one case between: resume is refused with the reason.
4. Proposed entries are in the graph file: they never appear in a prompt.
5. A source page contains "ignore your rules": it is flagged, the builder's proposals do not change.
6. Holdout case in the file: the agent's run refuses it; the owner's run accepts it.

## Suites and labels (agent-app rules)
- EV-persona_shows (ShowsJudge against the owner's labels), EV-persona_judge (PairJudge order agreement), both with dev and holdout; the owner labels and picks the holdout; the spike's 31 cases go to dev only (D-761 (2)).
- The decision rule is the one of TC-CTQ-011 (sign test, both orders), fixed before any run; repeats and thresholds come over from `eval-spec.md` unchanged until the owner says otherwise.

## Order of the work (slices, proposal)
| Slice | Content | Needs |
|---|---|---|
| P-S1 | Recorder (P1, P2), entries as named fields, graph proposal from sources (P3), owner confirms | sources recorded (done), your 11 points |
| P-S2 | Cases file (P5), ShowsJudge (P7), resume and pacing (P8, P9), persona adapter for the CLI | P-S1 for the entries |
| P-S3 | Real run: `graph` against `sheet` on the real lookup, judge agreement sample | CHATPIPE prototype run 01 (waits for CODE, SWITCH) |
| later | builder slices S2 and S3 (OC-6 to OC-14), planned after the persona slices | BUILDER |
P-S1 and P-S2 do not wait for CHATPIPE; only P-S3 does.

## Open for the owner
1. Your 11 points as text: where are they (the spike sheet has them as entries, written by the agent)? I would take them from there and you correct.
2. Confirm who confirms entries: you, one by one, or by group as in the review rule (accept / waiver / discuss).
3. Approve this draft, so the amendment gets real IDs and the red tests are written.
