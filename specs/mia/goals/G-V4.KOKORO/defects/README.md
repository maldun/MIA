# Planted defects of G-V4.KOKORO (TR-KOKORO-005, 012, 013, 014; Verify finding F-2)

| List | Requirement | Plants | Result 2026-12-26 (core `7cf20eb`) |
|---|---|---|---|
| `tr-005-contract-mocks.json` | TR-KOKORO-005, IF-406 to IF-410 | 18, one or more per contract check | all caught (IF-409-02 as a timeout of the suite) |
| `tr-005-database.json` | TR-KOKORO-005, IF-411 (no mock: the real backend) | 3 | all caught |
| `tr-012-import-scan.json` | TR-KOKORO-012 | 4 | all caught |
| `tr-013-quality-gate.json` with `gate_check.py` | TR-KOKORO-013 | 12, one per gate line | all caught, each by its own tool |
| `tr-014-behaviour.json` | TR-KOKORO-014 | 15 | 14 caught, **1 NOT CAUGHT** (below) |

**Not caught:** "MIA's model requests change in the model client (TC-017)". A change of the messages inside `mia_kokoro/pipeline_model.py` does not turn TC-KOK-017 red, because the corpus runs on a scripted model that stands where the model client stands. The same change in `pipeline.py` is caught. So TC-KOK-017 does not watch what the model client sends to the server.

## How to run
Never in a real checkout: the plants change the installed core and, for the contract mocks, files in `tests/helpers/mocks/`. Use a throw-away copy.
The path of the copy must not hold the word "mia" (the core's index stores paths, and TC-KOK-008 would report them).

```sh
W=~/.cache/kok-plants; git clone <MIA repository> $W/repo; cd $W/repo
M=/home/maldun/prog/Python/venvs/mia312; $M/bin/python -m venv --without-pip .venv
S=.venv/lib/python3.12/site-packages; cp -r $M/lib/python3.12/site-packages/mia_kokoro* $S/; echo $M/lib/python3.12/site-packages > $S/zz_mia312.pth
for l in tr-005-contract-mocks tr-012-import-scan tr-014-behaviour; do
    python3 -I tools/plant_defects.py specs/mia/goals/G-V4.KOKORO/defects/$l.json --root . --python $PWD/.venv/bin/python --timeout 300
done
```

`tr-005-database.json`: first start a throw-away `postgres:16` as `tools/contract_postgres.sh` does (local image, `--pull=never` before the image name) and set `MIA_TEST_DATABASE_URL`. Without it the suite skips and nothing is caught.

`tr-013-quality-gate.json`: in a throw-away clone of MIA-Kokoro at the pinned commit, with `gate_check.py` copied to its `tools/`:
`MIA_TEST_PYTHON=/home/maldun/prog/Python/venvs/mia312/bin/python python3 -I <MIA>/tools/plant_defects.py <this folder>/tr-013-quality-gate.json --root . --python python3`
The token of the secret plant is made up and written with a `\u` escape, so that the secret scan of this repository does not report the list itself.
The audit plant needs network (`pip-audit`).

The paths hold the pinned versions (`mia_kokoro-0.dist-info`, `7cf20eb6`); after a move of the core, a plant whose text is gone stops the tool with "nothing planted".
