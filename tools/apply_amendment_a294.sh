#!/usr/bin/env bash
# Amendment A-294 (G-V4.BUILDER, 2026-12-01): the red node checks of the editor's additions, TC-GA-200 to 207 (REQ-GA-200 to 208), with their helper
# (the page over the IF-104 v3 and IF-106 JavaScript mocks). TC-CGB-050 (a workflow with the read stage) is not in this draft: the signature of
# `code.read_context` is not fixed before T-05.
# Drafts in specs/mia/amendments/A-294/. INSTALL IT ON THE LINE OF WORK goal/v4.builder.
#   bash tools/apply_amendment_a294.sh           show the diff (changes nothing)
#   bash tools/apply_amendment_a294.sh --do      install and run the new node test (red until T-08)
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-294

copy "$A/tests/helpers/builder_editor_page.mjs" tests/helpers/builder_editor_page.mjs
copy "$A/tests/acceptance/builder_edit_page.test.mjs" tests/acceptance/builder_edit_page.test.mjs
finish

echo
echo "== builder_edit_page.test.mjs (red until T-08: every test names the hook the page lacks)"
node --test tests/acceptance/builder_edit_page.test.mjs 2>&1 | grep -E "^# (tests|pass|fail)"
