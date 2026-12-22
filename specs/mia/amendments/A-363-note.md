# A-363 – TC-KOK-013: the developer description, its trust statement and its examples

G-V4.KOKORO.FOLDER T-18. Verifies REQ-KOK-043 and REQ-KOK-049. One new protected file: `tests/acceptance/kokoro/test_kokoro_description.py`.

## What it fixes (the owner can change each before installing)
- Place: `mia_kokoro/README.md`, so that the description goes with the core to its own repository. Another place is a one-line change (`DESCRIPTION`).
- Trust statement: "a transform the owner marks trusted runs with the agent's own rights" (case, line breaks and `*`, `_`, backticks ignored), under a heading that contains "trust".
  REQ-KOK-043 says the exact words are listed in the test requirement, but no test requirement lists them; this sentence is taken from the requirement's text.

## Format the description must use
- An example is a block fenced as `python`, followed (only blank lines between) by a block fenced as `output` with exactly what it prints (trailing spaces ignored). Every `python` block is an example; show code that is not to run under another language tag.
- All examples run in order in one fresh interpreter: names carry over.
- The import path holds `mia_kokoro` and the installed libraries, nothing of the repository: no `library/`, no `skills/`, no MIA module. An example writes the pipelines and skills it needs. The working folder is empty at the start.
- No connection can be opened: a model in an example is a scripted one, defined in the description.
- At least one example.

## Owner decision
The strict path (only `mia_kokoro`) means the description has to show how a pipeline is written. If it may use the repository's `library/` instead, the test must copy it in; that would tie the description to MIA's library entries, which stay with MIA.

## Validity (scratch copy of 188cdcbd, 2026-12-22)
- Without the description: 2 of 3 red with "does not exist yet (FOLDER T-18)"; the third (the check's own ability to fail: wrong output, missing output block, a connection, statement in the wrong chapter) passes.
- With a sample description (build, one store write and read, the trust chapter): 3 of 3 OK.
