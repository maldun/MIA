"""The context-graph builder (N-6.1, G-V4.BUILDER): read, chunk, ask, check, merge, the read stage. Stub for the red tests of A-292;
the interface is described in tests/acceptance/builder_common.py and is built by the tasks of plan.md."""

DEFAULTS = {}          # the limits (REQ-CGB-022): set by the task
MEASURED = ()          # the measured pairs (REQ-CGB-030): set by the task


class Refused(Exception):
    """a document the builder refuses: code unknown_format, no_text or not_utf8"""

    def __init__(self, code, detail=None):
        super().__init__(code if detail is None else "%s: %s" % (code, detail))
        self.code, self.detail = code, detail


def _todo(*args, **kwargs):
    raise NotImplementedError("G-V4.BUILDER: not built yet (red tests of A-292)")


read_document = chunk = ask_items = ask_definitions = check = flag = checked = build = saved_version = read_context = _todo
