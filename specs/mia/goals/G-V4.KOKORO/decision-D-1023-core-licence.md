# D-1023 (draft for the owner, 2026-12-21): the core is licensed MPL-2.0, MIA stays GPL-3.0-or-later

Status: DECIDED by the owner 2026-12-21 (signed below). Applied: review-log row D-1023, CON-1 and Sharing in the high-level spec, licence lines of the KOKORO top-level spec. Headers and `mia_kokoro/LICENSE` applied 2026-12-21 (owner asked to do it at once, not at T-18); `tools/check_licence_headers.py` and `tests/test_licence_headers.py` keep it so: every file that moves into the package in T-13 to T-17 must get the header (`python3 tools/check_licence_headers.py --fix`).

## Question
CON-1 and the top-level spec of KOKORO say the core inherits GPL-3.0-or-later. Other projects of the owner should be able to use the core without becoming GPL-3. Which licence for `mia_kokoro/`?

## Options considered (general licensing knowledge, not legal advice)
| Option | Other projects | MIA (GPL-3) | Note |
|---|---|---|---|
| GPL-3.0-or-later (today) | must be GPL-3 when they ship it | fine | blocks the goal |
| LGPL-3.0 | can keep their licence when they import it | fine | copyleft on the library as a unit; users must be able to replace it; the unit has to be defined |
| **MPL-2.0** | can keep their licence; files they take stay MPL, changes to those files are published | fine (MPL-2.0 names GPL as a secondary licence) | copyleft per file; no replacement rule; the file layout of FOLDER is the boundary |
| Permissive (MIT, Apache-2.0) | free | fine | no protection for changes to the core |

## Decision proposed
1. Every file of `mia_kokoro/` (and the later repository MIA-Kokoro) is licensed MPL-2.0. The root stand-ins and all other MIA files stay GPL-3.0-or-later. A file never mixes both.
2. Each file in `mia_kokoro/` starts with `# SPDX-License-Identifier: MPL-2.0`; the folder has a `LICENSE` with the MPL-2.0 text. MIA's `LICENSE` stays GPL-3.0.
3. Timing: at the end of FOLDER (T-18), when the file set is stable, in one pass with a check (every file of the package has the header, no file of MIA outside has it). The licence of the stage-2 repository is MPL-2.0 from its first commit.
4. CON-1 and the KOKORO top-level spec (lines "Free, local, licence GPL-3.0-or-later" and "Sharing") change to: MIA GPL-3.0-or-later; the core MPL-2.0.

## Basis (facts checked 2026-12-21)
- Dependencies of the core's closure: jsonschema, referencing, PyYAML (MIT), networkx (BSD-3), ollama (MIT), pypdf (BSD-3), requests (Apache-2.0), psycopg (LGPL-3.0-only, optional backend, imported as a library). No GPL dependency. `kokoro-onnx` 0.6.1 is MIT (licence file read); `phonemizer`, `praat-parselmouth` (GPL-3+) and the bundled espeak-ng (GPL-3-or-later per upstream) are used only by MIA's `speak.py` and `voice_effects.py`, which the core never imports (TC-KOK-006).
- Kokoro-82M weights: Apache-2.0 (model card). Not part of the core.
- VitaminC (CC BY-SA 3.0, Wikipedia terms) stays out of git (`.gitignore`, `tools/make_external_suite.py`, HLS risk line); not part of the core. Two untracked result files `eval/baselines/verdicts_vitaminc__*__devsample.jsonl` exist: do not commit them (own point below).
- Not checked: the espeak-ng `COPYING` text itself, the origin of the Kokoro weights file in MIA's deployment, and legal review.

## Conditions that must hold before the change is made (owner confirms)
- The owner holds the copyright of all code in `mia_kokoro/` (no outside contributions, no copied code of other licences). Open: owner's confirmation.
- No file of the core contains or imports GPL-only code. Checked by the import scan; add a licence line to TC-KOK-008's list? (a later amendment, owner decides).

## Follow-ups if approved (each its own step, none started)
1. Row D-1023 in `specs/mia/review-log.md` (text of this record).
2. Edit CON-1 (`specs/mia/high-level-spec.md`), `top-level-spec.md` and the Sharing paragraph; HLS 3.6 note.
3. A tool `tools/check_licence_headers.py` (non-protected) and, in T-18, the header pass over `mia_kokoro/`; a protected check for it would be an amendment (TC-KOK-... , A block of the owner).
4. `.gitignore` line for `eval/baselines/verdicts_vitaminc*`.

## Owner's decision
- [X] MPL-2.0 for the core as proposed
- [ ] other: ______
Accepted by: Mal'Dun Finsterschreck, 2026-12-21
