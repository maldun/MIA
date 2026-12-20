"""Shared review steps of G-V4.CTXQUALITY slice S1a (A-342, D-1017): search, snowball and order, used by the review workflow and the CTXQUALITY
workflows (HR-031). They live at the top level, like scholar.py, because the library code nodes code.review_search, code.review_snowball and
code.review_order name them through common_operations.FUNCTIONS, and the core never imports from extensions/. extensions/review/review_steps.py re-exports this module.

Library entries: code.review_search@1, code.review_snowball@1, code.review_order@1; workflows review.search@1 (the review) and ctxquality.corpus@1 (the recording)
use the same versions (REQ-CTQ-042). Nothing here reaches the network at import; a call without `http` builds the default HTTP layer, one without `key` reads the owner's key.
"""

try:
    from . import scholar
    from . import openalex_access
except ImportError:  # used as plain script / in tests
    import scholar
    import openalex_access

# the fields the screening of the review needs too (abstract, link to the full text, type): a work found here needs no second request
SELECT = scholar.OpenAlexClient.SELECT + ",referenced_works"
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


def _record(item):
    """a work of one OpenAlex result: the record of scholar.py (abstract, link, type, ...) plus the short id and the short ids of its references"""
    work = scholar.parse_openalex({"results": [item]})[0]
    return dict(work, id=_short(item.get("id")), refs=[_short(r) for r in item.get("referenced_works") or []])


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
                        add(work_id, _record(item), (mode, query))
            for client in self.others:
                try:
                    found = client.search(query, limit=10, until=self.until)
                except scholar.ScholarError as exc:
                    errors.setdefault(client.name, []).append(str(exc))
                    continue
                for item in found:
                    work_id = item.get("doi") or item.get("title")
                    if work_id:
                        add(work_id, dict(item, id=work_id, refs=[]), (client.name, query))
        hits = {work_id: len(found) for work_id, found in pairs.items()}
        found_by = {work_id: sorted({query for _, query in found}) for work_id, found in pairs.items()}      # which keyword's query found a work: the review reports per keyword
        return {"works": works, "query_hits": hits, "found_by": found_by, "record": {"queries": queries, "openalex_budget": budget, "errors": errors}}


BATCH = 100             # OpenAlex allows up to 100 values in one openalex_id filter
CITING_PAGE = 200       # one page of citing works per seed; the largest page OpenAlex gives


class SnowballStep:
    def __init__(self, http, until, key=None):
        self.http, self.until, self.key = http, until, key
        self.budget = {"used_up": False, "reset": ""}
        self.errors = []

    def _works(self, flt, size):
        """the works of one filtered request as work records; [] on an error or a used-up budget (no request after that: waiting does not help)"""
        if self.budget["used_up"]:
            return []
        params = {"per-page": size, "select": SELECT, "filter": flt}
        try:
            data = scholar._json(self.http.get(scholar.OPENALEX, params, openalex_access.headers(self.key)), "api.openalex.org")
        except scholar.BudgetUsedUp as exc:
            self.budget = {"used_up": True, "reset": exc.reset or ""}
            return []
        except scholar.ScholarError as exc:
            self.errors.append(str(exc))
            return []
        out = []
        for item in data.get("results") or []:
            work_id = _short(item.get("id"))
            if work_id:
                out.append(_record(item))
        return out

    def _by_ids(self, ids):
        found = []
        for start in range(0, len(ids), BATCH):
            batch = ids[start:start + BATCH]
            found += self._works("openalex_id:%s,to_publication_date:%s" % ("|".join(batch), self.until), len(batch))
        return found

    def run(self, works, core_term):
        core = (core_term or "").lower()
        seeds = [work_id for work_id, work in works.items() if core and core in (work.get("title") or "").lower()]
        # works from other sources carry no references; the seeds are asked for them once
        refs = {work_id: works[work_id]["refs"] for work_id in seeds if "refs" in works[work_id]}
        missing = [work_id for work_id in seeds if work_id not in refs]
        for work in self._by_ids(missing):
            refs[work["id"]] = work["refs"]
        collected, linked = {}, {}         # work id -> work, work id -> {seed}
        wanted = sorted({r for seed in seeds for r in refs.get(seed, [])} - set(seeds))
        for work in self._by_ids(wanted):
            collected[work["id"]] = work
        for seed in seeds:
            for ref in refs.get(seed, []):
                if ref in collected:
                    linked.setdefault(ref, set()).add(seed)
            for work in self._works("cites:%s,to_publication_date:%s" % (seed, self.until), CITING_PAGE):
                if work["id"] in seeds:
                    continue                # a seed is already in the candidates
                collected.setdefault(work["id"], work)
                linked.setdefault(work["id"], set()).add(seed)
        return {"seeds": seeds, "collected": collected, "links": {work_id: len(found) for work_id, found in linked.items()}}


