# G-V4.REPLAY: the owner's three acceptance walks (AC-1 to AC-3)

For the owner, in Firefox, on a throw-away local server (never the living MVP on 8686/8687). The Firefox script `tests/acceptance/test_graph_replay_browser.py` runs the same paths as TC-GA-109 to 111; this sheet is the human look. Each walk ends with a verdict line for you to tick or to note.

## Start the server (terminal 1)
```
/home/maldun/prog/Python/venvs/mia312/bin/python /tmp/claude-1000/-home-maldun-prog-Python-MIA/67ce4809-9069-4648-a6ed-765f7db8a9c7/scratchpad/replay_walk_server.py
```
It prints an address like `http://127.0.0.1:PORT/walk-login`. Open exactly that address in Firefox: it logs you in as `anna` (the owner) and sends you to the graph page. (The page itself has no login form, so opening `/graph/` directly answers `unauthenticated`.) Stop with Ctrl-C; the store is a temp folder, so starting again gives a fresh one at version 4.
The script lives in the session's scratchpad and may be cleared; if it is gone, ask for it again.

Pick the graph `cp2.multi` (at version 4).

## Walk 1 (AC-1, TC-GA-109, REQ-GA-132): three changes with reasons, played back
1. Start an editing session on `cp2.multi`.
2. Make three changes, each with a reason typed in the reason field (for example: rename one step, change one field, add one connection).
3. Keep the version (it becomes version 5).
4. Open the history and read the change list of version 5.
5. Play 4 to 5, to the end, and back.

Expect:
- [X] the three changes are listed in the order you made them, each with the owner, the time, the before and after values and its reason;
- [X] the playback shows each change in the picture and the end says it is identical to version 5.

## Walk 2 (AC-2, TC-GA-110, REQ-GA-133): two versions compared
1. Continue on the same graph. Make a second round that does three kinds of change: **add one step**, **remove one connection**, **change one field**; keep (version 6).
2. In the history compare an earlier version (for example 4 or 5) with version 6.

Expect:
- [X] the three differences are listed, each with its own kind and word (added, removed, changed);
- [X] each is marked in the picture in its own colour; a change that was made and undone between the two versions does not appear.

## Walk 3 (AC-3, TC-GA-111, REQ-GA-134): no way to alter or delete a change
1. Highlight a change in the change list.
2. Look at every control of the replay part. Press Delete and Backspace, double-click the entry, right-click it.

Expect:
- [X] only the seven controls of the replay part exist (no delete, edit or reason field on an entry);
- [X] no field opens; nothing in the history changed afterwards (reload the page and read the same list).

## What to report
Any difference from the expectations, in your words, with the walk number. A difference becomes a finding in REPLAY's `implementation-log.md` or the Verify report; I turn it into a failing test before any fix.
Notes:
The behavior of the buttons was weird: When going to "End" the back button would not bring one back.
Several changes like descripte are not possible every change make its own verion. Check if this is in the requirments,
I accepted it but it should be noted as feedback.


## Verdict (yours)
- [X] Walk 1 as expected
- [X] Walk 2 as expected
- [X] Walk 3 as expected
