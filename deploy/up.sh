#!/bin/bash
# deploy/up.sh [rocm|nvidia] [compose arguments]   start the stack (default: up -d --build); `deploy/up.sh down` stops it
# deploy/up.sh owner NAME | login on|off|status   the owner account and the password check (see below); also: character, voice, calibration, memories, data, backup, restore
# Makes deploy/.env with a secret for SearXNG on the first call. Needs podman with a compose provider (sudo dnf install podman-compose) or docker compose.
set -e
HERE="$(dirname "$(readlink -f "$0")")"
CALLER="$PWD"
# a path argument as the caller wrote it (relative to where the caller stood, not to deploy/)
abspath() { case "$1" in /*) echo "$1" ;; *) echo "$CALLER/$1" ;; esac; }
cd "$HERE"
# a value of .env (the environment wins), with a default
envval() { local v="${!1:-}"; if [ -z "$v" ] && [ -f .env ]; then v="$(sed -n "s/^$1=//p" .env | tail -1)"; fi; echo "${v:-$2}"; }
# the settings of THIS machine (the login, ...) are a local file next to the tracked config; compose mounts it, so it must exist
[ -f setup_cfg.local.json ] || echo '{}' > setup_cfg.local.json
# the owner may have written .env first (OLLAMA_URL ..., deploy/README.md): the secret is added when the key is missing, not only when the file is (REQ-OPR-001)
# a file written by hand may lack the last newline: completed once here, before any line is added below (the secret, the offer's marker, the database password)
if [ -f .env ] && [ -n "$(tail -c1 .env)" ]; then echo >> .env; fi
if ! grep -q '^SEARXNG_SECRET=' .env 2>/dev/null; then
  [ -f .env ] || { touch .env; chmod 600 .env; }
  echo "SEARXNG_SECRET=$(openssl rand -hex 32)" >> .env
  echo "deploy/.env: the SearXNG secret of this machine written"
fi
# the project name may come from .env as the other settings do (README "Settings in .env"); the environment wins
MIA_PROJECT="$(envval MIA_PROJECT mia)"
# deploy/up.sh character [path/to/mia-character-web-N.zip]   put the character into the stack: the zip (from your Drive) is checked against ui/character/manifest.json
# and unpacked to ui/godot/build/web, which the container mounts; MIA is then recreated so that it sees the new folder
if [ "${1:-}" = "character" ]; then
  ROOT="$(dirname "$HERE")"
  ZIP="$([ -n "${2:-}" ] && abspath "$2" || true)"
  if [ -n "$ZIP" ] && [ ! "$ZIP" -ef "$ROOT/ui/character/$(basename "$ZIP")" ]; then cp "$ZIP" "$ROOT/ui/character/"; fi
  python3 "$ROOT/ui/tools/character_pack.py" install web
  exec "$0" up -d --no-deps --force-recreate mia
fi
# deploy/up.sh voice   download the Kokoro voice files (tools/fetch_kokoro.sh, checked by SHA-256) into the folder the stack mounts (MIA_KOKORO_DIR, default voice/models/kokoro)
# and restart MIA, whose speech process loads them at its start
if [ "${1:-}" = "voice" ]; then
  ROOT="$(dirname "$HERE")"
  KOKORO_DIR="$(envval MIA_KOKORO_DIR ../voice/models/kokoro)"
  case "$KOKORO_DIR" in /*) ;; *) KOKORO_DIR="$(realpath -m "$HERE/$KOKORO_DIR")" ;; esac
  bash "$ROOT/tools/fetch_kokoro.sh" "$KOKORO_DIR"
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$($ENGINE ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1)"
  if [ -n "$CONTAINER" ]; then $ENGINE restart "$CONTAINER" >/dev/null && echo "MIA restarted"; else echo "MIA container not found: the voice is loaded when the stack starts (deploy/up.sh)"; fi
  exit 0
fi
# deploy/up.sh calibration [path/to/calibration.txt]   the personality text of MIA ("address me master ...") is not in git; copy it into the data volume
# (default: calibration.txt of the MIA folder) and restart MIA, which reads it at the start
if [ "${1:-}" = "calibration" ]; then
  FILE="$([ -n "${2:-}" ] && abspath "$2" || echo "$(dirname "$HERE")/calibration.txt")"
  [ -f "$FILE" ] || { echo "no such file: $FILE"; exit 1; }
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$($ENGINE ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1)"
  [ -n "$CONTAINER" ] || { echo "MIA container not found, start the stack first: deploy/up.sh"; exit 1; }
  $ENGINE cp "$FILE" "$CONTAINER:/opt/mia/MIA/data/calibration.txt"
  $ENGINE restart "$CONTAINER" >/dev/null
  echo "calibration.txt copied into the data volume, MIA restarted"
  exit 0
fi
# deploy/up.sh login on|off|status   turn the login (password check) on or off in deploy/setup_cfg.local.json (the settings of THIS machine: not in git, laid over the tracked
# deploy/setup_cfg.compose.json); no container is needed. Apply a change with:  deploy/up.sh db restart mia  (the config is read when MIA starts; the other containers stay)
ROOT="$(dirname "$HERE")"
login_setting() {   # on|off -> the local file ;  status -> prints it
  python3 -c "
import sys
sys.path.insert(0, sys.argv[1])
import config
if sys.argv[3] == 'status':
    print('login: ' + ('on' if config.load(sys.argv[2]).get('accounts_enabled') else 'off'))
else:
    config.set_local(sys.argv[2], 'accounts_enabled', sys.argv[3] == 'on')
" "$ROOT" "$HERE/setup_cfg.compose.json" "$1"
}
mia_container() {
  local engine; engine="$(command -v podman || command -v docker)"
  "$engine" ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1
}
ACCOUNT_TOOL=(python /opt/mia/MIA/tools/accounts_cli.py)
ACCOUNT_DIR=/opt/mia/MIA/data/db
if [ "${1:-}" = "login" ]; then
  case "${2:-}" in
    on|off)
      login_setting "$2"
      echo "login $2 in deploy/setup_cfg.local.json (a file of this machine, not in git). Apply it:  deploy/up.sh db restart mia"
      if [ "$2" = "on" ]; then
        CONTAINER="$(mia_container)"
        if [ -n "$CONTAINER" ] && [ "$(${ENGINE:-$(command -v podman || command -v docker)} exec "$CONTAINER" "${ACCOUNT_TOOL[@]}" list --dir "$ACCOUNT_DIR" 2>/dev/null)" = "no accounts" ]; then
          echo "WARNING: no account exists yet, you could not log in. Make the owner account first:  deploy/up.sh owner NAME"
        fi
        echo "Log in at  https://localhost:8586  (a password is not accepted over plain http in the stack)"
      fi ;;
    status) login_setting status ;;
    *) echo "usage: deploy/up.sh login on|off|status"; exit 1 ;;
  esac
  exit 0
fi
# deploy/up.sh owner NAME   make the owner account in the running MIA container (asks for the password twice, it is never an argument) and turn the login on (as  login on );
# an account that exists already is kept and only the login is turned on
if [ "${1:-}" = "owner" ]; then
  NAME="${2:-}"
  if ! printf '%s' "$NAME" | grep -Eq '^[A-Za-z0-9][A-Za-z0-9._-]*$'; then
    echo "usage: deploy/up.sh owner NAME      (letters, digits, dot, dash and underscore)"; exit 1
  fi
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$(mia_container)"
  [ -n "$CONTAINER" ] || { echo "MIA container not found, start the stack first: deploy/up.sh"; exit 1; }
  if $ENGINE exec "$CONTAINER" "${ACCOUNT_TOOL[@]}" list --dir "$ACCOUNT_DIR" 2>/dev/null | grep -Fxq "$NAME"; then
    echo "The account $NAME already exists: it is kept. (A new password:  $ENGINE exec -it $CONTAINER ${ACCOUNT_TOOL[*]} password $NAME --dir $ACCOUNT_DIR )"
  else
    $ENGINE exec -it "$CONTAINER" "${ACCOUNT_TOOL[@]}" create "$NAME" --dir "$ACCOUNT_DIR"
  fi
  login_setting on
  echo
  echo "The login is turned on in deploy/setup_cfg.local.json (a file of this machine, not in git). Apply it:  deploy/up.sh db restart mia"
  echo "Then log in at  https://localhost:8586  (a password is not accepted over plain http in the stack; the browser asks once about the certificate)"
  exit 0
fi
# the first start offers the owner account once (REQ-OPR-002, D-136): on a terminal it asks for the name (empty = later), without one it prints the command.
# The marker MIA_FIRST_ACCOUNT_OFFERED=1 in .env keeps later starts quiet, also when no account was made (the warning of  login on  stays).
offer_first_account() {
  [ "$(envval MIA_FIRST_ACCOUNT_OFFERED)" = 1 ] && return 0
  local engine container name=""
  engine="$(command -v podman || command -v docker)"
  container="$(mia_container)"
  [ -n "$container" ] || return 0
  [ "$("$engine" exec "$container" "${ACCOUNT_TOOL[@]}" list --dir "$ACCOUNT_DIR" 2>/dev/null)" = "no accounts" ] || return 0
  echo "MIA_FIRST_ACCOUNT_OFFERED=1" >> .env
  if [ -t 0 ]; then
    read -r -p "No account yet. Make the owner account now? Name (empty = later): " name || name=""
  fi
  if [ -n "$name" ]; then
    bash "$HERE/up.sh" owner "$name" || true
  else
    echo "No account yet. Make the owner account when you like:  deploy/up.sh owner NAME"
  fi
}
# deploy/up.sh memories [folder]   take over MIA's memories of an old installation (memories.json, long_time_history.json from the MIA folder or the given folder)
# MIA is stopped first (it saves its history when it stops), the files are copied over the ones in the data volume, then MIA starts again. The files the
# container had are kept next to the new ones as <name>.container-previous.
if [ "${1:-}" = "memories" ]; then
  DIR="$([ -n "${2:-}" ] && abspath "$2" || dirname "$HERE")"
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$($ENGINE ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1)"
  [ -n "$CONTAINER" ] || { echo "MIA container not found, start the stack first: deploy/up.sh"; exit 1; }
  FOUND=()
  for name in memories.json long_time_history.json; do [ -f "$DIR/$name" ] && FOUND+=("$name"); done
  [ ${#FOUND[@]} -gt 0 ] || { echo "no memories.json or long_time_history.json in $DIR"; exit 1; }
  $ENGINE stop "$CONTAINER" >/dev/null
  SAVE="$(mktemp -d)"
  for name in "${FOUND[@]}"; do
    if $ENGINE cp "$CONTAINER:/opt/mia/MIA/data/$name" "$SAVE/$name" 2>/dev/null; then
      $ENGINE cp "$SAVE/$name" "$CONTAINER:/opt/mia/MIA/data/$name.container-previous"
    fi
    $ENGINE cp "$DIR/$name" "$CONTAINER:/opt/mia/MIA/data/$name"
    echo "copied $name"
  done
  rm -rf "$SAVE"
  $ENGINE start "$CONTAINER" >/dev/null
  echo "MIA started again with the old memories"
  exit 0
fi
# deploy/up.sh data [folder]   take over the data folder of an old installation: expression presets, gestures, chat log, feedback log, editor token
# (<folder>/data, default the MIA folder). Files with the same name are replaced, others stay. MIA is stopped while copying and started again.
if [ "${1:-}" = "data" ]; then
  DIR="$([ -n "${2:-}" ] && abspath "$2" || dirname "$HERE")/data"
  [ -d "$DIR" ] || { echo "no data folder: $DIR"; exit 1; }
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$($ENGINE ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1)"
  [ -n "$CONTAINER" ] || { echo "MIA container not found, start the stack first: deploy/up.sh"; exit 1; }
  $ENGINE stop "$CONTAINER" >/dev/null
  COPIED=0
  for name in presets gestures chat_log.jsonl feedback_log.jsonl editor_token.txt; do
    if [ -e "$DIR/$name" ]; then
      $ENGINE cp "$DIR/$name" "$CONTAINER:/opt/mia/MIA/data/"
      echo "copied $name"; COPIED=$((COPIED + 1))
    fi
  done
  $ENGINE start "$CONTAINER" >/dev/null
  echo "$COPIED item(s) taken over from $DIR, MIA started again"
  exit 0
fi
# deploy/up.sh backup [file.tar.gz]    everything MIA keeps (data volume: histories, presets, gestures, chat log, calibration, library index ...) as one archive;
#                                      with the db service (deploy/up.sh db) the archive also holds the database: tools/backup.sh makes it (REQ-OPR-005, D-133)
# deploy/up.sh restore file.tar.gz     put it back (after a backup of the current state, made automatically as mia-before-restore-<time>.tar.gz);
#                                      an archive with the database goes through tools/restore.sh; an old archive of the volume alone is still accepted
# MIA is stopped while the files are copied (it saves its history when it stops) and started again.
if [ "${1:-}" = "backup" ] || [ "${1:-}" = "restore" ]; then
  MODE="$1"
  ENGINE="$(command -v podman || command -v docker)"
  CONTAINER="$($ENGINE ps -aq --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=mia | head -1)"
  [ -n "$CONTAINER" ] || { echo "MIA container not found, start the stack first: deploy/up.sh"; exit 1; }
  DB="$($ENGINE ps -q --filter "label=com.docker.compose.project=${MIA_PROJECT:-mia}" --filter label=com.docker.compose.service=db | head -1)"
  DB_ARGS=(--db-container "$DB" --db-user mia --db-name mia)
  TOOLS="$(dirname "$HERE")/tools"
  DATA=/opt/mia/MIA/data
  make_backup() {      # $1: archive; MIA is stopped before and started after by the caller; fails without leaving the copy of the volume (histories, account hashes) behind
    local tmp ok=""; tmp="$(mktemp -d)"
    if $ENGINE cp "$CONTAINER:$DATA/." "$tmp/" && if [ -n "$DB" ]; then bash "$TOOLS/backup.sh" "$1" "${DB_ARGS[@]}" --data "$tmp"; else tar -czf "$1" -C "$tmp" .; fi; then ok=1; fi
    rm -rf "$tmp"
    [ -n "$ok" ]
  }
  if [ "$MODE" = "backup" ]; then
    OUT="$(abspath "${2:-mia-backup-$(date +%Y%m%d-%H%M).tar.gz}")"
    $ENGINE stop "$CONTAINER" >/dev/null
    make_backup "$OUT" || { $ENGINE start "$CONTAINER" >/dev/null; echo "the backup failed (see above); MIA started again"; exit 1; }
    $ENGINE start "$CONTAINER" >/dev/null
    echo "backup written: $OUT ($(du -h "$OUT" | cut -f1))"
  else
    [ -n "${2:-}" ] || { echo "usage: deploy/up.sh restore file.tar.gz"; exit 1; }
    IN="$(abspath "$2")"
    MEMBERS="$([ -f "$IN" ] && tar -tzf "$IN" 2>/dev/null)" || { echo "not a readable .tar.gz: $IN"; exit 1; }
    WITH_DB=0; printf '%s\n' "$MEMBERS" | grep -qE '^(\./)?db\.dump$' && WITH_DB=1
    [ "$WITH_DB" = 0 ] || [ -n "$DB" ] || { echo "$IN holds a database, but the db service does not run: start it with  deploy/up.sh db  first"; exit 1; }
    $ENGINE stop "$CONTAINER" >/dev/null
    TMP="$(mktemp -d)"
    if [ "$WITH_DB" = 1 ]; then      # restore.sh saves the state before (database and volume) next to the archive and replaces both
      SAFE="the mia-before-restore archive next to $IN"
      $ENGINE cp "$CONTAINER:$DATA/." "$TMP/"
      bash "$TOOLS/restore.sh" "$IN" "${DB_ARGS[@]}" --data "$TMP" || { $ENGINE start "$CONTAINER" >/dev/null; rm -rf "$TMP"; exit 1; }
    else
      SAFE="$CALLER/mia-before-restore-$(date +%Y%m%d-%H%M%S).tar.gz"
      make_backup "$SAFE" || { $ENGINE start "$CONTAINER" >/dev/null; rm -rf "$TMP"; echo "the backup of the state before the restore failed (see above): nothing restored, MIA started again"; exit 1; }
      echo "state before the restore saved: $SAFE"
      tar -xzf "$IN" -C "$TMP" --no-same-owner
    fi
    $ENGINE cp "$TMP/." "$CONTAINER:$DATA/"
    rm -rf "$TMP"
    $ENGINE start "$CONTAINER" >/dev/null
    echo "restored from $IN, MIA started again (files that are only in the volume stay; they are in $SAFE)"
  fi
  exit 0
fi
# the project name gives containers and volumes their prefix (mia_ollama ...); another name = a second stack next to the first
export COMPOSE_PROJECT_NAME="${MIA_PROJECT:-mia}"
FILES=(-f compose.yaml)
# OLLAMA_URL in .env (or the environment): use that Ollama and do not start one; otherwise the stack runs its own
if [ -z "${OLLAMA_URL:-}" ] && [ -f .env ]; then OLLAMA_URL="$(sed -n 's/^OLLAMA_URL=//p' .env | tail -1)"; fi
if [ -n "$OLLAMA_URL" ]; then
  export OLLAMA_URL
  # the container reaches the host as host.containers.internal; from here it is localhost
  if ! curl -s -m 3 -o /dev/null "${OLLAMA_URL//host.containers.internal/localhost}/api/tags"; then
    echo "WARNING: no Ollama answers at $OLLAMA_URL. MIA waits for it (ollama_wait seconds) and its page starts only after that. Start it (e.g. podman start ollama) or remove OLLAMA_URL from deploy/.env to let the stack run its own."
  fi
else
  FILES+=(--profile ollama)
fi
case "${1:-}" in
  rocm|nvidia)
    FILES+=(-f "compose.$1.yaml")
    # HSA_OVERRIDE_GFX_VERSION (environment or .env) only for AMD cards ROCm does not know; unset by default (an empty value means CPU)
    GFX="$(envval HSA_OVERRIDE_GFX_VERSION "")"
    if [ "$1" = rocm ] && [ -n "$GFX" ]; then export HSA_OVERRIDE_GFX_VERSION="$GFX"; FILES+=(-f compose.rocm-gfx.yaml); fi
    shift ;;
esac
# the owner's OpenAlex key for the review, only when the podman secret exists (compose.openalex.yaml says how to make it)
if command -v podman >/dev/null 2>&1 && podman secret exists openalex_key 2>/dev/null; then FILES+=(-f compose.openalex.yaml); fi
# deploy/up.sh db  (or  deploy/up.sh rocm db): also the PostgreSQL service; the password is made once and kept in .env
# deploy/up.sh db-only: only the database, started and left alone (no page to wait for); stop it with  deploy/up.sh db down
DB_ONLY=""
if [ "${1:-}" = "db" ] || [ "${1:-}" = "db-only" ]; then
  [ "$1" = "db-only" ] && DB_ONLY=1
  shift
  if ! grep -q '^POSTGRES_PASSWORD=' .env; then
    pw="$(openssl rand -hex 24)"
    printf 'POSTGRES_PASSWORD=%s\nMIA_DATABASE_URL=postgresql://mia:%s@db:5432/mia\n' "$pw" "$pw" >> .env
    echo "deploy/.env: database password made"
  fi
  FILES+=(--profile db)
fi
# for other devices (MIA_BIND=0.0.0.0): MIA must accept the pages that come by this machine's addresses and name
if [ -z "${MIA_PUBLIC_HOSTS:-}" ] && [ "$(envval MIA_BIND 127.0.0.1)" != "127.0.0.1" ]; then
  MIA_PUBLIC_HOSTS="$(hostname -s),$(hostname -I 2>/dev/null | tr ' ' '\n' | grep -v ':' | paste -sd, -)"
  export MIA_PUBLIC_HOSTS
fi
DEFAULT=(up -d --build)
if [ -n "${COMPOSE:-}" ]; then
  if [ $# -eq 0 ]; then set -- "${DEFAULT[@]}"; fi
  RUN=($COMPOSE "${FILES[@]}")
elif command -v podman-compose >/dev/null 2>&1; then
  # podman-compose keeps a running container after a rebuild; the volumes (data, models) survive the recreation
  if [ $# -eq 0 ]; then set -- "${DEFAULT[@]}" --force-recreate; fi
  RUN=(podman-compose "${FILES[@]}")
elif command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
  if [ $# -eq 0 ]; then set -- "${DEFAULT[@]}"; fi
  RUN=(docker compose "${FILES[@]}")
else
  echo "no compose provider found: sudo dnf install podman-compose   (or set COMPOSE=\"...\")"; exit 1
fi


if [ -n "$DB_ONLY" ]; then
  "${RUN[@]}" up -d db && echo "database started (no port is published; the containers of the stack reach it as db:5432)"
  exit $?
fi
if [ "$1" != "up" ]; then
  exec "${RUN[@]}" "$@"
fi
# the character page is git-ignored: a fresh checkout or worktree mounts an empty folder and the page shows no character, without an error (D-171)
CHARACTER_DIR="$(envval MIA_CHARACTER_DIR ../ui/godot/build/web)"
case "$CHARACTER_DIR" in /*) ;; *) CHARACTER_DIR="$(cd "$HERE" && realpath -m "$CHARACTER_DIR")" ;; esac
if [ ! -f "$CHARACTER_DIR/index.html" ]; then
  echo "WARNING: the character folder $CHARACTER_DIR has no index.html: the page will show no character. Fill it with  deploy/up.sh character ZIP  (the zip from the owner's Drive) or build it with  ui/tools/build_web.sh , then deploy/up.sh again. The stack starts anyway."
fi

"${RUN[@]}" "$@"
BIND="$(envval MIA_BIND 127.0.0.1)"; PORT="$(envval MIA_PORT 8585)"; SPORT="$(envval MIA_HTTPS_PORT 8586)"
HOSTS=(localhost)
if [ "$BIND" != "127.0.0.1" ]; then
  for ip in $(hostname -I 2>/dev/null); do case "$ip" in *:*) ;; *) HOSTS+=("$ip") ;; esac; done
fi
echo
echo "MIA is starting (it first waits for Ollama, the first start may download the models):"
for h in "${HOSTS[@]}"; do
  if [ "$h" = localhost ]; then
    echo "  http://$h:$PORT    https://$h:$SPORT   (self-signed certificate: the browser asks once)"
  else
    echo "  https://$h:$SPORT   (http stays on this machine)"
  fi
done
if [ "$BIND" = "127.0.0.1" ]; then
  echo "  other devices: MIA_BIND=0.0.0.0 in deploy/.env, then deploy/up.sh again"
fi
echo "  log: deploy/up.sh logs -f mia      stop: deploy/up.sh down"
echo -n "waiting for the page "
READY=""
for _ in $(seq 1 60); do
  if curl -s -o /dev/null -m 2 "http://127.0.0.1:$PORT/"; then READY=1; break; fi
  echo -n "."; sleep 2
done
if [ -n "$READY" ]; then
  echo " ready."
else
  echo " not yet. A model download can take long, and MIA waits for Ollama before its page starts; look at: deploy/up.sh logs -f mia"
fi
offer_first_account
