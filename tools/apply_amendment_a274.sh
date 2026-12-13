#!/usr/bin/env bash
# Amendment A-274 (G-V4.EDITPLUS; specs/mia/amendments/A-274-note.md): SMOKE-EDITPLUS-001 keeps one backend for the live store while the database
# answers (as web_app's _LiveStore does) and drops mia_smoke WITH (FORCE), so the run reaches its results and cleans up (TR-EDITPLUS-008):
#   tests/smoke/smoke_editplus.py
# Every other line of the file stays as it is. Staged copy: specs/mia/amendments/A-274/<path>.
#   bash tools/apply_amendment_a274.sh             look: show the diff of the file (changes nothing); --report readable form, --full uncut
#   bash tools/apply_amendment_a274.sh --checks    run the smoke on a scratch copy of HEAD with the draft installed (needs the stack network mia_default,
#                                                  the image $MIA_IMAGE and the stack's database up; changes nothing here; the old file is run too)
#   bash tools/apply_amendment_a274.sh --do        install
set -eu
cd "$(dirname "$0")/.."
A=specs/mia/amendments/A-274
FILES="tests/smoke/smoke_editplus.py"
IMAGE=${MIA_IMAGE:-localhost/mia:dev-7387efc4}

if [ "${1:-}" = "--checks" ]; then
    here=$PWD
    scratch=$(mktemp -d "${TMPDIR:-/tmp}/a274-checks-XXXXXX")
    trap 'rm -rf "$scratch"' EXIT
    git archive HEAD | tar -x -C "$scratch"
    git -C "$scratch" init -q
    echo "scratch copy of HEAD: $scratch (removed at the end)"
    echo "-- with the file as installed (shows the finding: the drop fails)"
    (cd "$scratch" && bash tools/smoke_in_stack.sh --image "$IMAGE" --env-file "$here/deploy/.env" tests/smoke/smoke_editplus.py 2>&1 | tail -5) || true
    # the installed file leaves mia_smoke behind (the finding); the throw-away database is dropped by name before the draft runs
    podman exec "${MIA_DB_CONTAINER:-mia_db_1}" sh -c 'psql -U "$POSTGRES_USER" -d postgres -c "DROP DATABASE IF EXISTS mia_smoke WITH (FORCE)"' >/dev/null
    for f in $FILES; do cp "$A/$f" "$scratch/$f"; done
    echo "-- with the draft"
    (cd "$scratch" && bash tools/smoke_in_stack.sh --image "$IMAGE" --env-file "$here/deploy/.env" tests/smoke/smoke_editplus.py 2>&1 | tail -40) || true
    exit 0
fi

. tools/amendment_lib.sh
amendment_args "$@"
for f in $FILES; do copy "$A/$f" "$f"; done
finish
