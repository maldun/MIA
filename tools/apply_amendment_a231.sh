#!/usr/bin/env bash
# Amendment A-231 (G-V4.CONTEXT Verify V-1, D-860; note specs/mia/amendments/A-231-note.md): TC-GTB-068 gets a case for the `to` end of a relation
# (`about` allowing `from` topic and only `to` claim, used from topic to topic, names e1), so the check fails when the relation rule stops judging
# a relation's `to` end. One protected file: tests/acceptance/test_context_rule_set.py. Draft in specs/mia/amendments/A-231/.
# REQ-GTB-072's criterion and TC-GTB-068's row and scenario are not protected and are changed in place (Draft until the owner approves).
# INSTALL IT ON THE LINE OF WORK goal/v4.context, with the note's box ticked.
#   bash tools/apply_amendment_a231.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a231.sh --report   install on a scratch copy of this checkout (tracked and new files, in a temporary folder),
#                                                 run the changed check and the planted defect there, print the summary, remove the copy;
#                                                 this checkout is not changed
#   bash tools/apply_amendment_a231.sh --do       install, then run the same checks; commit afterwards as "plan: A-231 installed (TC-GTB-068 checks the relation's to end)"
set -eu
cd "$(dirname "$0")/.."
PY=${MIA_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}

checks() {
    echo
    echo "== TC-GTB-063 to 069 and the IF-301 v6 suite (expected: all green on today's code)"
    for f in tests/acceptance/test_context_rule_set.py tests/acceptance/contract/test_if_301_v6_context.py; do
        printf '%-58s ' "$f"; "$PY" "$f" 2>&1 | grep -E '^(FAIL|ERROR):|^(OK|FAILED)|^Ran ' | sed -E 's/ \(__main__[^)]*\)//' | tr '\n' ' '; echo
    done
    echo
    echo "== the planted defect of A-231, the relation rule without its to end (expected: caught by TC-GTB-068; the file restored by the tool)"
    "$PY" tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/a231-defects.json --python "$PY" || true
    echo
    echo "== TR-CONTEXT-007's ten defects (expected: all caught, as before A-231)"
    "$PY" tools/plant_defects.py specs/mia/goals/G-V4.CONTEXT/tr-context-007-defects.json --python "$PY" | tail -12 || true
}

if [ "${1:-}" = "--report" ]; then
    scratch=$(mktemp -d)
    trap 'rm -rf "$scratch"' EXIT
    # tracked and new files of this checkout, as tools/smoke_in_stack.sh exports them (no .env)
    git ls-files -z -co --exclude-standard | while IFS= read -r -d '' f; do
        [ -f "$f" ] && [ "${f##*/}" != .env ] && printf '%s\0' "$f"
    done | tar --null -T - -cf - | tar -xf - -C "$scratch"
    echo "scratch copy: $scratch (removed at the end)"
    (cd "$scratch" && bash tools/apply_amendment_a231.sh --do >/dev/null && echo "installed on the scratch copy" && checks)
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-231

copy "$A/tests/acceptance/test_context_rule_set.py" tests/acceptance/test_context_rule_set.py
finish

[ "$do_it" = 1 ] && checks
exit 0
