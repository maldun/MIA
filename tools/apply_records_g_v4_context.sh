#!/usr/bin/env bash
# Approval records of G-V4.CONTEXT brought up to the owner's acts (Commit phase, 2026-11-30; merge-request.md "What the owner does by hand").
# Record lines only, nothing decided here: every line names an approval or install the owner already made.
# 1. Status lines of the amendment notes A-225, A-227 to A-231 ("drafted, for the owner's approval" although approved and installed).
# 2. Header Status lines of CONTEXT's plan.md, test-spec.md and the protected test-requirements.md ("Draft" although approved).
# 3. TR-CONTEXT-008 in the staged root file of tools/apply_merge_g_v4_context.sh: the approved texts of A-227 and A-230 written as one `Text`,
#    the text in force until A-227 dropped, a History note. Run this script BEFORE apply_merge_g_v4_context.sh --do.
# Drafts in specs/mia/amendments/merge-g-v4-context/records/.
#   bash tools/apply_records_g_v4_context.sh           show the diff (changes nothing); add --report for the readable form
#   bash tools/apply_records_g_v4_context.sh --do      write; commit afterwards with the paths this script names
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
R=specs/mia/amendments/merge-g-v4-context/records
for f in specs/mia/amendments/A-225-note.md specs/mia/amendments/A-227-note.md specs/mia/amendments/A-228-note.md \
         specs/mia/amendments/A-229-note.md specs/mia/amendments/A-230-note.md specs/mia/amendments/A-231-note.md \
         specs/mia/goals/G-V4.CONTEXT/plan.md specs/mia/goals/G-V4.CONTEXT/test-spec.md specs/mia/goals/G-V4.CONTEXT/test-requirements.md; do
    copy "$R/$f" "$f"
done
copy "$R/test-requirements-staged.md" specs/mia/amendments/merge-g-v4-context/specs/mia/test-requirements.md
finish
