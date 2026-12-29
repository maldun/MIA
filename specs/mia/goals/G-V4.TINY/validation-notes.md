# G-V4.TINY validation notes (owner)

Validation of `/tiny!` in daily use on the living MVP (https://localhost:8687), 2026-11-29 to about 2026-12-06 (one week of gaming evenings), D-819. The outcomes to watch are OC-1 to OC-4 in `goal.md`. Evidence from the MVP counts as current-state: each line carries the version from the About box (`dev+…`).

## How to note
One line per observation: time, version, what you did, what happened, run ID if one is shown. Good and bad both count. Examples:
- `2026-11-30 21:10 dev+7429c0cc /tiny! confirmed, header says tiny, answer in ~3 s while gaming (OC-1)`
- `2026-11-30 21:25 dev+7429c0cc asked "what do you remember about me": wrong fact "owns a boat" (memory on)`

What to look at: that chat, the `/time!` update, her spoken lines and (memory on) what she remembers come from the small model (OC-1); a skill run still uses its own model (OC-2); `/light!` or `/full!` switches back and `llama3.2` is no longer loaded (`ollama ps`) (OC-3); answer times and game smoothness while tiny runs on the CPU.

## Before every merge into goal/v4 (the refresh deletes the MVP's data)
Copy the run log, chat log, memories and feedback log out (outside git; run logs are confidential):

```
bash -c 'S=~/.local/state/mia-live/mia-live; V=$(. $S/current.env; echo $PREV_VOLUME); M=$(podman volume inspect -f "{{.Mountpoint}}" $V); O=~/.local/state/mia-live/validation-tiny/$V; mkdir -p $O && podman unshare cp -a $M/runs $M/chat_log.jsonl $M/memories.json $M/feedback_log.jsonl $O/ && podman unshare chown -R 0:0 $O && echo copied to $O'
```

The first copy (dev+7429c0cc, the Deploy smoke runs) was made 2026-11-29 23:07 into `/home/maldun/.local/state/mia-live/validation-tiny/mia-live-data-7429c0cc-20261129-223652/`.

## structured_memory on for one or two sessions (D-819 (4))
On: add `"structured_memory": true` to `deploy/setup_cfg.local.json` (this machine's settings, not in git; it applies to the next refresh) **and** to the running MVP's copy `<PREV_CHECKOUT>/deploy/setup_cfg.local.json` (path in `~/.local/state/mia-live/mia-live/current.env`), then restart only MIA in the MVP: `podman restart mia-live_mia_1` (the page answers again after a short wait; log in again). Off: remove the key from both and restart the same way. Note the on and off times here. Memories written while it is on can be wrong (FB-11); they stay in the MVP until the next refresh.

## Observations
- 
