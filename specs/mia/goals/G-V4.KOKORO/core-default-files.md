# Files that move from MIA to the core (T-24, REQ-KOK-052)

**Status:** Approved (date 2026-12-25), for the owner's confirmation. Moved unchanged, not copied. Derived from the node references of the pipelines; Implement checks each file against its loaders.

## Skills (6): what the context builder, extraction and verification load
`context_build`, `context_build_full`, `extract_claims`, `extract_claims_rules`, `verify_claim`, `verify_computable`

Changed after the confirmation (D-1060): the last four were first listed as staying. The core finds no skill unless it is in the agent's folders, so without them a second agent needs MIA's files.

## Pipelines (10)
`context.build`, `extract.llm`, `extract.rules`, `verify.computable`, `verify.consistency`, `verify.cops`, `verify.jury`, `verify.number_gate`, `verify.single`, `verify.trial`

## Nodes the pipelines use (30)
`check.number`, `check.script`, `code.anchor_claims`, `code.check_chunk`, `code.chunk_document`, `code.collect_record`, `code.describe_data`, `code.experts`, `code.extract_claims_rules`, `code.flag_document`, `code.gate_abstain`, `code.gate_check_line`, `code.gate_chunk`, `code.gate_evidence`, `code.gate_prepare`, `code.gate_record`, `code.merge_chunks`, `code.read_document`, `code.sequence`, `code.tally`, `code.tidy_claims`, `view.argue`, `view.builder_definitions`, `view.builder_items`, `view.extract_claims`, `view.fix_check_script`, `view.judge`, `view.rebut`, `view.verdict`, `view.write_check_script`

## The other generic checks (10)
`check.arithmetic`, `check.citation`, `check.date_claim`, `check.injection_signals`, `check.quote_in_source`, `check.schedule_overlap`, `check.schema_valid`, `check.script_web`, `check.unit_conversion`, `check.web_confirm`

## Data (1)
`library/source_trust.json`

## Stays in MIA
Every other skill, pipeline and node: chat, speech, memory, review, summarize, plan and research (owner 2026-12-13), `code.converse`, behaviours and voice lines.
