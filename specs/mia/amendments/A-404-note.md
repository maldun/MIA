# A-404: TLS outcome for creating a graph (G-V4.EDIT, FR-68; G-V4.CTXQUALITY slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Draft file: `specs/mia/amendments/A-404/top-level-spec.md`; installer: `tools/apply_amendment_a404.sh`.

## Amendment A-404 (proposed 2026-12-29): creating a graph is an outcome of the general editor (FR-68)

Sign with: M-x requirement-sign
- Found in: FB-024 (no way to create a graph); triage D-1080, owner's answers of 2026-12-29 (limits are options with defaults, D-1083).
- Problem: the technology-independent TLS of G-V4 has no outcome for making a new graph. FR-68 of G-V4.EDIT (the general editor, any kind that may be changed) says add, remove and change steps, not create the graph itself. The locked text of FR-22 stays as legacy (D-362), so it is not amended.
- Decision: FR-68 of `specs/mia/goals/G-V4.EDIT/top-level-spec.md` gets a second outcome line "(creating a graph, A-404)": the owner creates an empty graph of an editable kind as version 1, with the first version in the record; refusals (not the owner, ID in use, ID empty, not a text, too long or not one name, kind not editable, empty graph breaks a rule of its kind) name the reason and change nothing; the ID limit (64), the name limit (50, `char_limit_ctx_name`, D-1083) and the document reading time (120 s, `reader_docling_seconds`) are options of the owner with these defaults, not fixed in the program. The outcome names no route, file or option.
- Kind: amendment (TLS outcome; the requirement text of FR-68 and its first outcome do not change)
- Change of the fixed set (M52): none
- Status: proposed
- Follows with: REQ-API-105 to 112, REQ-GA-212 to 214 (CTXQUALITY `requirements.md`) as the lower-level requirements; the contract change is A-400.
- Decided by: Mal'Dun Finsterschreck
- Date: 2026-12-29

## What it changes
1. `specs/mia/goals/G-V4.EDIT/top-level-spec.md`: one added outcome line under FR-68. Nothing else in the file changes (the Status line is not touched).

## Not in it
- `specs/mia/goals/G-V4/top-level-spec.md` is generated from the subgoal specs ("Do not edit", PT9 fingerprint, `rounds/02/run.md`). It is not changed here; see the open questions.

## Open for the owner
- FR-68 or a new FR: the draft uses FR-68 so that no ID is needed. A new FR number would come from the register.
- The aggregate `goals/G-V4/top-level-spec.md`: regenerate it and add a fingerprint row, or leave it as the record of run 1?
- The line "Amended ..." of the EDIT Status line is not written; the owner decides whether it gets one.
- Should the document reading time (a CTXQUALITY setting) be named in an editor outcome at all? It is in the draft because the brief listed it with the other limits; it can be dropped.

## Install
Look: `bash tools/apply_amendment_a404.sh`. Install: `bash tools/apply_amendment_a404.sh --do`.
