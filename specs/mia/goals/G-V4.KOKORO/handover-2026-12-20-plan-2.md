# Handover G-V4.KOKORO, Plan phase, 2026-12-20 (second of the day)

For a fresh session. Worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-kokoro`, branch `goal/v4.kokoro` (only the owner pushes: `git push -4`). This file replaces `handover-2026-12-20-plan.md`. Read first: `CLAUDE.md`, the memory index, `goal.md`, `plan.md`, `requirements.md`, `test-spec.md`, `test-requirements.md`, and the notes `specs/mia/amendments/A-328-note.md`, `A-350-note.md`, `A-351-note.md`.

## State (last commit `66c4c419`, all committed, nothing pushed; tag `plan-baseline-kokoro` local)
| Item | State |
|---|---|
| A-350 (TC-KOK-015, quality gate) | installed `ceca2206`: the configuration test green, the gate test red "the package mia_kokoro does not exist yet (FOLDER T-11)"; after FOLDER red only on `audit` until the dependency goal moves Flask, lxml, requests |
| The cut | owner 2026-12-20: G-V4.CTXQUALITY, G-V4.GRAPHAPI.CODE and G-V4.GRAPHAPI.SWITCH come after KOKORO (early phases, none implemented; CTXQUALITY uses the separated core as its benchmark). `goal/v4` merged into this branch at `3f70ca7c`: that merge is the cut. Recorded in `goal.md` (Depends on) and `plan.md` (Before T-00). The parent's `specs/mia/goals/G-V4/goal.md` on `goal/v4` still says "after all but CHATPIPE": that line's file, not edited here |
| A-351 (OC-1 references) | installed `fe173cc0`, recorded at `23ba4011`: `tests/helpers/kokoro_corpus.py`, `tests/helpers/kokoro_refs/` (references.json, golden-store.tar), `tests/acceptance/kokoro/test_kokoro_references.py` (TC-KOK-010, 011, 017): **green**, about 30 s; must stay green after every task. Tool `tools/record_kokoro_references.py` (not protected) |
| Living store copy | `~/mia-kokoro-ref/live-store.tar` (read-only, sha256 `28b378e2…dedba6`, from volume `mia-live-data-3f287b58-20261219-234201`): keep until REPO's Verify; the checks refuse another copy |
| Plan gate | **done**: `plan.md` Approved by the owner (`e297569b`, tag `plan-baseline-kokoro`); parent goal Agreed; split ticked in the Agreement table (`6698df8c`); subgoal records `G-V4.KOKORO.SEAMS`, `.FOLDER`, `.REPO` written (`58eb935a`) and Agreed by the owner with `requirement-agree-goal` (`66c4c419`) |
| `plan.md` | Approved: T-00 foundation slice and relax checkpoint (M52), SEAMS T-01..T-06, FOLDER T-11..T-18 (T-18 = description and FOLDER's closing checks), REPO T-21..T-23 provisional; every REQ-KOK in a task; TC-KOK-014, 019 are Verify's |
| Other KOKORO checks | red as in `plan.md` "State at the red commit"; contract suites IF-406..410 mock sides green, real sides skipped; IF-411 skipped without `MIA_TEST_DATABASE_URL` |

## Next (in this order)
1. **Implement of G-V4.KOKORO.SEAMS, T-00** (foundation slice, a fresh session on Sonnet: `implement-phase`, `mia-implementer` with a full brief): cut `goal/v4.kokoro.seams` from `goal/v4.kokoro` in a worktree of its own; rebase the prototype's seams (`prototype/g-v4.kokoro` at `47fc9b3b`; `graph_api_v2.py` by hand) as one commit "prototype: seams of round 01 (working)"; run the fixed set (REQ-KOK-005: TC-KOK-001; REQ-KOK-014: TC-IF-407-03, TC-KOK-002), the A-351 checks (`tests/acceptance/kokoro/test_kokoro_references.py`, must stay green) and the root suite; then the relax checkpoint with the owner (one batch).
2. T-01 to T-06 as in `plan.md`; the D numbers of 2026-12-14 are needed before T-02.
3. Checks written later, each its own amendment (A-352 onwards, block A-350..359): TC-KOK-008 before T-15, TC-KOK-009 before T-18, TC-KOK-013 during T-18, TC-KOK-016 at REPO.

## Owner-side open items (do not do them)
- DEP-6: the `my-claude-skills` commit (installed skills have no git data; fingerprints in `plan.md`).
- A new D block; decisions waiting for D numbers: 2026-12-14 (notice bus, `AccessCheck` object, `trusted_code`: needed before T-02), 2026-12-19 (TC-KOK-012 reading, binding policy, REQ-KOK-005/014 fixed, pip-audit scope, no jscpd, audit stays red), 2026-12-20 (the cut and the three goals after KOKORO, the living store copy by the agent, hash-only reference, A-350..359 block).
- `Status:` of `test-spec.md` and `test-requirements.md`; the four A-328 files into the protected set; `decomposition.yaml` entries for IF-406..411 (now or at REPO).
- The dependency goal must move Flask 3.1.0, lxml 5.3.0, requests 2.32.3 before KOKORO's Verify.

## Facts that bit this session
- **ID register:** A-329 was refused (the old handover named it, so the block A-320..329 counted as used up). The owner first named A-340..349, which is CTXQUALITY's (D-1000): always `id_registry.py check` a number the owner gives. KOKORO's block now A-350..359 (registered); A-350, A-351 used.
- **Protected drafts:** the deny rules on `tests/acceptance/**` and `tests/helpers/**` also match `specs/mia/amendments/A-nnn/tests/...` and even block `sed` reads there (use `grep -A` or Read). Stage drafts in the scratchpad and hand the owner one `! bash <script>` line that copies them and runs the apply script (memory "patches as one-line scripts"); check the script's syntax first.
- **`kokoro_core.REPO`** walks up from the helper until it finds `storage.py`: a test copy outside a repository loops forever. Validate drafts on a `git archive HEAD` export with the drafts laid over it.
- **Prompts live in `library/nodes/view.*/N.json`**, not in the body of `skills/*.md`: a planted defect in a skill file's body changes nothing.
- MIA runs converted skills only with conversion records (`conversion_dir`); the living store has 5 (`conversion/`); the corpus runs each skill both ways.
- Shared Ollama: before a real model run, `ListAgents` and a message (another session runs CTXQUALITY spikes). KOKORO's checks so far need no model.
- **Sign-off forms:** write sign-off elements as the requirement-mode template does, so the owner signs by command: a goal heading with `- Status: Proposed` and `- History: –` (`M-x requirement-agree-goal`), label lines `- Accepted by: –` / `Decided by: –` (`M-x requirement-sign`). A table box with a name in it (`[ ] Stefan Reiterer (owner)`) is refused by `requirement-sign` when the Emacs `requirement-sign-name` differs (it does): the owner had to tick the Agreement boxes by hand.
- Commits: trailer `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` (or the model of the session); name the paths in every `git add`.
