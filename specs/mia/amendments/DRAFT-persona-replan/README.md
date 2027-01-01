# DRAFT: replan of G-V4.CTXQUALITY around the persona graph (A-TBD)

Status: draft, not installed. Nothing in `goal.md`, `requirements.md` or the tests has changed. No IDs reserved; real ones come on approval. Drafted by the agent, 2027-01-02, from the owner's answers of that day.

## Why
The DevOps review comparison measures a graph whose gain nobody could show. The persona spikes did show one: version C (graph lookup) against version B (whole sheet in the prompt), same 12B model, 20 / 3 / 8 over 31 cases, 90 %, p = 0.0005 (`spikes/persona/result-same-model.md`). The owner therefore wants the persona graph as the goal's subject.

## Decided (owner, 2027-01-02)
1. N-4.3 re-uses the comparison of the persona spike (C against B, cases from `spikes/persona/dialogues.md`, blind reading). The owner thinks it is enough; a new judge harness is not the first need.
2. What is needed now are the documents the persona graph is drawn from.
3. The persona graph and its lookup are slices of this goal (no own goal).
4. Nothing in the goal text or requirements changes until the owner approves this draft.
5. A long real run must be stoppable and resumable (owner, same day).
6. Sources may come from the web (owner, 2027-01-02). Web text is untrusted data: recorded once by a script below `~/.local/state/mia-live/`, each with URL, date and SHA-256, never in the repo; the licence of each source is noted in its record.
7. The judged comparison stays on top of the blind reading.
8. OC-6 to OC-14 (builder S2/S3) stay in the goal and are planned after the persona slices (owner, 2027-01-02, after the Chatpie session's note that G-V4 finishes with all its goals).
9. `DRAFT-two-graph-comparison` is superseded by this draft.

## Effect on what is built
| Built (S1, T-S1-01 to 06, 17 acceptance checks green) | Persona |
|---|---|
| `Comparison` (runs first, judge after; sign test; pair verdicts in both orders), `PairJudge`, sample, agreement, report, CLI | generic; can compare "B against C" per dialogue case. Kept, used only if the owner wants the judged form on top of the spike's blind reading |
| `CoverageJudge`, gold review rules (HR-008), corpus recorder, amaro-2025 gold list | DevOps only. Parked, not deleted |

Open for the owner: whether the judged comparison is needed at all, or the blind reading (spike) is the N-4.3 measure and S1's harness stays unused. The agent recommends keeping it: it is built, tested, and gives a repeatable, resumable run.

## Proposed changes (placeholders)
- `goal.md`: OC-1 to OC-5 and OC-15 re-worded from "review with and without graph" to "persona answer with graph lookup against whole sheet"; OC-6 to OC-14 (builder S2/S3 for field papers) stay only if still wanted, else move to a later goal.
- New requirement groups (low level, EARS, one criterion each), all TBD:
  - PersonaSource: the graph is built from named source documents, each with its origin and the owner's confirmation; the agent never writes a sheet as the only source.
  - PersonaLookup: owned by G-V4.CHATPIPE (FR-148, FR-149). CTXQUALITY gets it as the "with graph" arm.
  - Sensor permission: owned by G-V4.CHATPIPE (hwmon read only, prototype run 01); CTXQUALITY only reads its result.
  - Comparison of persona cases: C against B, both orders, repeats, sign test (carries over from REQ-CTQ-021 to 033).
  - Resume: a checkpoint per finished answer below `~/.local/state/mia-live/`, a stopped run continues in a new process and gives the same result as an uninterrupted one.
- Tests: new red acceptance tests for the above, written in Plan, installed by the owner. The DevOps `test_review_comparison_*` stay as they are.
- Eval suites: persona cases labelled by the owner (TR-CTQ-007 style); holdout chosen by the owner; `eval/` is the owner's to place.

## Task split (proposal)
| Task | Content |
|---|---|
| P-1 | Owner names the source documents for the persona (see below) |
| P-2 | Plan: requirements, threat-model entry for sensor reads, test scenarios, red tests (owner installs) |
| P-3 | Resume/checkpoint in `Comparison` (generic) |
| P-4 | ~~Persona lookup as a product part~~ moved to G-V4.CHATPIPE (D-758, D-761, prototype run 01); CTXQUALITY measures it |
| P-5 | Persona comparison adapter and CLI `run` for dialogue cases |
| P-6 | Eval suites, labelled by the owner |
| P-7 | Real runs: C against B, judge agreement on the owner's sample, in blocks with pauses (GPU hang note, `ListAgents` first) |

## Order with G-V4.CHATPIPE (owner, 2027-01-02)
CHATPIPE builds its prototype before CTXQUALITY. One persona graph then serves both goals:
- **CHATPIPE owns** the runtime: lookup, live readings, sensor permission, the chat graph.
- **CTXQUALITY owns** the content and its measure: the recorded source documents (`persona-sources/`), building the graph from them, the judged comparison of "graph lookup" against "whole sheet" (the S1 harness), the eval cases and the owner's agreement sample.
- To settle with the CHATPIPE session: who builds the graph from the sources (the spike sheet `mia.md` was written by the agent; the new one should come from the recorded documents and the owner's 11 points), and which file format the lookup reads. The CHATPIPE goal text (D-761 (2)) says spike cases go to the dev split only and the owner picks a fresh holdout; the same cases serve this comparison.
- Settled by the owner 2027-01-02: D-757 stands, the persona part is not exempt; overlap is done in whichever goal is ready first. The earlier note says CHATPIPE waits for BUILDER, GRAPHAPI.CODE and GRAPHAPI.SWITCH (D-757). Whether the persona part of its prototype is exempt is the owner's call.

## Reply of the Chatpie session (2027-01-02; its own view, not confirmed by the owner there)
- Split fits its plan. D-757 stands; its prototype run 01 is authorized but waits for CODE (at its merge with goal/v4) and SWITCH (not planned yet). So the measure on the real lookup is some way off; sources and cases do not have to wait.
- **Format:** the target is a stored context graph in MIA's graph store (the form of CONTEXT and BUILDER: header with categories and relations, steps, connections, proposed/confirmed state), not the `mia.md` style. Not fixed: how the spike's extras are stored (topic words per entry, kind shown/motive/fact/policy/law, the `[always]` mark, the "why" of a link). Until then keep them as named fields per entry and do not freeze a header. `mia.md` and its 31 cases may serve its prototype run 01 as a start.
- **Built/decided:** nothing of the product lookup exists, only the spike. Decided there: D-761 (3) topic words, nearest entries by embedding, one link step; D-760 (4) a trusted MIA function node reads fixed sensor files (TB-machine); D-761 (1) persona comes after slice 1. Open: token budget of the notes, embedding model on the shared server. CTXQUALITY must not build lookup, readings or sensor permission.
- **OC-6 to OC-14:** on 2027-01-02 the owner told that session G-V4 is to be finished with all its goals ("they are all connected"). "For reference, not planned now" above may therefore be wrong; to be settled with the owner.

## Still open
- **Which web pages.** The agent proposes a candidate list per point of the sheet (Ene / Mekakucity Actors, BattleTech and mechs, fan, cooling and motherboard facts, Python, math), each with URL and licence; the owner picks. Nothing is fetched before that.

## Installed (2027-01-02, after the owner's "approved")
IDs from the register: A-415, D-1096, HR-032 to HR-034, REQ-CTQ-057 to REQ-CTQ-065 (group PE), TC-CTQ-029 to TC-CTQ-034, TR-CTQ-028 to TR-CTQ-033, OC-16 (register: OC-016), EV-persona_shows (no register kind).
Changed files in `specs/mia/goals/G-V4.CTXQUALITY/`: `high-level-spec.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, `goal.md`. All new items are `Status: Draft`; the owner signs them in groups (PE group). Not changed: `architecture.sysml` (the older CTQ requirements are not in it either; a PersonaComparison part is a follow-up), `eval-spec.md` and `eval/` (owner's), `tests/` (red tests come next), `deferred.md`, `decomposition.yaml`, `stages.yaml`.
The document keeps its name DRAFT-... until the owner renames or removes it; the plan-draft.md Status line is the owner's.
