#!/usr/bin/env bash
# A-382: close TD-80 in deferred.md at the merge of G-V4.DEPS. Run by the owner; commits nothing.
set -eu
cd "$(dirname "$0")/../../../.."
# only onto the file the draft was made from
echo "4c695093e999557fff529788c2894d6f95f9886df2b177b2acb75db8e3a08c5e  specs/mia/deferred.md" | sha256sum --quiet -c - || { echo "deferred.md changed since the draft, or A-382 is installed already; nothing done"; exit 1; }
python3 -I specs/mia/amendments/A-382/close_td80.py specs/mia/deferred.md
echo "installed: A-382 (TD-80 done)"
