#!/usr/bin/env bash
# Amendment A-303 (G-V4.BUILDER, 2026-12-01, T-08, D-942): the proposed mark is {run, document, sha256, passages, original} as
# context_builder.saved_version writes it (the glossary and the editor helper said hash and passage); the build part sits in the editor's
# actions row, not the session's side panel (page-interface-note.md). The editor tests TC-GA-200 to 207 keep their assertions.
# Drafts in specs/mia/amendments/A-303/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a303.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a303.sh --do      install and run the editor tests
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-303
G=specs/mia/goals/G-V4.BUILDER

copy "$A/tests/helpers/builder_editor_page.mjs" tests/helpers/builder_editor_page.mjs
copy "$A/$G/requirements.md" $G/requirements.md
copy "$A/$G/page-interface-note.md" $G/page-interface-note.md
finish

echo
echo "== builder_edit_page.test.mjs"
node --test tests/acceptance/builder_edit_page.test.mjs 2>&1 | grep -E "^# (tests|pass|fail)"
