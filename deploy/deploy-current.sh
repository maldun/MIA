#!/bin/bash
# deploy/deploy-current.sh [COMMIT]   the living MVP of MIA (G-V4 T-LIVE-01, D-750, D-751): the head of goal/v4 (or COMMIT), labelled dev+<commit>,
# on a fresh copy of the live store, as compose project mia-live on http://127.0.0.1:8686. Never a release: deploy/build.sh and deploy/up.sh do those.
#
# Steps: the port is free (or held by the previous living MVP) -> a temporary worktree of exactly COMMIT -> the image localhost/mia:dev-<commit>
# (no pull) -> its --version says dev+<commit>, SMOKE-RULES-001 passes in it -> a new volume gets the live store, copied by the whole-store move of graph_store_transfer.py
# (the live volume is mounted read-only) -> the previous living MVP is stopped, the new one started with deploy/compose.live.yaml laid over
# deploy/compose.yaml -> the checks that need no model (the page answers and shows dev+<commit>, --version, the copy is in place) -> the record
# specs/mia/deployment/current-state.md is rewritten. A failure before the switch leaves the previous living MVP untouched; a failure after it
# starts the previous one again. Exit 0 = running, 1 = failed (the previous one runs), 2 = cannot run.
#
# Settings (environment; the defaults are the owner's host):
#   MIA_LIVE_PROJECT        compose project                          mia-live
#   MIA_LIVE_PORT           loopback port of the page                8686
#   MIA_LIVE_IMAGE          image name, tags dev-<commit> and dev    localhost/mia
#   MIA_LIVE_SOURCE_VOLUME  the volume that holds the live store     mia_mia-data (the release's data volume; only ever mounted read-only)
#   MIA_LIVE_SOURCE_DIR     the live store's folder in that volume   db (accounts_dir data/db of deploy/setup_cfg.compose.json)
#   MIA_LIVE_ENV            where SEARXNG_SECRET and OLLAMA_URL are  deploy/.env of this checkout (nothing else is taken from it, nothing printed)
#   MIA_LIVE_STATE          checkouts, state file, lock              ~/.local/state/mia-live/<project>
#   MIA_LIVE_RECORD         the record                               specs/mia/deployment/current-state.md of this checkout
#   MIA_LIVE_WAIT           seconds to wait for the page             600 (MIA waits for the model server first)
#   MIA_CHARACTER_DIR, MIA_KOKORO_DIR, MIA_BACKGROUND_DIR            the folders of the main checkout (git-ignored there, mounted read-only)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(dirname "$HERE")"
cd "$REPO"
REF="${1:-goal/v4}"
PROJECT="${MIA_LIVE_PROJECT:-mia-live}"
PORT="${MIA_LIVE_PORT:-8686}"
IMAGE="${MIA_LIVE_IMAGE:-localhost/mia}"
SOURCE_VOLUME="${MIA_LIVE_SOURCE_VOLUME:-mia_mia-data}"
SOURCE_DIR="${MIA_LIVE_SOURCE_DIR:-db}"
ENV_FILE="${MIA_LIVE_ENV:-$REPO/deploy/.env}"
STATE="${MIA_LIVE_STATE:-${XDG_STATE_HOME:-$HOME/.local/state}/mia-live/$PROJECT}"
RECORD="${MIA_LIVE_RECORD:-$REPO/specs/mia/deployment/current-state.md}"
WAIT="${MIA_LIVE_WAIT:-600}"
MAIN="$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"

log() { printf '%s %s\n' "$(date +%H:%M:%S)" "$*"; }
cannot() { log "CANNOT RUN: $*"; exit 2; }
for tool in git podman podman-compose curl flock; do command -v "$tool" >/dev/null || cannot "$tool is missing"; done

mkdir -p "$STATE/checkouts"
exec 9>"$STATE/lock"
flock 9          # one refresh at a time; a second merge waits for the first

FULL="$(git rev-parse --verify --quiet "$REF^{commit}")" || cannot "no commit $REF"
SHORT="$(git rev-parse --short=8 "$FULL")"
LABEL="dev+$SHORT"
STAMP="$(date +%Y%m%d-%H%M%S)"
CHECKOUT="$STATE/checkouts/$SHORT-$STAMP"
VOLUME="$PROJECT-data-$SHORT-$STAMP"
TAG="$IMAGE:dev-$SHORT"
STARTED="$(date '+%Y-%m-%d %H:%M:%S %Z')"

# the previous living MVP, as the last successful refresh left it (PREV_COMMIT, PREV_SHORT, PREV_CHECKOUT, PREV_VOLUME, PREV_COPIED_AT, PREV_COPIED)
PREV_SHORT="" PREV_COMMIT="" PREV_CHECKOUT="" PREV_VOLUME="" PREV_COPIED_AT="" PREV_COPIED=""
# shellcheck disable=SC1091
[ -f "$STATE/current.env" ] && . "$STATE/current.env"

