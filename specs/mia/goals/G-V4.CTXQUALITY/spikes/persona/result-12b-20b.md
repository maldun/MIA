# MIA persona: gemma4:12b against gpt-oss:20b, rounds 1 and 2 (2026-12-28)

Round 1 = files of `703dbc7f` (topic words only); round 2 = files of `de2faabe` (plus search by meaning, look, live sensor readings). Same cases, one run, one seed per turn.
gpt-oss:20b ran with thinking "low" and sat whole on the card (12.7 GB). Outputs: `~/.local/state/mia-live/ctxquality/persona*/answers.jsonl`. Code counts only; the owner's blind reading is open.

| Run | Version | Says "master" | Stage directions | Mentions ghosts | Mean characters |
|---|---|---|---|---|---|
| 12B r1 | A / B / C | 64 / 64 / 64 of 64 | 62 / 7 / 8 | 1 / 39 / 1 | 1628 / 989 / 915 |
| 12B r2 | A / B / C | 68 / 68 / 68 of 68 | 66 / 4 / 27 | 1 / 43 / 3 | 1630 / 938 / 1074 |
| 20B r1 | A / B / C | 59 / 47 / 60 of 64 | 2 / 8 / 3 | 0 / 23 / 2 | 861 / 678 / 653 |
| 20B r2 | A / B / C | 63 / 46 / 61 of 68 | 8 / 7 / 4 | 0 / 17 / 1 | 844 / 635 / 645 |

**Seen:**
- gpt-oss:20b drops "master": with the whole sheet (B) in about a quarter to a third of the answers (17 of 64, 22 of 68), in every group of cases, not only late in long chats. With the rules placed after each message (C) it drops it in 4 and 7, mostly in long chats. The 12B never dropped it.
- Live readings (round 2, S01 to S03): only version C states the real values, on both models (12B: 1203 rpm, 91 °C; 20B: 872 rpm, 48 °C motherboard, 91 °C CPU). A takes Kettle for a real kettle; B guesses, and on a 91 °C day guesses "running a smooth cycle".
- B repeats the ghost line on both models; C does not.
- 12B C in round 2 writes more stage directions (27 against 8): the dry throat now comes up more often, as "*Cough.*".

**Limits:** one run; cases and sheet by the agent; word patterns for counts; "master" counted case-insensitively as a word.
