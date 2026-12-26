# A-367 – IF-410 v3: not_logged_in is not IF-104's code

G-V4.KOKORO.FOLDER T-17 found: `contracts/IF-410-access-check.md` gives "(IF-104)" as the source of 401 `not_logged_in`, but IF-104 says `unauthenticated`. REQ-KOK-027 and IF-410 are what is built: the core answers `not_logged_in`; MIA translates it to her old word in `mia_graph_web.in_mias_words`.

## What changes (1 file)
The reference in the Errors table, the sentence "routes, answers and codes of IF-104 do not change", the title and status, and a history row v3. No operation, code, golden example or behaviour changes. No automated version rule exists (`decomposition.yaml` does not name IF-410); the version follows A-356.

## Not touched
The docstring of `tests/helpers/mocks/if_410_access_check.py` ("the status and code of IF-104") is protected and only a comment. IF-104 itself is unchanged.
