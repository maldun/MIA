# A-407: the Docling time limit is the option `reader_docling_seconds` (G-V4.CTXQUALITY, slice S1b, 2026-12-29)

Status: proposed (the owner installs it; nothing is installed). Patch: `specs/mia/amendments/A-407.patch` (1 file); installer: `tools/apply_amendment_a407.sh`.

- From: the owner's answer of 2026-12-29 (the time limit is a setting with a default): REQ-CTQ-055 (the option, default 120) and REQ-CTQ-056 (a bad value stops the start); TR-CTQ-023 (options only through a `setup_cfg.json` file, never as an argument).
- Changes the finished protected check TC-CTQ-026 of `tests/acceptance/test_read_step.py`: it passed `timeout=120` as an argument, which TR-CTQ-023 forbids, and it had no case for the option or a bad value.
- Approver: a named person; `tools/apply_amendment_a407.sh --do --approved-by "<name>"` refuses to run without one.

## What it changes
1. `tests/acceptance/test_read_step.py`, interface text: `read_pdf(path, docling=None, pdftotext=None, clock=time.monotonic, config=None)`; the `timeout` argument is gone; `config` is the path of a `setup_cfg.json`; `config.load(path)` raises `ValueError` naming `reader_docling_seconds`.
2. The existing case (a) to (c): the three `timeout=120` arguments are removed; the case now also carries REQ-CTQ-055 and shows the default (121 s falls back, 5 s does not, no option set). The 120 in the assertion is the default, not a hard-coded argument.
3. New case (d), `test_the_time_limit_is_the_option_of_the_file`: a `setup_cfg.json` with 30; a 31 s stand-in falls back (fallback names 30), a 29 s one does not.
4. New case (e), `test_a_bad_time_limit_stops_the_start`: `config.load` refuses 9, 0, -1, 2.5 and "long" with a message naming `reader_docling_seconds`, and loads 10.

## Searched and not changed (no conflict)
- `tests/acceptance/test_review_core_term_and_measure.py`: no Docling time, `timeout` or 120.
- `tests/test_paper_reader.py` (not protected): calls `read_pdf(..., timeout=60)` at line 235; it is the implementer's to keep or change in task T-S1b-02 (the default argument may stay as a seam, the protected check just no longer uses it).
- `test-spec.md` and `requirements.md` of CTXQUALITY already hold (d), (e), REQ-CTQ-055, 056 (not in this patch).

## Checks run before this proposal (scratch copy of the tree, no model, no Docling server)
- `git apply --check` of the patch on the worktree: clean.
- `test_read_step.py` in the scratch tree: (a) to (c) green (the unchanged `paper_reader.py` still has its default of 120); (d) red: `read_pdf()` has no `config` argument; (e) red: `config.load` accepts 9; TC-CTQ-024 skipped (private samples). Green when T-S1b-02 is built.

## Open for the owner
- The seam is my assumption: the option reaches ReadStep through `read_pdf(..., config=<path of setup_cfg.json>)` and the refusal is `config.load` raising `ValueError`. If the backend's start code validates elsewhere, or the reader reads the file by a path from the environment, the test changes with it.
- REQ-CTQ-056 says "whole number": `True` and `30.0` are not tested.

## Install
Look: `bash tools/apply_amendment_a407.sh`. Install: `bash tools/apply_amendment_a407.sh --do --approved-by "<name>"`.
