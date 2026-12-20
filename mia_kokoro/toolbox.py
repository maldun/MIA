"""The toolbox of the Workflow management (N-2.3, G-V2.TOOLBOX T-01 to T-05): one entry per transform ID, with a trust status and a lifecycle.

The toolbox keeps no state of its own: entries, versions, trust and lifecycle live in the library part `transforms` of IF-203 v1 (tests: tests/helpers/mocks/if_203_transforms.py),
so the real library of T-06 replaces the mock without a change here. T-01 is done; T-02 to T-05 add their rules (marked below) to this module.
- Toolbox(library, is_owner, events): `is_owner(account)` says whether an account is the owner (REQ-WFM-066), `events.record(event)` takes the event of REQ-WFM-093 (IF-401).
- import_transform(text, author) -> the transform ID; the exchange form is one JSON text with id, version, inputs, outputs and code (a field `status` in it is ignored);
  a text that fails the exchange schema raises ToolboxError("invalid_file") naming the first problem and stores nothing; an ID that exists with an equal or lower version raises ToolboxError("duplicate_id") naming the ID; a higher version replaces the code, keeps trust and lifecycle and clears the baseline allowance
  (REQ-WFM-092, D-229); the code text is never compiled or run here (REQ-WFM-053).
- export_transform(id) -> the exchange text; a shipped transform raises ToolboxError("not_exportable"), why names "no code text" (REQ-WFM-094).
- look_up(id) -> {"id", "version", "trust", "lifecycle", "reason", "evidence", "baseline_allowed", "shipped"}; `reason` says why a transform is untrusted.
- set_trust(id, value, account), set_lifecycle(id, value, account, evidence=None, allow_baseline=False): a value outside the lists raises ToolboxError("invalid_trust" or
  "invalid_lifecycle") and the status stays as it was; trusted by an account that is not the owner raises ToolboxError("owner_only").
- `tested` without evidence raises ToolboxError("evidence_missing"); allow_baseline by an account that is not the owner raises ToolboxError("owner_only") (REQ-WFM-095); allow_baseline with another lifecycle than retired raises ToolboxError("allowance_needs_retired"), and any other lifecycle change clears the allowance (D-229).
- every call that names an ID not in the toolbox raises ToolboxError("not_found") (F8); a failure of the event store or the library while importing raises ToolboxError("store_failed") (N2).
- offer() -> the sorted IDs a new graph may pick (retired ones left out, REQ-WFM-070).
- run(id, args, as_baseline=False) -> the result of the code text's run(args); an untrusted transform raises ToolboxError("untrusted") unless it is retired, runs as the baseline
  of a check and has the owner's allowance (REQ-WFM-091); a retired one raises ToolboxError("retired") unless as_baseline (REQ-WFM-068).
- run_stage(id, inputs, outputs, node) -> the result of the code text's stage(inputs, outputs, node), under the same trust and lifecycle rules as run (A-124); an entry
  without stage raises ToolboxError("no_stage").
- Toolbox(..., trusted_code=False) refuses the run of every trusted transform with ToolboxError("trusted_code_off") (IF-406 v2, REQ-KOK-045); an untrusted one is "untrusted" as before.
ToolboxError has `code` and `why` (a text for the person).
- seed_shipped(nodes_dir): see the method (REQ-WFM-056); shipped entries hold thin code text that calls common_operations (T-CV-03b).
"""
import glob
import inspect
import json
import os

import jsonschema

try:
    from .. import common_operations        # inside the package MIA (common_operations is not moved yet)
except ImportError:                         # the flat layout: the repository on sys.path
    import common_operations

TRUST = ("untrusted", "trusted")
LIFECYCLE = ("draft", "tested", "retired")
# Why a transform is untrusted (REQ-WFM-090): every import is untrusted, so this is the one reason that exists.
SHIPPED_AUTHOR = "MIA"
SHIPPED_EVIDENCE = "shipped with MIA"
REASON_IMPORTED = "It came from outside MIA and was not reviewed."
REASON_UNTRUSTED_BY_OWNER = "The owner took its trust back."
REASON_UNTRUSTED_BY_ACCOUNT = "An account took its trust back."
# The exchange form (REQ-WFM-055). Extra fields such as `status` are allowed and dropped on import.
EXCHANGE_SCHEMA = {
    "type": "object",
    "required": ["id", "version", "inputs", "outputs", "code"],
    "properties": {"id": {"type": "string", "minLength": 1}, "version": {"type": "integer", "minimum": 1},
                   "inputs": {"type": "object"}, "outputs": {"type": "object"}, "code": {"type": "string"}},
}


