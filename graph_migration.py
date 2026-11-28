"""The move of the old graph documents into the stored form (N-2.3, G-V4.GRAPHSTORE.MIGRATION; REQ-WFM-200 to 215, REQ-WFM-228). STUB.

The names are those of specs/mia/goals/G-V4.GRAPHSTORE.MIGRATION/interface.md, fixed by the red acceptance tests (Plan step 4, D-570). Every
function raises NotImplementedError until the tasks of plan.md build it, so the checks fail on it and never on an ImportError.

- to_stored(graph_id, doc, kind="workflow") -> {"graph": <stored form>} | {"refused": {"rule", "detail"}}
- move_documents(storage, author="migration") -> report; real_move(storage) -> report (kind `real`)
- trial(live_backend, folder=None) -> (report, folder) (kind `trial`, on a copy in a new files store)
- fingerprint(backend) -> SHA-256 hex of the old rows of `workflows` and `context_graphs`
- write_report(report, folder) -> (json_path, txt_path)
- remove_old_rows(storage, report_path, archive_folder) -> {"removed", "archive"}; refuses with MigrationRefused
"""

NOT_BUILT = "not built yet (G-V4.GRAPHSTORE.MIGRATION)"


class MigrationRefused(Exception):
    """a removal of the old rows that is refused; the text starts with `not a real-move report` or `the old rows changed since the report`"""


def to_stored(graph_id, doc, kind="workflow"):
    raise NotImplementedError(NOT_BUILT)


def move_documents(storage, author="migration"):
    raise NotImplementedError(NOT_BUILT)


def trial(live_backend, folder=None):
    raise NotImplementedError(NOT_BUILT)


def real_move(storage):
    raise NotImplementedError(NOT_BUILT)


def fingerprint(backend):
    raise NotImplementedError(NOT_BUILT)


def write_report(report, folder):
    raise NotImplementedError(NOT_BUILT)


def remove_old_rows(storage, report_path, archive_folder):
    raise NotImplementedError(NOT_BUILT)
