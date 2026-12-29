# Which skill files and library entries travel with the core (HLS Q-7)

**Status:** Q-7 rows decided 2026-12-13; the rest draft for the owner's decision (Plan step 2, 2026-12-13). Written from the file names, the manifests and the code that loads each entry; the contents of the skill files and library entries were not read. "Open" means the loaders do not settle it. The reuse map (step 6) takes the decided list as its first rows.

Rule proposed in the HLS: what only a core-owned part uses goes with the core as its default library, and an agent may replace it; what only MIA's parts use stays hers.

## `skills/` (17 files)
| Skill file | Loaded by | Proposed owner | Note |
|---|---|---|---|
| `context_build.md`, `context_build_full.md` | `context_builder.py`, `skill_converter.py`, `graph_api_v2.py` | core | the context-graph builder's skills |
| `extract_claims.md`, `extract_claims_rules.md` | `extraction.py`, `skill_converter.py` | core | generic tool (D-965) |
| `verify_claim.md`, `verify_computable.md` | `skill_converter.py` | core | generic tool: verification |
| `chat.md`, `check_speech.md`, `memory_write.md` | `communicator.py`, `skill_converter.py`, `memory_records.py`, `graph_import.py` | MIA | her chat, speech rules and memory; three of the nine UI skills of the old runner |
| `review_abstract.md`, `review_full.md`, `review_keywords.md`, `review_section.md`, `review_summary.md` | `skill_converter.py`, `graph_import.py` | MIA | her `review` extension; UI skills of the old runner |
| `summarize.md` | `communicator.py`, `chat_service.py`, `skill_converter.py` | MIA | called from her chat |
| `plan_question.md` | `skill_converter.py` only | MIA (owner 2026-12-13) | used by the planning pipelines `plan.*`; whether planning is generic is open |
| `research.md` | many modules, among them `core.py`, `harness.py`, `research_chat.py` | MIA (owner 2026-12-13) | the word is common; loaders to be read one by one in the reuse map |

## `library/`
| Entry | Proposed owner | Note |
|---|---|---|
| `nodes/check.*` (12 nodes), `nodes/code.*` except `code.converse` (about 40 nodes: gates, chunking, claims, tally, read_context, hard checks ...) | core | generic steps of the runner and the generic tools |
| `nodes/code.converse` | MIA | the chat step; reaches a run through the agent's injected `converse` function (research §6) |
| `pipelines/context.build`, `extract.llm`, `extract.rules`, `verify.*` (single, cops, jury, trial, consistency, computable, number_gate) | core | generic verification and extraction pipelines |
| `pipelines/chat`, `behaviour.speech`, `memory.write`, `summarize`, `review.*` (abstract, full, keywords, section, summary) | MIA | her skills as pipelines |
| `pipelines/plan.*` (checked, free, typed), `research.*` (baseline, decompose, escalate, typed) | MIA (owner 2026-12-13) | lookup and search belong to her extensions (`extensions/lookup`, `search`); the pipelines may be generic |
| `source_trust.json` | core | the core's own record `source_trust` (findings §2) starts from it |
| `behaviours.json`, `voice_lines.json`, `voice_line_texts.json` | MIA | her behaviours and voice lines |
| `extensions/lookup`, `extensions/review`, `extensions/search` (folders with entry modules) | MIA | skills as extensions of her chat service (REQ-WFM-039); the loader `extension_loader.py` is the core's |

## What follows
- The four open rows (`plan_question`, `research`, `plan.*`, `research.*`) were decided by the owner on 2026-12-13 (Q-7 in the reuse review): the code modules that run them (`research.py`, `plans.py`, `research_score.py`, `web_tools.py`, `sandbox.py`) stay in the core as generic functions, the skill files and library entries stay with MIA until a second agent needs them; an agent may then ask for them as a default of the core by a later decision.
- A skill file or library entry that moves changes no content: structure only (D-964). The default library of the core is the one directory the core ships (`DEFAULT_LIBRARY_DIR`, `DEFAULT_SKILLS_DIR` in `constants.py`); an agent names its own directories in its settings (HR-002).