def _score(candidate, core_term):
    named = bool(core_term) and core_term.lower() in (candidate.get("title") or "").lower()
    return candidate.get("links", 0) + 2 * candidate.get("queries", 0) + (5 if named else 0)


def order(candidates, core_term, limit):
    ranked = sorted(candidates, key=lambda work_id: (-_score(candidates[work_id], core_term), work_id))
    return {"passed": ranked[:limit], "left_out": max(len(ranked) - limit, 0)}


def candidates_of(searched, snowed):
    """(works, candidates) of the results of the search and the snowball step: all works by id, and what order() scores (title, links to seeds, queries that found it)"""
    works = dict(snowed["collected"])
    works.update(searched["works"])         # the search record wins: it is the one with the query hits
    return works, {work_id: {"title": work.get("title"), "links": snowed["links"].get(work_id, 0), "queries": searched["query_hits"].get(work_id, 0)}
                   for work_id, work in works.items()}


def collect(plan, http, until, limit, key=None, others=()):
    core = plan.get("core_term") or ""
    searched = SearchStep(http, until, key, others).run(plan)
    snow = SnowballStep(http, until, key)
    snowed = snow.run(searched["works"], core)
    works, candidates = candidates_of(searched, snowed)
    ordered = order(candidates, core, limit)
    budget = searched["record"]["openalex_budget"]
    if snow.budget["used_up"] and not budget["used_up"]:
        budget = snow.budget
    record = {"queries": searched["record"]["queries"], "errors": dict(searched["record"].get("errors", {})),
              "found": len(searched["works"]), "seeds": len(snowed["seeds"]), "collected": len(snowed["collected"]),
              "candidates": len(works), "left_out": ordered["left_out"], "openalex_budget": budget}
    if snow.errors:
        record["errors"].setdefault("openalex", []).extend(snow.errors)
    return {"passed": [works[work_id] for work_id in ordered["passed"]], "found_by": searched["found_by"], "record": record}


# --- the code nodes of the library (code.review_search, code.review_snowball, code.review_order) -------------------------------------------------

def _stack(http, key):
    """the HTTP layer and key of a node call that brings none: the default stack of scholar.py, the owner's key from the keyring or the secret file"""
    if http is None:
        http = scholar.build_scholar({})[1]
    if key is None:
        key = openalex_access.read_key()[0]
    return http, key


def review_search(plan, until, http=None, key=None):
    http, key = _stack(http, key)
    return SearchStep(http, until, key).run(plan)


def review_snowball(works, core_term, until, http=None, key=None):
    http, key = _stack(http, key)
    return SnowballStep(http, until, key).run(works, core_term)


def review_order(found, snowed, core_term, limit=40):
    """the node takes the results of the two steps before it; `works` is every candidate by id, `passed` the ids that go on to screening"""
    works, candidates = candidates_of(found, snowed)
    return dict(order(candidates, core_term, limit), works=works)


FUNCTIONS = {"review_search": review_search, "review_snowball": review_snowball, "review_order": review_order}
