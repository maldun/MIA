#!/usr/bin/env bash
# The quality gate of the core `mia_kokoro` (G-V4.KOKORO, HR-012, REQ-KOK-046, TR-KOKORO-013; amendment A-328). PROTECTED: changed only by an
# owner's amendment, as ruff.toml and pyrightconfig.json. One command runs every check of DEP-5 over the package at the pinned versions
# (requirements-dev.txt) and reports each check on its own line; the limits are those of dev-workflow (DEP-6): line length 88, McCabe 8,
# cognitive complexity 12, nesting 3. No check may be weakened here: a raised limit, an exception or an excluded file is an amendment.
# Amendment A-368: two bandit tests are skipped for one file each (function `sast`); the ruff exceptions are in ruff.toml.
#   bash tools/quality_gate.sh [PACKAGE]      default PACKAGE: mia_kokoro. Exit 0: every check clean; 1: a finding; 2: the gate cannot run.
# Environment: MIA_TEST_PYTHON (default: the mia312 venv), SKILLS_DIR (default ~/.claude/skills), GITLEAKS_IMAGE (default: the pinned digest).
set -u
cd "$(dirname "$0")/.."
PKG=${1:-mia_kokoro}
PY=${MIA_TEST_PYTHON:-/home/maldun/prog/Python/venvs/mia312/bin/python}
BIN=$(dirname "$PY")
VENV=$(dirname "$BIN")
SKILLS=${SKILLS_DIR:-$HOME/.claude/skills}
GITLEAKS_IMAGE=${GITLEAKS_IMAGE:-ghcr.io/gitleaks/gitleaks@sha256:b109bc5f8f76a38196a3e413704fc5b9e3c32360bce4e4b603bd6f45b3721dbb}
[ -d "$PKG" ] || { echo "no package folder '$PKG' (the core is built by KOKORO.FOLDER)"; exit 2; }
for tool in autopep8 ruff pyright ty complexipy bandit pip-audit; do
    [ -x "$BIN/$tool" ] || { echo "missing $tool in $BIN: pip install --require-hashes -r requirements-dev.txt"; exit 2; }
done
command -v podman >/dev/null || { echo "missing podman (gitleaks runs as a pinned image)"; exit 2; }

failed=0
LOG=$(mktemp -d)
trap 'rm -rf "$LOG"' EXIT
check() {   # name, command...: runs the command, prints one line, keeps the output of a failing check
    local name=$1; shift
    if "$@" >"$LOG/$name" 2>&1; then
        printf '%-11s ok\n' "$name"
    else
        printf '%-11s FINDINGS\n' "$name"; sed 's/^/    /' "$LOG/$name" | head -40
        failed=1
    fi
}
no_exceptions() {   # no per-line exception anywhere in the package (REQ-KOK-046)
    ! grep -rnE --include='*.py' '#[[:space:]]*(noqa|type:[[:space:]]*ignore|pyright:[[:space:]]*ignore|nosec|const-ok)|gitleaks:allow' "$PKG"
}

# bandit has no per-file setting for these two tests: each excepted file gets a run of its own that skips only its one test (A-368)
sast() {
    local rc=0 constants="$PKG/sandbox_constants.py" runner="$PKG/sandbox_runner.py"
    "$BIN/bandit" -q -r "$PKG" -ll -x "$constants,$runner" || rc=1
    # B108: /tmp is the private tmpfs inside the sandbox, not the host's
    [ ! -f "$constants" ] || "$BIN/bandit" -q -ll --skip B108 "$constants" || rc=1
    # B102: exec of the script is what the runner is for; it runs inside the sandbox
    [ ! -f "$runner" ] || "$BIN/bandit" -q -ll --skip B102 "$runner" || rc=1
    return "$rc"
}

check pep8        "$BIN/autopep8" --max-line-length 88 --diff --exit-code -r "$PKG"
check format      "$BIN/ruff" format --check "$PKG"
check lint        "$BIN/ruff" check "$PKG"
check nesting     "$BIN/ruff" check --preview --select PLR1702 --config 'lint.pylint.max-nested-blocks = 3' "$PKG"
check types       "$BIN/pyright" --pythonpath "$PY" "$PKG"
check types-ty    "$BIN/ty" check --python "$VENV" --python-version 3.12 --error-on-warning "$PKG"
check cognitive   "$BIN/complexipy" "$PKG" --max-complexity-allowed 12 -q
check constants   "$PY" -I "$SKILLS/dev-workflow/scripts/constants_check.py" --src "$PKG"
check sast        sast
check secrets     podman run --rm --network=none -v "$PWD/$PKG:/scan:ro,Z" "$GITLEAKS_IMAGE" dir /scan --no-banner --redact
check audit       "$BIN/pip-audit" -r requirements-core.txt --no-deps --progress-spinner off
check exceptions  no_exceptions

[ "$failed" = 0 ] && echo "quality gate: clean" || echo "quality gate: findings (see above)"
exit "$failed"
