"""REPLAY's fault wrapper, contract level (G-V4.REPLAY, protected; TR-REPLAY-003, TR-REPLAY-008, D-714): wraps the store's record read (route 7's
answer as the real backend gives it) and changes only the item a fault names, never a kept record. The JavaScript twin for the page checks is
`replay_faults.mjs`; both use the same F1 entry. Each check asserts that its fault fired (`wrapper.fired[name] >= 1`).

    records = RecordFaults(read_changes, ["F1"])     # read_changes(graph_id) -> route 7 items; records(graph_id) -> the items with the fault
"""
import copy

# F1: a second entry of version 6 (sequence B) that changes var.in from a stale `before`
F1_ENTRY = {"n": 2, "op": "change_step", "target": "var.in", "before": {"type": "data", "value": "stale"}, "after": {"type": "data", "value": "z"},
            "reason": None}


def _f1(item):
    item["entries"] = item["entries"] + [copy.deepcopy(F1_ENTRY)]
    return item


def _f2(item):
    item["entries"] = []
    return item


FAULTS = {"F1": (6, _f1), "F2": (6, _f2)}


class RecordFaults:
    def __init__(self, read_changes, names):
        unknown = [n for n in names if n not in FAULTS]
        if unknown:
            raise ValueError("no fault %s at contract level (TR-REPLAY-003: F1 and F2)" % unknown)
        self.read_changes, self.names = read_changes, list(names)
        self.fired = {n: 0 for n in names}

    def __call__(self, graph_id):
        items = copy.deepcopy(self.read_changes(graph_id))
        for name in self.names:
            version, change = FAULTS[name]
            for i, item in enumerate(items):
                if item["version"] == version:
                    items[i] = change(item)
                    self.fired[name] += 1
        return items