# F-7: the toolbox that runs the code (only `_code_namespace` runs it) hands it its own common_operations, the module run_converted registers model and
# tools in; importing one could give a second module once both MIA.common_operations and common_operations are importable.
IMPORT_OPS = "ops = common_operations\n"
# Kinds without a common function (script: its sandbox runs only in the old runner) still define the function, so a call is a clear refusal and not a KeyError.
REFUSED = """

def run(args):
    raise RuntimeError(%r)


def stage(inputs, outputs, node):
    raise RuntimeError(%r)
"""


def _defaults(node, accepted=None):
    """the `params` defaults of a library node as {name: default}; with `accepted` (the parameter names of the function) only those it takes: a node may declare a param its function lacks"""
    found = {name: spec["default"] for name, spec in (node.get("params") or {}).items() if isinstance(spec, dict) and "default" in spec}
    return found if accepted is None else {name: value for name, value in found.items() if name in accepted}


def _accepted(function):
    """the parameter names of a function, None when it takes any keyword (a placeholder that the app binds later)"""
    parameters = inspect.signature(function).parameters.values()
    return None if any(p.kind is p.VAR_KEYWORD for p in parameters) else {p.name for p in parameters}


def shipped_code(node):
    """the thin code text of a shipped node (T-CV-03b): code nodes call the common module by name, models and tools run as steps with the node's data.
    The `params` defaults of the node are embedded as data and a value in the call wins (T-CV-04a, D-253)."""
    kind, body = node.get("kind"), node.get("body", {})
    if kind == "code" and body.get("function"):
        # an agent's function (MIA's apply_rules) is not in the core's table when the entry is seeded; the name is looked up when the entry runs
        function = common_operations.FUNCTIONS.get(body["function"])
        defaults = _defaults(node, _accepted(function) if function is not None else None)
        return IMPORT_OPS + "\nDEFAULTS = %r\n\n\ndef run(args, settings=None):\n    return ops.call(%r, {**DEFAULTS, **(settings or {}), **args})\n" % (defaults, body["function"])
    if kind == "model":
        return IMPORT_OPS + "\nDEFAULTS = %r\n\n\ndef stage(inputs, outputs, node):\n    return ops.model_step(%r, %r, %r, {**DEFAULTS, **inputs}, retries=%r)\n" % (
            _defaults(node), body["system"], body["template"], body["schema"], body.get("retries", 1))
    if kind == "tool":
        return IMPORT_OPS + "\n\ndef stage(inputs, outputs, node):\n    return ops.tool_step(inputs)\n"
    why = "%s runs only in the old runner: it has no common function." % node["id"]
    return REFUSED % (why, why)


CONTROLS = ("control.branch", "control.map", "control.loop")
CONTROL_CODE = IMPORT_OPS + "\n\ndef stage(inputs, outputs, node):\n    return ops.control_step(inputs, outputs, node)\n"


class ToolboxError(Exception):
    def __init__(self, code, why=""):
        super().__init__("%s: %s" % (code, why))
        self.code, self.why = code, why


