# A-328 – the quality gate of the core (configuration)

Plan, quality baseline of G-V4.KOKORO (NFR-034, HR-012, REQ-KOK-046, REQ-KOK-047, TR-KOKORO-013). Draft in `specs/mia/amendments/A-328/`, installed by `bash tools/apply_amendment_a328.sh --do` (new files only). The tools themselves are pinned in `requirements-dev.txt` (commit `4042c100`, installed in the mia312 venv 2026-12-19; gitleaks as a container image pinned by digest).

## What it adds (4 files)
| File | What |
|---|---|
| `ruff.toml` | `dev-workflow/assets/ruff.toml` (DEP-6) with its numbers unchanged: line length 88, rules E W F I N D ANN B UP SIM C4 C901 PLR PLW RET PIE RUF S, McCabe 8, branches 8, returns 4, arguments 5, statements 30, Google docstrings; `src` and the test paths name the core (`mia_kokoro`, `mia_kokoro/tests/**`) |
| `pyrightconfig.json` | strict, Python 3.12, `include: ["mia_kokoro"]` |
| `tools/quality_gate.sh` | the one check command: autopep8 (88), ruff format, ruff check, nesting 3 (PLR1702, preview), pyright, ty (`--error-on-warning`), complexipy (cognitive 12), `constants_check.py` (DEP-6), bandit `-ll`, gitleaks (pinned image, no network), pip-audit on `requirements-core.txt`, and a search for per-line exceptions (`noqa`, `type: ignore`, `pyright: ignore`, `nosec`, `const-ok`, `gitleaks:allow`). One line per check; exit 0 clean, 1 findings, 2 cannot run |
| `requirements-core.txt` | the 10 third-party packages the core imports (import scan of the core's modules), at MIA's versions; what pip-audit audits; the core's own dependency file at REPO |

## The owner's decisions, 2026-12-19 (questionnaire; no D number, the D block is used up)
1. **pip-audit audits the core's own dependencies only** (`requirements-core.txt`), not MIA's `requirements.txt` (its 25 alerts stay in their own goal).
2. **No duplication check (jscpd):** not among the approved DEP-5 tools; duplication is judged in review. A gap against the workflow's standard (conventions §12), recorded here.
3. **The audit stays red:** Flask 3.1.0, lxml 5.3.0 and requests 2.32.3 have 5 advisories (PYSEC-2026-1377, -2151, -87, -1872, -2275; fixes 3.1.3, 6.1.0, 2.33.0). No exception and no bump inside KOKORO: TC-KOK-015 cannot pass until the dependency goal moves them, so that goal runs before KOKORO's Verify, or Verify records the step as open.

## Checked on a scratch copy (HEAD `d6648388` with the drafts and a stub package `mia_kokoro`)
- A clean stub (`__init__.py`, `constants.py` with `Final`, one typed and documented function): 11 checks ok, `audit` FINDINGS (the 5 advisories above).
- One planted finding per check (TR-KOKORO-013), each in its own run: pep8 (`x  = 1`), format (single quotes), lint (no docstring), nesting (4 levels), types and types-ty (`-> int` returning a text), cognitive (branchy loop), constants (`* 37`), sast (`shell=True`), secrets (a random `ghp_` token), exceptions (`# noqa`): every check reports FINDINGS on its plant.

## For the owner after `--do`
- Add the four files to the protected set of the project's settings (REQ-KOK-047), e.g. deny `Edit(/ruff.toml)`, `Edit(/pyrightconfig.json)`, `Edit(/tools/quality_gate.sh)`, `Edit(/requirements-core.txt)`. The agent does not edit permission settings.
- Then TC-KOK-015 can be written (its own amendment): the gate over the package gives 0 findings, and the four files equal this amendment.
