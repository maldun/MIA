"""The import of a skill's converted pipeline as its stored graph (N-2.3, G-V4.GRAPHSTORE.MIGRATION; REQ-WFM-216 to 221). STUB.

The names are those of specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/interface.md, fixed by the red acceptance tests (Plan step 4, D-570).
import_skill raises NotImplementedError until the tasks of plan.md build it.

- import_skill(core, skill_name, store, records=None, agree=False, author="import") -> {"status", "graph", "version", "differences", "reason"}
- UI_SKILLS: the nine user-interface skills, which stay on the old runner (skill_converter.UI_REASON)
"""

NOT_BUILT = "not built yet (G-V4.GRAPHSTORE.MIGRATION)"

# the 15 skills without the six that have an equivalence requirement (skill_converter.SUITE_OF)
UI_SKILLS = ("chat", "check_speech", "memory_write", "review_abstract", "review_full", "review_keywords", "review_section", "review_summary", "summarize")


def import_skill(core, skill_name, store, records=None, agree=False, author="import"):
    raise NotImplementedError(NOT_BUILT)
