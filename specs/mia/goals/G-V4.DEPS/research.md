# Research: known flaws in MIA's dependencies (G-V4.DEPS)

2026-12-23, branch `goal/v4.deps` at `98ebc637`. Read-only for the product; the trial below ran in temporary copies outside the repository. Advisories from OSV and PyPI on that day, asked by package name and version only.

## Questions
1. Which packages with known flaws does MIA install or ship, and where is each version decided?
2. Does MIA's code reach the flaw?
3. Which version removes it?
4. Do these flaws account for the 25 alerts of TD-80?

## Summary
- The Python packages have **6 distinct advisories in 4 packages**: Flask 2, requests 2, lxml 1, Markdown 1. The first three are the known 5; Markdown is new and not covered by the quality gate (it is not a core package).
- **No path to any of the 6 was found in MIA's code.** All 6 have a fixed release older than two weeks.
- **The owner's alert list (`vulnerabilities.md`, 2026-12-23) has 6 entries, and they are exactly these 6.** The 25 of TD-80 (1 critical) no longer holds; where that count came from was not found: the pins of 2026-11-12 give the same 6, the large requirements file from before 2026-10-20 gives 222.
- **The new versions work, with one more change than expected:** Flask 3.1.3 breaks Flask-SocketIO 5.5.1, which must move to 5.6.1 (trial below).
- **Vendored JavaScript is audited by nothing.** DOMPurify 3.1.6, which cleans model and web text in the chat page, has **25 advisories** (no link to the 25 of TD-80: the severities differ and none is critical). MIA's two calls do not use the options they need, as far as the summaries and the nine advisories read in full show.
- The image installs newer indirect packages than the test venv, because only direct packages are pinned: what is tested is not exactly what is shipped.
- GitHub reads the default branch. A fix on `goal/v4.deps` closes an alert only when it reaches `master`.

## Python packages with advisories
Installed in the venv `mia312` and in the image `localhost/mia:dev` alike.

| Package | Advisory | Flaw | Reached by MIA? | Fixed in | Newest |
|---|---|---|---|---|---|
| Flask 3.1.0 | PYSEC-2026-1377 (CVE-2025-47278) | with fallback keys the wrong key signs | no: no secret key or fallback key is set (search) | 3.1.1 | 3.1.3 (2026-02-19) |
| Flask 3.1.0 | PYSEC-2026-2151 (CVE-2026-27205) | missing `Vary: Cookie` when the session is read | no use of Flask's session in MIA's code (search); Flask-SocketIO's own use was not read | 3.1.3 | |
| requests 2.32.3 | PYSEC-2026-1872 (CVE-2024-47081) | `.netrc` credentials leak through a crafted address | the web tools do fetch foreign addresses, but there is no `~/.netrc` on the host or in the image `localhost/mia:dev` | 2.32.4 | 2.34.2 (2026-05-14) |
| requests 2.32.3 | PYSEC-2026-2275 (CVE-2026-25645) | predictable temp file in `extract_zipped_paths` | not called by MIA (search) | 2.33.0 | |
| lxml 5.3.0 | PYSEC-2026-87 (CVE-2026-41066) | `iterparse()` and `ETCompatXMLParser()` read local files | neither is used; `scholar.py:453` sets `resolve_entities=False`, `mia_kokoro/web_tools.py:889` parses HTML | 6.1.0 | 6.1.1 (2026-05-18), 6.2.1 (2026-11-29) |
| Markdown 3.7 | PYSEC-2026-89 (CVE-2025-69534) | malformed text raises an uncaught error | no: the app converts only the fixed text `*MIA*` (`web_app.py:854`); the other call is a self-test in `utils.py:213` | 3.8.1 | 3.11.4 (2026-11-25) |

Every fixed and newest version above has no advisory on this day.

The image also carries pip 25.0.1 from its base image, with 6 advisories (fixed by 26.2). pip runs while the image is built, not in the app. The venv has pip 26.2.2.

## Vendored JavaScript
| Library | Version | Advisories | Note |
|---|---|---|---|
| DOMPurify | 3.1.6 | 25 (1 high, 17 moderate, 7 low) | `templates/static/chat/markdown.js:49` and `:71` pass text and explicit allow lists; no `IN_PLACE`, `SAFE_FOR_TEMPLATES`, `setConfig`, function-form options or custom elements. Three concern cleaned text put inside raw-text elements, which was not seen. No advisory remains at 3.5.0 (2026-11-22) and 3.5.1 (2026-12-02); 3.5.2 is 3 days old |
| socket.io-client | 4.7.5 | 0 itself; 2 high in its bundled socket.io-parser | the bundled parser version is **inferred** (`~4.2.4`), not read from the file; the page talks only to MIA's own server. Fixed in parser 4.2.7; which client build bundles that is open |
| marked | 12.0.2 | 0 | |
| vis-network | 10.1.2 | 0 | its bundled parts were not checked |

