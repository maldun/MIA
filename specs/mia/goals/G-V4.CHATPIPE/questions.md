# G-V4.CHATPIPE – neutral research questions (Explore, 2026-12-29)

Questions about the current system only; answered in a context that does not see the goal's ideas. Answers go to `research.md` with `file:line` references, on line `goal/v4` (worktree `/home/maldun/prog/Python/MIA/.claude/worktrees/goal-v4`) unless a branch is named.

## A. Graph path and the old runner
- A1. Which ways of running a skill exist today (old runner, graph path)? Where does each start, and which skills use which?
- A2. What can a stored graph express today: node kinds, branching (how many ways), calling another skill, streaming text to the chat, permissions per node?
- A3. How does a chat message reach a model today, from the web page to the spoken answer? Which modules, which pipeline, which code node?
- A4. What depends on the old runner (modules, tests, protected tests, interfaces IF-xxx)? What would break if it were removed?
- A5. What did G-V4.GRAPHAPI.RUN, .RULES and .CODE deliver or plan, and what of it is merged into `goal/v4`?

## B. Persona
- B1. Where does MIA's persona come from today (files, fallbacks, live store), and where in the code is it put into a model prompt?
- B2. In the persona spike (`origin/goal/v4.ctxquality`, `specs/mia/goals/G-V4.CTXQUALITY/spikes/persona/`): what was the input material, how was the graph made, how was it looked up per turn, how were live machine readings given to the model, which cases were used, how were they judged?
- B3. Which context graph code exists (building, storing, confirming, `read_context`), and what does it give a reader (items, versions, token limits)?

## C. Machine readings and permissions
- C1. Does any code read machine state (CPU temperature, fans, motherboard sensors, GPU)? How, and with which permissions?
- C2. How are tool and resource permissions declared and checked for a skill or a step today (internet gate, file access, trust levels, `started_by`)?
- C3. Which trust boundaries (TB-) and threat entries (THR-) exist for the chat and for tools?

## D. Chat behaviour today
- D1. How are history, memory, emotion keyword, penalties and voice handled per turn, and what is counted (messages, tokens)?
- D2. What changed in the chat code since 2026-12-05 (KOKORO, DEPS, others)?
- D3. Which tests cover the chat (protected and not), and which requirements (REQ-CHA-, IF-101, IF-201) do they check?
