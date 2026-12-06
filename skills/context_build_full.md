---
name: context_build_full
version: 1
description: "Proposals for a context graph from one document: items, relations, definitions and facts, each with a passage of the document."
model: {profile: full, options: {num_ctx: 8192, temperature: 0, think: false}}
pipeline: context.build@1
tools: []
budget: {steps: 4000, seconds: 900}
status_block: false
---
