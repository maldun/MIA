#!/usr/bin/env bash
# A-381: new pins in requirements-core.txt and requirements-dev.txt; TC-KOK-015 reads the core pins from this folder. Run by the owner; commits nothing.
set -eu
cd "$(dirname "$0")/../../../.."
# only onto the files the drafts were made from
sha256sum --quiet -c - <<EOF || { echo "a file changed since the draft, or A-381 is installed already; nothing done"; exit 1; }
46cfb17676109393eb039db6cb82562e7420ad9afec303390ea27e20fa96efa6  requirements-core.txt
95ef2e73a2c6d0dc89027105cf523c6361c6b74e234393bbaadf0c97d0a2cd94  requirements-dev.txt
5d0ae48a5f9844e32267a4866897f1c9eb171faab2358cdefb36f00dcb2444df  tests/acceptance/kokoro/test_kokoro_quality.py
EOF
for f in requirements-core.txt requirements-dev.txt tests/acceptance/kokoro/test_kokoro_quality.py; do cp "specs/mia/amendments/A-381/$f" "$f"; done
echo "installed: A-381 (requirements-core.txt, requirements-dev.txt, test_kokoro_quality.py)"
