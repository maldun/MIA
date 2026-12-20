"""Shared review steps of G-V4.CTXQUALITY slice S1a (A-342, D-1017): search, snowball and order, used by the review workflow and the
CTXQUALITY workflows (HR-031). Stub of the plan's red phase: the interface the acceptance tests fix, no behaviour yet."""


def search_queries(plan):
    return []


class SearchStep:
    def __init__(self, http, until, key=None, others=()):
        self.http, self.until, self.key, self.others = http, until, key, tuple(others)

    def run(self, plan):
        return {"works": {}, "query_hits": {}, "record": {"openalex_budget": {"used_up": False, "reset": ""}}}


class SnowballStep:
    def __init__(self, http, until, key=None):
        self.http, self.until, self.key = http, until, key

    def run(self, works, core_term):
        return {"seeds": [], "collected": {}, "links": {}}


def order(candidates, core_term, limit):
    return {"passed": [], "left_out": 0}


def collect(plan, http, until, limit, key=None):
    return {"passed": [], "record": {}}