## Trial of the new versions (D-1041)
Two clones of `98ebc637`: one on `mia312` (old), one on a temporary venv with the same packages except those below. The browser, PostgreSQL and podman modules ran on the new versions only.

| Package | Old | Trial |
|---|---|---|
| Flask | 3.1.0 | 3.1.3 |
| Flask-SocketIO | 5.5.1 | **5.6.1** (2026-02-21) |
| requests | 2.32.3 | 2.34.2 |
| lxml | 5.3.0 | 6.1.1 |
| Markdown | 3.7 | 3.11.4 |
| DOMPurify | 3.1.6 | 3.5.1 |

**The conflict:** Flask 3.1.3 makes `session` of the request context read-only; Flask-SocketIO 5.5.1 (and 5.6.0) sets it, so every socket event fails (`AttributeError: property 'session' of 'RequestContext' object has no setter`; 9 test modules red, 40 errors and 3 failures). 5.6.1 is the first release that handles it. Flask 3.1.2 would avoid the conflict but keeps CVE-2026-27205. 5.7.1 and later need python-socketio 5.18.

| Tests on the new versions | Result |
|---|---|
| independent Python modules (388 modules, 3572 tests) | green but for the 3 below, which are red on the old versions too |
| browser, PostgreSQL and podman modules (60 modules, 553 tests) | green, 4 tests skipped; not run on the old side |
| JavaScript (404 tests) | green, as on the old side |
| `test_checkout_untouched.py` (alone) | green, as on the old side |
| pip-audit of the new `requirements-core.txt`, and of the whole trial venv | no flaw; the venv's own pip 26.1.2 aside |

Red on both sides: `test_make_voice_lines.py` (the clone's folder is called `MIA`), TC-RCX-013 (branch diff, known), `test_kokoro_quality.py`. In the last one the gate itself is clean on the new versions; what stays red is TC-KOK-015's comparison of `requirements-core.txt` with its amendment, so the new pins there need an amendment.

Not covered: 13 modules that start the release image (it holds the old versions), real model runs, listening to the voice, a look at the page by a person.

## Where versions are decided
| File | Decides | Pins |
|---|---|---|
| `requirements.txt` | the image, the venv | direct packages; 5 of them only as a lower bound (numpy, scipy, praat-parselmouth, onnxruntime, kokoro-onnx) |
| `requirements-db.txt` | the image, the venv | `psycopg[binary]>=3.2,<4` |
| `requirements-core.txt` | nothing is installed from it; the quality gate audits it | 10 exact pins, must equal `requirements.txt` |
| `requirements-dev.txt` | the venv (gate tools) | exact, with hashes; holds `requests==2.32.3` too |
| `requirements-browser.txt` | the venv | playwright 1.64.1, no advisory |
| `tests/browser/Containerfile` | the browser test image | selenium 4.25.0, no advisory; Debian's chromium as of the build |
| `tools/sandbox/Containerfile` | the sandbox image | Fedora's python3, no Python packages |
| `templates/static/package.json` | nothing | no dependencies |
| `templates/static/vendor/VENDOR.md`, `graph_app/vendor/README.md` | the vendored files | version and SHA-256, with an update recipe |

Indirect packages (Werkzeug, Jinja2, urllib3, ...) are pinned nowhere for the app. Venv and image differ today, for example httpx 0.28.1 and 0.29.0, onnxruntime 1.31.0 and 1.32.0, python-dateutil 2.9.0 and 4.0.0. None of the versions found has an advisory.

`requirements-core.txt`, `requirements-dev.txt` and `requirements-browser.txt` are not on `origin/master` yet. Once they are, GitHub may report the same flaw once per file.

## Existing utilities and patterns to reuse
- `tools/quality_gate.sh`, step `audit`: pip-audit over `requirements-core.txt` only (D-1025). pip-audit does not see JavaScript.
- The owner's rule of `requirements-browser.txt`: a release at least two weeks old at install.
- `VENDOR.md`, "Updating": how a vendored file is replaced and tested.

## Constraints and risks found
- lxml 5 to 6 is a major step. MIA uses it in two places (above); `tests/test_scholar.py` and `tests/test_web_tools*.py` exist for them.
- OC-2 as worded ("every open report is fixed when the goal ends") cannot be seen on GitHub at the merge into `goal/v4.kokoro`, only after `master` is pushed.
- No model, prompt or `ollama` version is touched by the 5 packages. An eval run looks unnecessary; recorded requests and replies (TC-KOK-010, 011, 017) compare the behaviour.
- `tests/test_check_free.py:84` contains `Flask==3.1.0` as sample text, not as a pin.

## Not investigated
- Debian packages of the images, chromium, the Ollama, PostgreSQL and SearXNG images of `deploy/compose*.yaml`.
- 16 of the 25 DOMPurify advisories beyond their summary line.
