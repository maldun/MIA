#!/bin/bash
# deploy/deploy-current.sh [COMMIT]   the living MVP of MIA (G-V4 T-LIVE-01, D-750 to D-755): the head of goal/v4 (or COMMIT), labelled
# dev+<commit>, on a fresh copy of the release's data folder, as compose project mia-live on http://127.0.0.1:8686 and https://localhost:8687.
# Never a release: deploy/build.sh and deploy/up.sh do those.
#
# Steps: both ports are free (or held by the previous living MVP) -> a temporary worktree of exactly COMMIT -> the image localhost/mia:dev-<commit>
# (no pull) -> its --version says dev+<commit>, SMOKE-RULES-001 passes in it -> a new volume gets the whole data folder (D-754): the store by
# the whole-store move of graph_store_transfer.py, every other file as it is (the live volume is mounted read-only) -> the previous living MVP is
# stopped, the new one started with deploy/compose.live.yaml laid over deploy/compose.yaml, with the release's login settings (D-753) -> the
# checks that need no model (http and https answer and show dev+<commit>, --version, the copy is in place) -> the record
# specs/mia/deployment/current-state.md is rewritten. A failure before the switch leaves the previous living MVP untouched; a failure after it
# starts the previous one again. Exit 0 = running, 1 = failed (the previous one runs), 2 = cannot run.
#
# Settings (environment; the defaults are the owner's host):
#   MIA_LIVE_PROJECT        compose project                          mia-live
#   MIA_LIVE_PORT           loopback port of the page                8686
#   MIA_LIVE_HTTPS_PORT     loopback port of the https front         8687 (8586 is the release's)
#   MIA_LIVE_LOCAL_CFG      this machine's settings (the login)      setup_cfg.local.json next to MIA_LIVE_ENV ({} when there is none)
#   MIA_LIVE_IMAGE          image name, tags dev-<commit> and dev    localhost/mia
#   MIA_LIVE_SOURCE_VOLUME  the release's data folder                mia_mia-data (the release's data volume; only ever mounted read-only)
#   MIA_LIVE_SOURCE_DIR     the live store's folder in it            db (accounts_dir data/db of deploy/setup_cfg.compose.json)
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
HTTPS_PORT="${MIA_LIVE_HTTPS_PORT:-8687}"
IMAGE="${MIA_LIVE_IMAGE:-localhost/mia}"
SOURCE_VOLUME="${MIA_LIVE_SOURCE_VOLUME:-mia_mia-data}"
SOURCE_DIR="${MIA_LIVE_SOURCE_DIR:-db}"
ENV_FILE="${MIA_LIVE_ENV:-$REPO/deploy/.env}"
LOCAL_CFG="${MIA_LIVE_LOCAL_CFG:-$(dirname "$ENV_FILE")/setup_cfg.local.json}"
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
  local extra=()      # the OpenAlex key only where the checkout knows the overlay and the owner made the secret (G-V4.CTXQUALITY REQ-CTQ-052)
  if [ -f "$dir/deploy/compose.openalex.yaml" ] && podman secret exists openalex_key; then extra=(-f compose.openalex.yaml); fi
  (cd "$dir/deploy" && MIA_IMAGE="$image" MIA_PORT="$PORT" MIA_HTTPS_PORT="$HTTPS_PORT" MIA_BIND=127.0.0.1 MIA_LIVE_VOLUME="$volume" \
     podman-compose -p "$PROJECT" -f compose.yaml -f compose.live.yaml "${extra[@]}" "$@" 9>&-)      # 9>&-: conmon would keep the lock for the container's life
}
mia_container() { podman ps -q --filter "label=com.docker.compose.project=$PROJECT" --filter label=com.docker.compose.service=mia | head -1; }
port_answers() { (exec 3<>"/dev/tcp/127.0.0.1/$1") 2>/dev/null; }
https_get() { curl -sk -m 10 --resolve "localhost:$HTTPS_PORT:127.0.0.1" "https://localhost:$HTTPS_PORT$1"; }
stop_project() {
  if [ -n "$PREV_CHECKOUT" ] && [ -d "$PREV_CHECKOUT" ]; then compose "$PREV_CHECKOUT" "$PREV_VOLUME" "$IMAGE:dev" down >/dev/null 2>&1 || true; fi
  local left; left="$(podman ps -aq --filter "label=com.docker.compose.project=$PROJECT")"
  [ -z "$left" ] || podman rm -f $left >/dev/null 2>&1 || true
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
**How to reach it:** http://127.0.0.1:$PORT and https://localhost:$HTTPS_PORT (loopback only; the https front has its own local CA, the browser asks once; log in there, as in the release); the label is in the About box of the menu, and \`podman exec <mia container> python -m MIA --version\`
**Last refresh:** $STARTED, $REF -> $LABEL: $result
**Data:** a copy of the release's whole data folder (volume \`$SOURCE_VOLUME\`, read only; D-754) made at ${copied_at:-–} into the volume \`${PREV_VOLUME:-–}\`: the store (files, folder \`$SOURCE_DIR\`) by the whole-store move (${copied:-–}), memories, chat log, calibration, library index and the other files as they are; the living MVP never writes the release's data (D-751)
**Environment:** podman-compose project \`$PROJECT\` (deploy/compose.yaml with deploy/compose.live.yaml): mia, its https front, the graph container, searxng and docling (with compose.openalex.yaml when the podman secret openalex_key exists); no database, no Ollama of its own (the model server of OLLAMA_URL); the login settings of the release (D-753)
**Deploy command:** \`deploy/deploy-current.sh [<commit>]\` (default: the head of goal/v4); refreshed after each local merge of a goal/v4.* branch by \`tools/hooks/post-merge-living-mvp\` once the owner installed it (it also commits this record, D-752), or by the merging session
**What it can show:** \`specs/mia/goals/G-V4/prototype/status.md\`
**Rollback:** \`deploy/deploy-current.sh <earlier commit>\`; stop it: \`podman-compose -p $PROJECT down\` (in the checkout under \`$STATE/checkouts\`). No credentials in this record.
EOF
}

fail() {      # before the switch: the previous living MVP was never touched
  log "FAILED: $*"; remove_new; write_record "failed ($*); the previous living MVP runs on"; exit 1
}

# 1. the ports: free, or held by the previous living MVP (D-751 (1), D-753)
for p in "$PORT" "$HTTPS_PORT"; do
  if port_answers "$p" && [ -z "$(mia_container)" ]; then cannot "127.0.0.1:$p is in use by another program"; fi
done
[ -f "$ENV_FILE" ] || cannot "no $ENV_FILE (SEARXNG_SECRET, OLLAMA_URL)"
SEARXNG_SECRET="$(sed -n 's/^SEARXNG_SECRET=//p' "$ENV_FILE" | tail -1)"
OLLAMA_URL="$(sed -n 's/^OLLAMA_URL=//p' "$ENV_FILE" | tail -1)"
[ -n "$SEARXNG_SECRET" ] && [ -n "$OLLAMA_URL" ] || cannot "$ENV_FILE lacks SEARXNG_SECRET or OLLAMA_URL"
export SEARXNG_SECRET OLLAMA_URL
podman volume exists "$SOURCE_VOLUME" || cannot "no volume $SOURCE_VOLUME (the live store)"
export MIA_CHARACTER_DIR="${MIA_CHARACTER_DIR:-$MAIN/ui/godot/build/web}"
export MIA_KOKORO_DIR="${MIA_KOKORO_DIR:-$MAIN/voice/models/kokoro}"
export MIA_BACKGROUND_DIR="${MIA_BACKGROUND_DIR:-$MAIN/backgrounds}"
log "refresh $REF -> $LABEL (project $PROJECT, ports $PORT and $HTTPS_PORT)"

# 2. the image from a clean checkout of exactly that commit, never from the owner's folders
git worktree add --detach --quiet "$CHECKOUT" "$FULL" || fail "no worktree of $SHORT"
# this machine's settings (the login) as the release has them (D-753)
if [ -f "$LOCAL_CFG" ]; then cp "$LOCAL_CFG" "$CHECKOUT/deploy/setup_cfg.local.json"; else echo '{}' > "$CHECKOUT/deploy/setup_cfg.local.json"; fi
podman build --quiet --pull=never --build-arg MIA_VERSION="$LABEL" -f "$CHECKOUT/deploy/Containerfile" -t "$TAG" "$CHECKOUT" >/dev/null \
  || fail "the image of $SHORT does not build"
GOT="$(podman run --rm --pull=never --network none "$TAG" python -m MIA --version 2>&1 | tail -1)" || true
[ "$GOT" = "$LABEL" ] || fail "--version of the image says '$GOT', not $LABEL"
# SMOKE-RULES-001 needs no model and writes only a throw-away folder in the container: the stored skills of this commit pass the run check
podman run --rm --pull=never --network none -w /opt/mia/MIA "$TAG" python tests/smoke/smoke_rules.py >/dev/null 2>&1 || fail "SMOKE-RULES-001 fails in $SHORT"
log "image $TAG built, --version and SMOKE-RULES-001 pass"

# 3. the copy of the whole data folder (D-754), the live volume read-only: the store by the whole-store move (G-V4.GRAPHSTORE.TRANSFER), every
# other file as it is, owners and modes kept (the copy runs as the container's root, which reads every file whatever its mode)
podman volume create --label "mia-live.project=$PROJECT" "$VOLUME" >/dev/null
COPIED_AT="$(date '+%Y-%m-%d %H:%M:%S %Z')"
COPIED="$(podman run --rm --pull=never --network none --user 0 -v "$SOURCE_VOLUME:/live:ro" -v "$VOLUME:/opt/mia/MIA/data" -w /opt/mia \
  -e "STORE=$SOURCE_DIR" --entrypoint sh "$TAG" -c '
set -e
[ -d "/live/$STORE" ] || { echo "the live store /live/$STORE is not there"; exit 1; }
find /live -mindepth 1 -maxdepth 1 ! -name "$STORE" -exec cp -a {} /opt/mia/MIA/data/ \;
python -c "
import os
from MIA.graph_store_transfer import move_store
from MIA.mia_registrations import tables
from MIA.storage_files import FileBackend
report = move_store(FileBackend(\"/live/\" + os.environ[\"STORE\"]), FileBackend(\"/opt/mia/MIA/data/db\"), tables())
print(\"%(copied)d records\" % report)
"
chown -R "$(stat -c %u:%g "/live/$STORE")" /opt/mia/MIA/data/db
' 2>&1 | tail -1)" || fail "the copy of the data folder was refused: $COPIED"
log "data folder copied, store: $COPIED"

# 4. the switch: the previous living MVP stops, the new one starts
stop_project
podman tag "$TAG" "$IMAGE:dev"
switch_back() {      # after the switch: the previous living MVP starts again
  log "FAILED: $*"
  local c; c="$(mia_container)"
  [ -z "$c" ] || { echo "-- the last lines of the new MIA's log:"; podman logs --tail 40 "$c" 2>&1 | grep -v HEALTHCHECK || true; }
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
until https_get / | grep -q "id=\"app-version\">$LABEL<"; do      # the front makes its certificate on the first request
  [ $SECONDS -lt $deadline ] || switch_back "the https front does not show $LABEL"
  sleep 2
done
[ "$(podman exec "$(mia_container)" python -m MIA --version)" = "$LABEL" ] || switch_back "--version in the container is not $LABEL"
podman exec "$(mia_container)" test -f /opt/mia/MIA/data/db/mia-store.json || switch_back "the running MIA does not see the copy of the store"
log "running: http://127.0.0.1:$PORT and https://localhost:$HTTPS_PORT ($LABEL)"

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