class Toolbox:
    def __init__(self, library, is_owner, events, trusted_code=True):
        """`trusted_code` False (the setting of kokoro_setup, REQ-KOK-045): no trusted transform runs in this agent's process; the untrusted rules are unchanged"""
        self.library, self.is_owner, self.events, self.trusted_code = library, is_owner, events, trusted_code

    def _latest(self, tid):
        self._known(tid)
        return self.library.read("transforms", tid)

    def _known(self, tid):
        # One error type for every caller (F8): the library raises its own type, the mock another, and a caller should handle ToolboxError only.
        if tid not in self.library.list_ids("transforms"):
            raise ToolboxError("not_found", "%s is not in the toolbox." % tid)

    @staticmethod
    def _checked(text):
        """The parsed exchange file, or ToolboxError("invalid_file") naming the first problem; nothing is compiled or run (REQ-WFM-053)."""
        try:
            file = json.loads(text)
        except ValueError as error:
            raise ToolboxError("invalid_file", "The file is not JSON: %s" % error)
        problems = sorted(jsonschema.Draft202012Validator(EXCHANGE_SCHEMA).iter_errors(file), key=lambda e: list(map(str, e.path)))
        if problems:
            raise ToolboxError("invalid_file", problems[0].message)
        if isinstance(file["version"], float):      # jsonschema counts 1.0 as an integer; the table does not (F3)
            raise ToolboxError("invalid_file", "%r is not a whole number" % file["version"])
        return file

    def import_transform(self, text, author):
        file = self._checked(text)
        tid, version = file["id"], file["version"]
        # `status` of the file is dropped: what a file says about its own trust never counts (REQ-WFM-052).
        doc = {key: file[key] for key in ("id", "version", "inputs", "outputs", "code")}
        if tid not in self.library.list_ids("transforms"):
            try:
                self.library.save("transforms", tid, doc, author)
            except Exception as error:
                raise ToolboxError("store_failed", "%s was not stored: %s" % (tid, error))
            # The entry stands after this save (version 1, untrusted); "was not stored" would be false when only the meta record fails (N4).
            try:
                self.library.set_meta(tid, author, reason=REASON_IMPORTED)
            except Exception as error:
                raise ToolboxError("store_failed", "%s was stored without its meta record (its reason is empty): %s" % (tid, error))
            return tid
        old = self._latest(tid)
        old_version = old["doc"]["version"]
        if version <= old_version:
            raise ToolboxError("duplicate_id", "%s exists in version %s; version %s is not newer." % (tid, old_version, version))
        # The order is on purpose: the event first, so a failing event store refuses the replace instead of leaving new trusted code without a trace (F5);
        # the allowance next, so a failure after it can only take a permission away, never keep one for code the owner has not seen (F1).
        # A failure of the event store or the library is one error type for the caller (N2); an event may then stand without a replace, on purpose.
        try:
            if old["trust"] == "trusted":
                self.events.record({"id": tid, "old_version": old_version, "new_version": version, "author": author})
            if self.library.get_meta(tid).get("baseline_allowed"):
                self.library.set_meta(tid, author, baseline_allowed=False)      # an allowance belongs to the version the owner saw
            self.library.save("transforms", tid, doc, author)       # trust and lifecycle stay with the meta record (REQ-WFM-092)
        except Exception as error:
            raise ToolboxError("store_failed", "%s was not replaced: %s" % (tid, error))
        return tid

    def export_transform(self, tid):
        self._known(tid)
        if self.library.get_meta(tid).get("shipped"):
            raise ToolboxError("not_exportable", "%s ships with MIA and has no code text to export." % tid)
        return json.dumps(self._latest(tid)["doc"], sort_keys=True)

    def look_up(self, tid):
        entry, meta = self._latest(tid), self.library.get_meta(tid)
        untrusted = entry["trust"] == "untrusted"
        return {"id": tid, "version": entry["doc"]["version"], "trust": entry["trust"], "lifecycle": entry["lifecycle"],
                "reason": meta.get("reason", "") if untrusted else "", "evidence": meta.get("evidence"),
                "baseline_allowed": meta.get("baseline_allowed", False), "shipped": meta.get("shipped", False)}

    def offer(self):
        return sorted(tid for tid in self.library.list_ids("transforms") if self.library.get_lifecycle(tid) != "retired")

    def set_trust(self, tid, value, account):
        self._known(tid)
        if value not in TRUST:
            raise ToolboxError("invalid_trust", "Trust is untrusted or trusted, not %r." % (value,))
        if value == "trusted" and not self.is_owner(account):
            # Exception to CON-6 (A-89): only the owner trusts code; any account may take trust back (REQ-WFM-054).
            raise ToolboxError("owner_only", "Only the owner may mark a transform as trusted.")
        if value == "untrusted" and self._latest(tid)["trust"] == "trusted":
            # the reason says who took the trust back (REQ-WFM-090); the import text would be wrong here, and a shipped entry has none.
            # An entry that is untrusted already keeps its reason (N1): it was never trusted, so "took back" would be false.
            reason = REASON_UNTRUSTED_BY_OWNER if self.is_owner(account) else REASON_UNTRUSTED_BY_ACCOUNT
            self.library.set_meta(tid, account, trust=value, reason=reason)
        else:
            self.library.set_trust(tid, value, account)

    def set_lifecycle(self, tid, value, account, evidence=None, allow_baseline=False):
        self._known(tid)
        if value not in LIFECYCLE:
            raise ToolboxError("invalid_lifecycle", "Lifecycle is draft, tested or retired, not %r." % (value,))
        if value == "tested" and not evidence:
            raise ToolboxError("evidence_missing", "Tested needs the check or run that shows it.")
        if allow_baseline and not self.is_owner(account):
            raise ToolboxError("owner_only", "Only the owner may allow a retired untrusted transform as the baseline of a check.")
        if allow_baseline and value != "retired":
            raise ToolboxError("allowance_needs_retired", "The baseline allowance is given only when the transform is retired (REQ-WFM-091).")
        fields = {"lifecycle": value}
        if value != "retired":
            fields["baseline_allowed"] = False      # leaving retirement takes the allowance back
        if evidence is not None:
            fields["evidence"] = evidence
        if allow_baseline:
            fields["baseline_allowed"] = True       # one new version of the meta record, so lifecycle and allowance never show apart
        self.library.set_meta(tid, account, **fields)

    def _code_namespace(self, tid, as_baseline):
        entry, meta = self._latest(tid), self.library.get_meta(tid)
        retired = entry["lifecycle"] == "retired"
        if retired and not as_baseline:
            raise ToolboxError("retired", "%s is retired and is not a step of a graph." % tid)
        # An untrusted transform runs only as the baseline of a check, retired, and with the owner's allowance (REQ-WFM-091).
        if entry["trust"] != "trusted" and not (as_baseline and retired and meta.get("baseline_allowed")):
            raise ToolboxError("untrusted", "%s is not trusted and does not run." % tid)
        if not self.trusted_code:
            raise ToolboxError("trusted_code_off", "%s is trusted, and this agent runs no trusted code." % tid)
        namespace = {"common_operations": common_operations}
        exec(entry["doc"]["code"], namespace)       # trusted code runs in the MIA process (SC-09 accepted); only here, never on import
        return namespace

    def run(self, tid, args, as_baseline=False, settings=None):
        """`settings` (the settings node of a transform, D-254) goes only to an entry whose run takes a second parameter; entries of the form run(args) are called as before"""
        function = self._code_namespace(tid, as_baseline)["run"]
        if settings is not None and len(inspect.signature(function).parameters) > 1:
            return function(args, settings)
        return function(args)

    def run_stage(self, tid, inputs, outputs, node, as_baseline=False):
        stage = self._code_namespace(tid, as_baseline).get("stage")
        if stage is None:
            raise ToolboxError("no_stage", "%s defines no stage(inputs, outputs, node)." % tid)
        return stage(inputs, outputs, node)

    def seed_controls(self):
        """the three controllers as shipped, trusted entries (D-258); an entry that exists stays. Apart from seed_shipped: they are no library nodes."""
        for tid in CONTROLS:
            if tid in self.library.list_ids("transforms"):
                continue
            self.library.save("transforms", tid, {"id": tid, "version": 1, "inputs": {}, "outputs": {}, "code": CONTROL_CODE}, SHIPPED_AUTHOR)
            self.library.set_meta(tid, SHIPPED_AUTHOR, trust="trusted", shipped=True, lifecycle="tested", evidence=SHIPPED_EVIDENCE)

    def seed_shipped(self, nodes_dir):
        """One entry per ID of nodes_dir/<id>/<version>.json in its highest version that is not retired, trusted and shipped (REQ-WFM-056). A second call adds nothing."""
        latest = {}
        for path in sorted(glob.glob(os.path.join(nodes_dir, "*", "*.json"))):
            with open(path, encoding="utf-8") as handle:
                node = json.load(handle)
            if node.get("status") != "retired" and node["version"] > latest.get(node["id"], {"version": 0})["version"]:
                latest[node["id"]] = node
        for tid, node in sorted(latest.items()):
            if tid in self.library.list_ids("transforms"):
                continue
            doc = {"id": tid, "version": node["version"], "inputs": node.get("inputs", {}), "outputs": node.get("outputs", {}), "code": shipped_code(node)}
            self.library.save("transforms", tid, doc, SHIPPED_AUTHOR)
            # tested, since the nodes ship with MIA and are in use (D-226); the evidence says why
            self.library.set_meta(tid, SHIPPED_AUTHOR, trust="trusted", shipped=True, lifecycle="tested", evidence=SHIPPED_EVIDENCE)
