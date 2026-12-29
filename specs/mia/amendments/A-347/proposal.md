# A-347 – Threat model: the Docling reader (slice S1a)

Proposed by the agent of G-V4.CTXQUALITY, 2026-12-27, at the owner's request in chat. Status: proposed until installed with `apply.py --do --approved-by "<your name>"`.

## Why
Verification finding F-02: S1a sends untrusted PDFs to Docling, and no threat entry covered it (the goal's threat model was written for S1 only). The container is hardened in `89a09660`.

## Changes, all in `specs/mia/goals/G-V4.CTXQUALITY/threat-model.md`
1. The introduction names slice S1a's boundary.
2. A row `TB-reader` in the trust boundaries table.
3. The entry `THR-022` (Status: Draft), with mitigation, red-team case RT-010 and residual risk.

THR-007 in `specs/mia/threat-model.md` is not changed; the goal's entries move there at the merge.

## To decide with it
- **The reader can call mia** (residual risk in THR-022): the internal network works both ways, and the default configuration has no login. Read from the configuration, not tried. Closing it needs more than a compose setting (a login, or mia refusing calls from that network).
- **NFR-3 says "isolating sandbox".** By installing this you accept the hardened container as that for Docling. If you do not, Docling has to move into the wall or be switched off.

## Install
    cd /home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4-ctxquality
    python3 specs/mia/amendments/A-347/apply.py
    python3 specs/mia/amendments/A-347/apply.py --do --approved-by "<your name>"

The first call is a dry run. The second prints the commit command. The threat model is signed (`Status: Approved`): check it and sign it again with requirement-sign if you want the new entry covered.
