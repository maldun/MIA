# A-302: the HLS and plan wording meets the requirements (G-V4.BUILDER, 2026-12-01, T-05, D-941)

Status: **drafted; for the owner's install.**

- Finding of T-05: HR-007 says the read stage reads "the latest confirmed version" without a pin; the approved REQ-CGB-034 says "the newest version", and the code follows the requirement. Proposed items are filtered at every version (REQ-CGB-038), so "confirmed" belongs to the items, not the version. The HLS key decisions and `plan.md` (T-05) name the slot `{{context}}`; D-941 makes it `{{context.text}}` of the read stage's output `{event, text, items}`.
- Change: `high-level-spec.md` (HR-007 text and its Changed line, the key decision on template slots), `plan.md` (T-05 line). No requirement, test or behaviour changes.
- Not changed: the comment in `architecture.sysml` (ContextReadStage, "the `{{context}}` slot") is a comment; it can follow at the next model change.
- Install: `bash tools/apply_amendment_a302.sh` (diff), then `--do`; commit as "plan: A-302 installed".
