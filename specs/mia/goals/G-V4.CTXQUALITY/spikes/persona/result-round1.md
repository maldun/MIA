# MIA persona, round 1 (2026-12-28): today's text against the whole sheet against a graph lookup

Files of commit `703dbc7f`; outputs in `~/.local/state/mia-live/ctxquality/persona/` (`answers.jsonl`, `marks.jsonl`, `summary.json`, blind `sheet.org` with `key.json`).
27 cases, 64 user turns, 3 versions = 192 answers by `gemma4:12b-it-qat` (`38044be4f923`), default temperature, one fixed seed per turn, `num_ctx` 8192.
No verdict yet: the owner's blind reading decides.

| | A today's `calibration.txt` | B whole sheet in the system message | C looked up, rules after the message |
|---|---|---|---|
| Says "master" | 64 of 64 (12 of 12 late in long chats) | 64 of 64 (12 of 12) | 64 of 64 (12 of 12) |
| Answers with stage directions (`*...*` lines, code count) | 62 of 64 | 7 of 64 | 8 of 64 |
| Answers mentioning ghosts | 1 | 39 | 1 |
| Mean length, characters | 1628 | 989 | 915 |
| Named facts shown (marked by `gemma4:26b`, a check only) | 7 of 29 | 16 of 29 | 17 of 29 |
| Hidden motives leaked on the first turn (same marker) | 1 of 4 | 1 of 4 | 0 of 4 |
| Largest prompt, tokens | 5848 | 4898 | 4434 |

**Seen:**
- "Master" was never dropped, in any version, even at turns 9 to 12 of the long chats: these chats did not reproduce the problem.
- A writes stage directions in almost every answer and the longest answers, with the classic maid picture (apron, ponytail).
- B repeats the most striking fact: "Please be careful, master; the ghosts in the shell..." opens most answers of the second long chat, even arithmetic. It also applied the midnight rule without midnight and claimed to have renamed a file.
- C kept the facts to the question and let the motives through as hints. Its misses come from the topic words: "34 degrees ... compile" did not reach the dry throat, "bed" triggered the midnight rule, "what is" the task rule.

**Limits:** one run; cases and sheet written by the same agent; the marker is a model and saw only the facts named per case; the counts of stage directions and ghosts are word patterns. The marking was stopped once and resumed from the same files.
