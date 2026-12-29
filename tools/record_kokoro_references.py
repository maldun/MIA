"""Records the references of G-V4.KOKORO at the cut (A-351; TC-KOK-010, 011, 017; TR-KOKORO-008 to 010): what MIA does before the separation.

Run it once, at the cut, in a checkout whose code is the head of `goal/v4.kokoro` before T-00 (no seam yet), with the living store's copy present:
    /home/maldun/prog/Python/venvs/mia312/bin/python tools/record_kokoro_references.py --out DIR

It writes into DIR (the owner installs DIR as tests/helpers/kokoro_refs/, protected):
- `references.json`: the header (commit, branch, date, sha256 of the living store's copy), the corpus of TC-KOK-017 (every scenario of
  tests/helpers/kokoro_corpus.py), the store readings of TC-KOK-010 (golden store and the living store's `db`), the replay outcomes of TC-KOK-011
  (every recorded run of the living store's copy);
- `golden-store.tar`: the golden store's files as built at the cut, so later readings read records written before the separation.
The corpus runs twice; a scenario that differs between the two runs stops the recording (the scripted model must make it repeatable).
Scripted model only: no model server, no network.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
import tarfile
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (REPO, os.path.join(REPO, "tests", "helpers"), os.path.join(REPO, "tests", "helpers", "mocks")):
    if path not in sys.path:
        sys.path.insert(0, path)

import kokoro_corpus as corpus  # noqa: E402


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="the staging folder (installed by the owner as tests/helpers/kokoro_refs/)")
    out = parser.parse_args().out
    if git("status", "--porcelain", "--untracked-files=no", "--", ".", ":!specs"):
        sys.exit("the checkout has changes outside specs/: record only on a committed head")
    if not os.path.exists(corpus.LIVE_TAR):
        sys.exit("no copy of the living store at %s" % corpus.LIVE_TAR)
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="kok-refs-") as work:
        live = corpus.live_copy(os.path.join(work, "live"))
        golden = corpus.golden_store(os.path.join(work, "golden"))
        first, second = corpus.scenarios(os.path.join(live, "conversion")), corpus.scenarios(os.path.join(live, "conversion"))
        unstable = sorted(name for name in first if first[name] != second.get(name))
        if unstable:
            sys.exit("scenarios that differ between two runs: %s" % ", ".join(unstable))
        references = {
            "header": {"commit": git("rev-parse", "HEAD"), "branch": git("rev-parse", "--abbrev-ref", "HEAD"), "recorded": datetime.date.today().isoformat(),
                       "recorded_by": "tools/record_kokoro_references.py", "amendment": "A-351", "live_tar_sha256": corpus.file_sha256(corpus.LIVE_TAR),
                       "scenarios": len(first)},
            "corpus": first,
            "store_reading": {"golden": corpus.store_reading(golden), "live": corpus.store_reading(os.path.join(live, "db"))},
            "replay": corpus.replay_outcomes(os.path.join(live, "runs"), os.path.join(live, "store")),
        }
        with tarfile.open(os.path.join(out, "golden-store.tar"), "w") as tar:
            tar.add(golden, arcname="golden")
    with open(os.path.join(out, "references.json"), "w", encoding="utf-8") as fp:
        json.dump(references, fp, indent=1, sort_keys=True)
        fp.write("\n")
    replay = references["replay"].values()
    print("references at %s: %d scenarios; golden %d and live %d records; %d runs (%d reproduced) -> %s"
          % (references["header"]["commit"][:8], len(first), sum(map(len, references["store_reading"]["golden"].values())),
             sum(map(len, references["store_reading"]["live"].values())), len(references["replay"]), sum(1 for v in replay if v == "reproduced"), out))


if __name__ == "__main__":
    main()
