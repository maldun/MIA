"""A scripted OpenAlex for the S1a checks of G-V4.CTXQUALITY (TR-CTQ-013): a stand-in for the `requests` session under scholar.ApiHttp, so the real
HTTP layer, response cache and web log run. Replies have the shape of real OpenAlex replies (shortened: id, doi, title, publication_date,
referenced_works, abstract_inverted_index); the 429 reply copies the real "Insufficient budget" body of 2026-12-20. Every request is recorded with
URL, parameters and headers. Other hosts (Crossref) answer with an empty item list. No request leaves the process."""
import json
import re

OPENALEX = "https://api.openalex.org/works"
BUDGET_BODY = {"error": "Rate limit exceeded",
               "message": "Insufficient budget. This request has no API key, so it counts against the free daily budget shared by everyone on your "
                          "network's IP address, and that budget is used up ($0 remaining; resets at 16:03 UTC). Use your own key instead."}


class Response:
    def __init__(self, status, body):
        self.status_code = status
        self.text = body if isinstance(body, str) else json.dumps(body)
        self.headers = {"content-type": "application/json"}
        self.content = self.text.encode("utf-8")

    def json(self):
        return json.loads(self.text)


def work(wid, title, date="2020-01-01", refs=(), doi=None):
    """one OpenAlex record; wid like "W1"""
    return {"id": "https://openalex.org/" + wid, "doi": ("https://doi.org/" + doi) if doi else None, "title": title, "publication_date": date,
            "publication_year": int(date[:4]), "referenced_works": ["https://openalex.org/" + r for r in refs], "abstract_inverted_index": None,
            "type": "article", "cited_by_count": 0, "authorships": [], "primary_location": None, "open_access": None, "is_retracted": False}


class FakeOpenAlex:
    """session stand-in: answers search=<q> and title_and_abstract.search:<q> from `results` (query -> [work ids]), openalex_id:A|B and
    cites:X from `works`, applies to_publication_date; answers 429 with BUDGET_BODY from the request number `budget_after` on"""

    def __init__(self, works=(), results=None, budget_after=None):
        self.works = {w["id"].rsplit("/", 1)[-1]: w for w in works}
        self.results = results or {}
        self.budget_after = budget_after
        self.requests = []          # (url, params, headers)
        self.openalex_requests = 0

    def get(self, url, params=None, headers=None, timeout=None, **_):
        params = dict(params or {})
        self.requests.append((url, params, dict(headers or {})))
        if not url.startswith("https://api.openalex.org"):
            return Response(200, {"message": {"items": []}})
        self.openalex_requests += 1
        if self.budget_after is not None and self.openalex_requests > self.budget_after:
            return Response(429, BUDGET_BODY)
        flt = dict(part.split(":", 1) for part in (params.get("filter") or "").split(",") if ":" in part)
        until = flt.get("to_publication_date")
        if "openalex_id" in flt:
            found = [self.works[i] for i in flt["openalex_id"].split("|") if i in self.works]
        elif "cites" in flt:
            target = "https://openalex.org/" + flt["cites"]
            found = [w for w in self.works.values() if target in w["referenced_works"]]
        else:
            query = params.get("search") or flt.get("title_and_abstract.search") or ""
            found = [self.works[i] for i in self.results.get(query, []) if i in self.works]
        if until:
            found = [w for w in found if w["publication_date"] <= until]
        per_page = int(params.get("per-page") or 25)
        return Response(200, {"meta": {"count": len(found)}, "results": found[:per_page]})

    # what the checks look at
    def openalex(self):
        return [(u, p, h) for u, p, h in self.requests if u.startswith("https://api.openalex.org")]

    def queries(self):
        """(query, mode, per-page) of every OpenAlex search request"""
        out = []
        for _, p, _ in self.openalex():
            flt = p.get("filter") or ""
            m = re.search(r"title_and_abstract\.search:([^,]*)", flt)
            if p.get("search"):
                out.append((p["search"], "default", int(p.get("per-page"))))
            elif m:
                out.append((m.group(1), "title_and_abstract", int(p.get("per-page"))))
        return out