compose() {      # compose DIR VOLUME IMAGE ARGS...: the project from the compose files of that checkout, on that copy of the store
  local dir="$1" volume="$2" image="$3"; shift 3
  (cd "$dir/deploy" && MIA_IMAGE="$image" MIA_PORT="$PORT" MIA_LIVE_VOLUME="$volume" \
     podman-compose -p "$PROJECT" -f compose.yaml -f compose.live.yaml "$@" 9>&-)      # 9>&-: conmon would keep the lock for the container's life
}
mia_container() { podman ps -q --filter "label=com.docker.compose.project=$PROJECT" --filter label=com.docker.compose.service=mia | head -1; }
port_answers() { (exec 3<>"/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; }
stop_project() {
  if [ -n "$PREV_CHECKOUT" ] && [ -d "$PREV_CHECKOUT" ]; then compose "$PREV_CHECKOUT" "$PREV_VOLUME" "$IMAGE:dev" down >/dev/null 2>&1 || true; fi
  local left; left="$(podman ps -aq --filter "label=com.docker.compose.project=$PROJECT")"
  [ -z "$left" ] || podman rm -f $left >/dev/null
}
remove_new() {
  podman volume rm -f "$VOLUME" >/dev/null 2>&1 || true
  git worktree remove --force "$CHECKOUT" >/dev/null 2>&1 || true
  [ "$SHORT" = "$PREV_SHORT" ] || podman rmi "$TAG" >/dev/null 2>&1 || true
}

write_record() {      # write_record RESULT: the record of what runs now (current-state deployment, M51); history is git
  local result="$1" running copied_at copied commit
  if [ -f "$STATE/current.env" ]; then
    # shellcheck disable=SC1091
    . "$STATE/current.env"
  fi
  running="${PREV_SHORT:+dev+$PREV_SHORT}"; commit="${PREV_COMMIT:-none}"; copied_at="${PREV_COPIED_AT:-}"; copied="${PREV_COPIED:-}"
  mkdir -p "$(dirname "$RECORD")"
  cat > "$RECORD" <<EOF
# Current-state deployment: MIA (the living MVP)

**Kind:** current-state, never a release (D-750)   **Running:** ${running:-nothing}   **Commit:** $commit
**How to reach it:** http://127.0.0.1:$PORT (loopback only; the label is in the About box of the menu, and \`podman exec <mia container> python -m MIA --version\`)
**Last refresh:** $STARTED, $REF -> $LABEL: $result
**Store:** a copy of the live store (files, volume \`$SOURCE_VOLUME\`, folder \`$SOURCE_DIR\`, read only) made by the whole-store move at ${copied_at:-–} into the volume \`${PREV_VOLUME:-–}\` (${copied:-–}); the living MVP never writes the live store (D-751)
**Environment:** podman-compose project \`$PROJECT\` (deploy/compose.yaml with deploy/compose.live.yaml): mia and searxng only, no https front, no graph container; login off (the release's login needs its https front); the model server of OLLAMA_URL
**Deploy command:** \`deploy/deploy-current.sh [<commit>]\` (default: the head of goal/v4); refreshed after each local merge of a goal/v4.* branch by \`tools/hooks/post-merge-living-mvp\` once the owner installed it, or by the merging session
**What it can show:** \`specs/mia/goals/G-V4/prototype/status.md\`
**Rollback:** \`deploy/deploy-current.sh <earlier commit>\`; stop it: \`podman-compose -p $PROJECT down\` (in the checkout under \`$STATE/checkouts\`). No credentials in this record.
EOF
}

fail() {      # before the switch: the previous living MVP was never touched
  log "FAILED: $*"; remove_new; write_record "failed ($*); the previous living MVP runs on"; exit 1
}

# 1. the port: free, or held by the previous living MVP (D-751 (1))
if port_answers && [ -z "$(mia_container)" ]; then cannot "127.0.0.1:$PORT is in use by another program"; fi
[ -f "$ENV_FILE" ] || cannot "no $ENV_FILE (SEARXNG_SECRET, OLLAMA_URL)"
SEARXNG_SECRET="$(sed -n 's/^SEARXNG_SECRET=//p' "$ENV_FILE" | tail -1)"
OLLAMA_URL="$(sed -n 's/^OLLAMA_URL=//p' "$ENV_FILE" | tail -1)"
[ -n "$SEARXNG_SECRET" ] && [ -n "$OLLAMA_URL" ] || cannot "$ENV_FILE lacks SEARXNG_SECRET or OLLAMA_URL"
export SEARXNG_SECRET OLLAMA_URL
podman volume exists "$SOURCE_VOLUME" || cannot "no volume $SOURCE_VOLUME (the live store)"
export MIA_CHARACTER_DIR="${MIA_CHARACTER_DIR:-$MAIN/ui/godot/build/web}"
export MIA_KOKORO_DIR="${MIA_KOKORO_DIR:-$MAIN/voice/models/kokoro}"
export MIA_BACKGROUND_DIR="${MIA_BACKGROUND_DIR:-$MAIN/backgrounds}"
log "refresh $REF -> $LABEL (project $PROJECT, port $PORT)"

# 2. the image from a clean checkout of exactly that commit, never from the owner's folders
git worktree add --detach --quiet "$CHECKOUT" "$FULL" || fail "no worktree of $SHORT"
echo '{}' > "$CHECKOUT/deploy/setup_cfg.local.json"      # this machine's settings for the living MVP: none (login off)
podman build --quiet --pull=never --build-arg MIA_VERSION="$LABEL" -f "$CHECKOUT/deploy/Containerfile" -t "$TAG" "$CHECKOUT" >/dev/null \
  || fail "the image of $SHORT does not build"
GOT="$(podman run --rm --pull=never --network none "$TAG" python -m MIA --version 2>&1 | tail -1)" || true
[ "$GOT" = "$LABEL" ] || fail "--version of the image says '$GOT', not $LABEL"
# SMOKE-RULES-001 needs no model and writes only a throw-away folder in the container: the stored skills of this commit pass the run check
podman run --rm --pull=never --network none -w /opt/mia/MIA "$TAG" python tests/smoke/smoke_rules.py >/dev/null 2>&1 || fail "SMOKE-RULES-001 fails in $SHORT"
log "image $TAG built, --version and SMOKE-RULES-001 pass"

# 3. the copy of the live store: the whole-store move (G-V4.GRAPHSTORE.TRANSFER), the live volume read-only
podman volume create --label "mia-live.project=$PROJECT" "$VOLUME" >/dev/null
COPIED_AT="$(date '+%Y-%m-%d %H:%M:%S %Z')"
COPIED="$(podman run --rm --pull=never --network none -v "$SOURCE_VOLUME:/live:ro" -v "$VOLUME:/opt/mia/MIA/data" -w /opt/mia \
  -e "MIA_LIVE_SOURCE=/live/$SOURCE_DIR" --entrypoint python "$TAG" -c '
import os, sys
from MIA.graph_store_transfer import move_store
from MIA.storage_files import FileBackend
source = os.environ["MIA_LIVE_SOURCE"]
if not os.path.isdir(source):
    sys.exit("the live store %s is not there" % source)
report = move_store(FileBackend(source), FileBackend("/opt/mia/MIA/data/db"))
print("%(copied)d records copied" % report)
' 2>&1 | tail -1)" || fail "the copy of the live store was refused: $COPIED"
log "store copied: $COPIED"

# 4. the switch: the previous living MVP stops, the new one starts
stop_project
podman tag "$TAG" "$IMAGE:dev"
switch_back() {      # after the switch: the previous living MVP starts again
  log "FAILED: $*"
  stop_project
  if [ -n "$PREV_SHORT" ] && [ -d "$PREV_CHECKOUT" ] && podman image exists "$IMAGE:dev-$PREV_SHORT"; then
    podman tag "$IMAGE:dev-$PREV_SHORT" "$IMAGE:dev"
    compose "$PREV_CHECKOUT" "$PREV_VOLUME" "$IMAGE:dev" up -d >/dev/null 2>&1 && log "the previous living MVP dev+$PREV_SHORT runs again"
  fi
  remove_new; write_record "failed ($*); the previous living MVP was started again"; exit 1
}
compose "$CHECKOUT" "$VOLUME" "$IMAGE:dev" up -d >/dev/null 2>&1 || switch_back "compose up of $SHORT"

# 5. the checks that need no model: the page answers and shows the label, --version, the copy of the store is where MIA reads it
deadline=$((SECONDS + WAIT))
until curl -s -o /dev/null -m 2 "http://127.0.0.1:$PORT/"; do
  [ $SECONDS -lt $deadline ] || switch_back "the page did not answer within ${WAIT}s"
  sleep 2
done
curl -s -m 10 "http://127.0.0.1:$PORT/" | grep -q "id=\"app-version\">$LABEL<" || switch_back "the page does not show $LABEL"
[ "$(podman exec "$(mia_container)" python -m MIA --version)" = "$LABEL" ] || switch_back "--version in the container is not $LABEL"
podman exec "$(mia_container)" test -f /opt/mia/MIA/data/db/mia-store.json || switch_back "the running MIA does not see the copy of the store"
log "running: http://127.0.0.1:$PORT ($LABEL)"

# 6. the new state, the previous one's checkout, volume and tag removed, the record
if [ -n "$PREV_CHECKOUT" ] && [ "$PREV_CHECKOUT" != "$CHECKOUT" ]; then git worktree remove --force "$PREV_CHECKOUT" >/dev/null 2>&1 || rm -rf "$PREV_CHECKOUT"; fi
[ -z "$PREV_VOLUME" ] || podman volume rm -f "$PREV_VOLUME" >/dev/null 2>&1 || true
[ -z "$PREV_SHORT" ] || [ "$PREV_SHORT" = "$SHORT" ] || podman rmi "$IMAGE:dev-$PREV_SHORT" >/dev/null 2>&1 || true
git worktree prune
cat > "$STATE/current.env" <<EOF
PREV_COMMIT=$FULL
PREV_SHORT=$SHORT
PREV_CHECKOUT=$CHECKOUT
PREV_VOLUME=$VOLUME
PREV_COPIED_AT="$COPIED_AT"
PREV_COPIED="$COPIED"
EOF
write_record "running"
