#!/usr/bin/env bash
# Amendment A-352 (G-V4.KOKORO.SEAMS, T-01): TC-IF-411-03 gets its body (two agents with a table of one name on one PostgreSQL server keep separate records;
# REQ-KOK-008). The installed file has the check as a skipped stub; the draft replaces only that test. Notes: specs/mia/amendments/A-352-note.md.
#   bash tools/apply_amendment_a352.sh            show the diff (changes nothing)
#   bash tools/apply_amendment_a352.sh --do       install and run it on a throw-away postgres:16; commit afterwards as "test: TC-IF-411-03 body (A-352)"
set -eu
cd "$(dirname "$0")/.."
. tools/amendment_lib.sh
amendment_args "$@"
A=specs/mia/amendments/A-352
copy $A/tests/acceptance/contract/test_if_411_database_server.py tests/acceptance/contract/test_if_411_database_server.py
finish

if [ "$do_it" = 1 ]; then
    echo
    echo "== the check on a throw-away postgres:16 (expected: 3 tests, none skipped)"
    MIA_DB_PYTHON=${MIA_DB_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
    PY=$MIA_DB_PYTHON; IMAGE=docker.io/library/postgres:16; NAME=mia-a352-$$
    podman image exists "$IMAGE" || { echo "the image $IMAGE is not local"; exit 1; }
    podman run -d --rm --name "$NAME" -e POSTGRES_PASSWORD=test --tmpfs /var/lib/postgresql/data -p 127.0.0.1::5432 "$IMAGE" >/dev/null
    trap 'podman rm -f "$NAME" >/dev/null 2>&1 || true' EXIT
    URL="postgresql://postgres:test@127.0.0.1:$(podman port "$NAME" 5432 | sed 's/.*://')/postgres"
    for _ in $(seq 60); do "$PY" -c "import psycopg, sys; psycopg.connect(sys.argv[1], connect_timeout=2).close()" "$URL" 2>/dev/null && break; sleep 0.5; done
    MIA_TEST_DATABASE_URL="$URL" "$PY" -m unittest -v tests/acceptance/contract/test_if_411_database_server.py 2>&1 | grep -E "ok$|FAIL|ERROR|skipped|^Ran|^OK"
fi
