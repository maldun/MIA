"""Mock of IF-407 v1, the registration of an agent's parts and tables (protected, A-321). Complexity 1-2: plain values and an in-memory store shared by
several agents. Shows the name space of D-972 (own records per agent, core records shared, notices to the owner only). Fidelity: no backend, no
versions beyond a counter, no real validation rules; the spelling of the name space in a real backend is left to the low-level spec."""

CORE_TABLES = ("graphs", "graph_nodes", "graph_edges", "context_nodes", "context_edges", "skills", "workflows", "context_graphs", "snapshots", "runs")


class AgentParts:
    def __init__(self, name, functions=None, targets=None):
        self.name, self.functions, self.targets = name, dict(functions or {}), targets


class TableSet:
    """`namespace=None`: the agent's name; `namespace=""`: no prefix (MIA, FR-118)"""

    def __init__(self, name, definitions, validate=None, categories=(), namespace=None):
        self.name, self.definitions, self.categories = name, {t: dict(r) for t, r in definitions.items()}, tuple(categories)
        self.validate = validate or (lambda table, doc: None)
        self.namespace = name if namespace is None else namespace


class StoreError(Exception):
    def __init__(self, code, rule=None, detail=None):
        super().__init__(code)
        self.code, self.rule, self.detail = code, rule, detail


def check_sets(sets):
    """ValueError when a table is a core table or in another set of the same build"""
    taken = set(CORE_TABLES)
    for table_set in sets:
        clash = sorted(taken & set(table_set.definitions))
        if clash:
            raise ValueError("tables of another set: %s" % ", ".join(clash))
        taken |= set(table_set.definitions)


class SharedStore:
    """one store several agents use: `view(sets)` is what one agent sees"""

    def __init__(self):
        self.records, self._listeners = {}, []

    def view(self, sets):
        check_sets(sets)
        return AgentStoreView(self, list(sets))

    def _publish(self, physical, event):
        for owner, table_physical, callback in list(self._listeners):
            if table_physical == physical:
                callback(event)


class AgentStoreView:
    def __init__(self, shared, sets):
        self._shared, self._sets = shared, sets

    def _find(self, table):
        if table in CORE_TABLES:
            return table, None
        for table_set in self._sets:
            if table in table_set.definitions:
                prefix = table_set.namespace + "." if table_set.namespace else ""
                return prefix + table, table_set
        raise StoreError("unknown_table")

    def put(self, table, record_id, doc, author, expected_version=None):
        physical, table_set = self._find(table)
        refused = table_set.validate(table, doc) if table_set else None
        if refused:
            raise StoreError("invalid", refused["rule"], refused.get("detail"))
        versions = self._shared.records.setdefault((physical, record_id), [])
        if expected_version is not None and expected_version != len(versions):
            raise StoreError("conflict", detail={"current": len(versions)})
        versions.append({"doc": doc, "author": author})
        self._shared._publish(physical, {"table": table, "id": record_id, "version": len(versions), "author": author})
        return {"version": len(versions)}

    def get(self, table, record_id, version=None):
        physical, _ = self._find(table)
        versions = self._shared.records.get((physical, record_id))
        if not versions or (version is not None and not 1 <= version <= len(versions)):
            raise StoreError("not_found")
        number = version or len(versions)
        return {"id": record_id, "version": number, "author": versions[number - 1]["author"], "doc": versions[number - 1]["doc"]}

    def ids(self, table):
        physical, _ = self._find(table)
        return sorted(i for (t, i) in self._shared.records if t == physical)

    def subscribe(self, table, callback):
        physical, _ = self._find(table)
        entry = (id(self), physical, callback)
        self._shared._listeners.append(entry)
        return lambda: self._shared._listeners.remove(entry) if entry in self._shared._listeners else None


class Registry:
    """what the services of one build see of the agents' parts: the union, a name twice is ignored"""

    def __init__(self, parts=()):
        self.parts = []
        for one in parts:
            if all(known.name != one.name for known in self.parts):
                self.parts.append(one)

    def functions(self):
        out = {}
        for one in self.parts:
            out.update(one.functions)
        return out

    def targets(self, harness=None):
        out = {}
        for one in self.parts:
            if one.targets is not None:
                out.update(one.targets(harness))
        return out


class RegistrationMock:
    AgentParts, TableSet, StoreError = AgentParts, TableSet, StoreError

    def store(self):
        return SharedStore()

    def registry(self, parts=()):
        return Registry(parts)
