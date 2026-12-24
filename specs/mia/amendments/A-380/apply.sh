#!/usr/bin/env bash
# A-380: installs the checks of G-V4.DEPS into the protected places. Run by the owner; commits nothing.
set -eu
cd "$(dirname "$0")/../../../.."
[ ! -e tests/acceptance/deps ] || { echo "tests/acceptance/deps exists already, nothing done"; exit 1; }
! grep -q "^## G-V4.DEPS" specs/mia/test-requirements.md || { echo "TR-DEPS is installed already, nothing done"; exit 1; }
mkdir -p tests/acceptance/deps/data
cp specs/mia/amendments/A-380/tests/acceptance/deps/*.py tests/acceptance/deps/
cp specs/mia/amendments/A-380/tests/acceptance/deps/data/* tests/acceptance/deps/data/
{
    printf '\n## G-V4.DEPS (Plan step 3, 2026-12-24; A-380; prefix TR-DEPS-)\n\n'
    sed -n '/^### TR-DEPS-001/,$p' specs/mia/goals/G-V4.DEPS/test-requirements.md
} >> specs/mia/test-requirements.md
echo "installed: tests/acceptance/deps and TR-DEPS in specs/mia/test-requirements.md"
