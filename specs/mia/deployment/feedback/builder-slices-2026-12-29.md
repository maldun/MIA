# G-V4.BUILDER feedback slices, 2026-12-29

- Protocol: `specs/mia/deployment/feedback/builder-slices-protocol.md`
- Deployment: living MVP `mia-live` (dev+bd086898), image `localhost/mia:dev-bd086898`, copy volume `mia-live-data-bd086898-20261228-153434`, core `mia_kokoro` `7cf20eb`, MP-light `gemma4:12b-it-qat`
- Tester: the owner; graph `tester1` (empty context graph made by the agent in the copy volume, see FB-024)

## Slice 1: building (OC-1)

| Document | Saved | Refused | Time |
|---|---|---|---|
| Prompt_injection.txt | 142 | 9 | about 3:34 |
| Peer_review.txt | 70 | 1 | about 1:44 |
| Citation.txt | 87 | 3 | about 2:07 |
| arxiv_2005.11401.txt | 13 | 0 | short |

No limit was hit. Graph after the four builds: 221 items, 108 relations, 115 components (66 single items, largest 11), no duplicate names.

- Q1 (proposed items recognisable): yes, they are dashed.
- Q2 (refusals): look right (strict quote rule, REQ-CGB-017).
- Q3 (instruction-like text): missing: Prompt_injection.txt quotes "Ignore the above directions" (line 14) and nothing was flagged → FB-026.
- Further: no way to create a graph → FB-024; the limits cannot be set → FB-025; labels show ids, "proposed" reads as a kind, no relation names → FB-027; unconnected parts are correct by design, navigation should come from a source-link layer → FB-028.

## Slice 2: the editor (OC-2, OC-3)

- Step 1: editing works (the owner renamed an item through the form). In edit mode steps and the view cannot be dragged → FB-029. The "comes with G-V4.EDIT" line made the owner think editing was missing → FB-031.
- Steps 2 to 4 (marks after confirming, "Build from file" in the editor, a workflow with a read stage): not reported separately.
- Q4 (confirming fast enough): "fine, I guess"; no number of items per minute given.
- Q5 (source and original enough): "fine, I guess".
- Q6 (surprises, wanted before daily use): "One should see the name instead of the identifier; it is not really human navigable that way." → FB-027 (confirmed).
- From the stored graph: relation names are long sentence fragments → FB-030.

All FB items go to G-V4.CTXQUALITY (FB-024 to FB-028 decided by the owner; FB-029 to FB-031 too, decided 2026-12-29).
