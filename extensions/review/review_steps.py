"""Shared review steps of G-V4.CTXQUALITY slice S1a (A-342, D-1017): search, snowball and order, used by the review workflow and the
CTXQUALITY workflows (HR-031). Stub of the plan's red phase: the interface the acceptance tests fix, no behaviour yet."""


try:
    from ... import scholar
    from ... import openalex_access
except ImportError:  # used as plain script / in tests
    import scholar
    import openalex_access

SELECT = "id,doi,title,publication_date,referenced_works,abstract_inverted_index"
MODES = (("default", 50), ("title_and_abstract", 200))


def search_queries(plan):
    """one phrase query per keyword; the core term is added when the keyword lacks it, so a short keyword does not match the whole literature"""
    core, queries = plan.get("core_term") or "", []
    for words in plan.get("concepts", {}).values():
        for word in words:
            query = '"%s"' % word
            if core and core.lower() not in word.lower():
                query += " " + core
            if query not in queries:
                queries.append(query)
    return queries


def _short(openalex_id):
    return (openalex_id or "").rsplit("/", 1)[-1]


class SearchStep:
    def __init__(self, http, until, key=None, others=()):
        self.http, self.until, self.key, self.others = http, until, key, tuple(others)

    def _params(self, mode, size, query):
        params = {"per-page": size, "select": SELECT}
        if mode == "default":
            params["search"] = query
            params["filter"] = "to_publication_date:%s" % self.until
        else:
            params["filter"] = "to_publication_date:%s,title_and_abstract.search:%s" % (self.until, query)
        return params

    def run(self, plan):
        works, hits, errors = {}, {}, {}
        budget = {"used_up": False, "reset": ""}
        queries = search_queries(plan)
        pairs = {}              # work id -> {(mode, query)}

        def add(work_id, work, pair):
            works.setdefault(work_id, work)
            pairs.setdefault(work_id, set()).add(pair)

        for query in queries:
            for mode, size in MODES:
                if budget["used_up"]:
                    break               # waiting does not bring the budget back; the other sources go on
                try:
                    body = self.http.get(scholar.OPENALEX, self._params(mode, size, query), openalex_access.headers(self.key))
                    data = scholar._json(body, "api.openalex.org")
                except scholar.BudgetUsedUp as exc:
                    budget = {"used_up": True, "reset": exc.reset or ""}
                    continue
                except scholar.ScholarError as exc:
                    errors.setdefault("openalex", []).append(str(exc))
                    continue
                for item in data.get("results") or []:
                    work_id = _short(item.get("id"))
                    if work_id:
                        add(work_id, {"id": work_id, "doi": scholar.clean_doi(item.get("doi")), "title": item.get("title") or "",
                                      "date": item.get("publication_date"), "refs": [_short(r) for r in item.get("referenced_works") or []]},
                            (mode, query))
            for client in self.others:
                try:
                    found = client.search(query, limit=10, until=self.until)
                except scholar.ScholarError as exc:
                    errors.setdefault(client.name, []).append(str(exc))
                    continue
                for item in found:
                    work_id = item.get("doi") or item.get("title")
                    if work_id:
                        add(work_id, {"id": work_id, "doi": item.get("doi"), "title": item.get("title") or "", "date": item.get("date"), "refs": []},
                            (client.name, query))
        hits = {work_id: len(found) for work_id, found in pairs.items()}
        return {"works": works, "query_hits": hits, "record": {"queries": queries, "openalex_budget": budget, "errors": errors}}


class SnowballStep:
    def __init__(self, http, until, key=None):
        self.http, self.until, self.key = http, until, key

    def run(self, works, core_term):
        return {"seeds": [], "collected": {}, "links": {}}


def order(candidates, core_term, limit):
    return {"passed": [], "left_out": 0}


def collect(plan, http, until, limit, key=None):
    return {"passed": [], "record": {}}
