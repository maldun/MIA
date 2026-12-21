"""Venue data for the screening sample (tune half): primary source of each work and its 2yr_mean_citedness (OpenAlex, key as header only).
Writes screening/venue.json {work id: {source, name, type, citedness}}. About 7 list calls ($0.0001 each)."""
import json, os, sys, urllib.parse, urllib.request
WT = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 5)); sys.path.insert(0, WT)
import openalex_access as oa                                            # noqa: E402
k = oa.read_key(); H = oa.headers(k[0] if isinstance(k, tuple) else k)
Sc = os.path.expanduser("~/.local/state/mia-live/ctxquality/screening/")
items = [i for i in json.load(open(Sc + "sample.json"))["items"] if i.get("split") != "check"]

def get(path, params):
    url = "https://api.openalex.org/%s?%s" % (path, urllib.parse.urlencode(params))
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))["results"]

ids = [i["id"].rsplit("/", 1)[-1] for i in items]
works = {}
for n in range(0, len(ids), 50):
    for w in get("works", {"filter": "openalex:" + "|".join(ids[n:n + 50]), "per_page": 50, "select": "id,primary_location"}):
        src = ((w.get("primary_location") or {}).get("source") or {})
        works[w["id"]] = src.get("id")
srcs = sorted({s for s in works.values() if s})
info = {}
for n in range(0, len(srcs), 50):
    for s in get("sources", {"filter": "openalex:" + "|".join(x.rsplit("/", 1)[-1] for x in srcs[n:n + 50]), "per_page": 50, "select": "id,display_name,type,summary_stats"}):
        info[s["id"]] = {"name": s.get("display_name"), "type": s.get("type"), "citedness": (s.get("summary_stats") or {}).get("2yr_mean_citedness")}
out = {i["id"]: dict({"source": works.get(i["id"])}, **info.get(works.get(i["id"]), {})) for i in items}
json.dump(out, open(Sc + "venue.json", "w"), indent=1)
print("works", len(items), "with source", sum(1 for v in out.values() if v["source"]), "with citedness", sum(1 for v in out.values() if v.get("citedness") is not None))
