# Versions of the core that MIA moved to

MIA names the core by one commit of https://github.com/maldun/MIA-Kokoro in `requirements.txt` (D-1032, D-1037). A move to another commit is the owner's decision
(REQ-KOK-051): one row per version MIA moved to, with the decision number that `review-log.md` records. `python3 -I tools/check_core_version.py` reports a named
commit without such a row. Change `requirements.lock` (`deploy/RUNBOOK.md`, 'The lock') in the same commit.

| Commit of MIA-Kokoro | Decision | Date |
|---|---|---|
| f818738d669799f7545c43df6347e981ecc0aeb0 | D-1038 | 2026-12-25 |
| 7cf20eb60fd5ec8cb02b7af4237b2aab68525441 | D-1062 | 2026-12-26 |
| 047b35586babfa85c59bc5cc476fb05256a17a07 | D-1085 | 2026-12-29 |
| b753f199188d2686ad18c05118e1541fbadfb499 | D-1088 | 2026-12-30 |
| 10119aaf23929a2aa1be5303d817746e90b24e5b | D-1091 | 2026-12-31 |
| 7203dba191eac55ebb5b220c997d1d94a11cd16e | D-1093 | 2026-12-31 |
| ef8d8a7ae82d8e8296318c75d43f41cd1be60c04 | D-1095 | 2027-01-01 |
| 279ce500907106c48cc9a75df0eb7d2c3c4e61d6 | D-749 | 2027-01-01 |
| 90858f709a515dba86cf531ad568354b6b3b02bf | D-1100 | 2027-01-02 |
