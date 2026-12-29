#!/usr/bin/env bash
# Amendment A-252 (G-V4.REPLAY, D-848, FB-016; specs/mia/amendments/A-252-note.md): End goes to the last step and stays in the playback.
# Changes four installed files from specs/mia/amendments/A-252/:
#   specs/mia/goals/G-V4.REPLAY/requirements.md   (REQ-GA-102, 124, 126)
#   specs/mia/goals/G-V4.REPLAY/test-spec.md      (TC-GA-084, 101, 103)
#   tests/acceptance/graph_replay_page.test.mjs, tests/acceptance/test_graph_replay_browser.py   (protected; TC-GA-084, 100, 101)
# INSTALL IT ON THE LINE OF WORK goal/v4.replay.
#   bash tools/apply_amendment_a252.sh             look: show the diff (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a252.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-252
G=specs/mia/goals/G-V4.REPLAY
. tools/amendment_lib.sh
amendment_args "$@"
copy "$A/$G/requirements.md" "$G/requirements.md"
copy "$A/$G/test-spec.md" "$G/test-spec.md"
copy "$A/tests/acceptance/graph_replay_page.test.mjs" tests/acceptance/graph_replay_page.test.mjs
copy "$A/tests/acceptance/test_graph_replay_browser.py" tests/acceptance/test_graph_replay_browser.py
finish
