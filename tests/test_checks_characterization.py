"""
Characterization of checks (G-V4.KOKORO.FOLDER T-15 step 2 part A, REQ-KOK-046 to 049).
The gate cleanup restructured checks.py (nesting, complexity, annotations, constants, formats); the behaviour must stay byte for byte. Every public function
runs over a fixed corpus here, with the edge cases and the texts of the errors, and its result is compared with a digest taken from the code before the cleanup.
A digest that differs names the function whose output changed. No network, no model, no clock (the timings of the runner are left out).
Run with the MIA virtualenv: python tests/test_checks_characterization.py            (print the digests: ... --print)
"""
import datetime
import hashlib
from collections.abc import Mapping
import json
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)

import checks as C                    # noqa: E402
import web_tools as W                 # noqa: E402


def plain(value):
    """read-only tables and sets as the dicts and sorted lists they equal, everything else as its text"""
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, (set, frozenset)):
        return sorted(value, key=repr)
    return repr(value)


def table(old, new=None):
    """a constant table under its old private name, or under its name in checks_constants"""
    return getattr(C, old) if hasattr(C, old) else getattr(C, new or old[1:])


def digest(value):
    text = json.dumps(value, sort_keys=True, default=plain, ensure_ascii=True)
    return hashlib.sha256(text.encode("utf8")).hexdigest()[:16]


def run(function, *args, **kwargs):
    """the result of a call, or the type and the text of the error it raises"""
    try:
        return ["ok", function(*args, **kwargs)]
    except Exception as exc:                                    # the corpus records every error as it is
        return ["error", type(exc).__name__, str(exc)]


# --- the corpus -------------------------------------------------------------------------------------------------------------------

SOURCE = ("The Eiffel Tower is 330 metres tall, including its antennas. It was completed in 1889 for the World\u2019s Fair in Paris.\n\n"
          "\u201cWe shall build a tower\u201d, said Eiffel, \u2013 and so it was. A long line of words that is here to be near: alpha beta gamma delta epsilon zeta eta theta.")
QUOTES = ["330 metres tall", "THE EIFFEL   TOWER\nIS 330 METRES TALL", "We shall build a tower, said Eiffel, - and so it was", "World's Fair", "\u201cwe shall build a tower\u201d",
          "Eiffel Tower ... 1889 ... Paris", "Eiffel Tower [...] Paris [\u2026] nothing", "Paris ... Eiffel", "alpha beta gamma delta epsilon zeta theta eta", "alpha beta gamma delta epsilon",
          "alpha beta gamma delta epsilon zeta eta theta iota", "completely absent sentence here", "abc", "  ", "", None, 5, "...", "[...] [...]", "A B C D E F G H I J"]
EXPRESSIONS = ["2 + 2", "2^10", "3 \u00d7 4 \u00f7 5", "10 \u2212 3", "1,000 * 2", "sqrt(16) + abs(-3)", "pi * 2", "e ** 2", "7 // 2", "7 % 4", "-3 ** 2", "+5", "2 ** 0.5", "(1 + 2) * (3 + 4)",
               "1/3", "0.1 + 0.2", "121932631112635269 + 1", "2 ** 5000", "10 ** 400", "0 ** 0", "1 / 0", "-1 ** 0.5", "sqrt(-1)", "abs(1, 2)", "abs(x=1)", "foo(1)", "x + 1", "True + 1",
               "'a' + 'b'", "", "   ", None, 5, "2 +", "(((((((((((((((((((((((((((((((((1)))))))))))))))))))))))))))))))))", "1+" * 90 + "1", "1" * 201, "2 ** -1", "9 ** 9 ** 9",
               "1e308 * 10", "2 ** 1001", "-" * 25 + "1", "-" * 28 + "1", "-" * 29 + "1", "-" * 30 + "1", "-" * 31 + "1", "-" * 35 + "1", "1+" * 20 + "1", "1+" * 25 + "1", "1+" * 26 + "1", "1+" * 27 + "1",
               "10 ** 250", "10 ** 299", "10 ** 300", "10 ** 301", "2 ** 1000", "0.5 ** 1000", "(-8) ** 1001", "1 " * 5 + "+ 1", "sqrt(2) ** 2", "4 % 0", "4 // 0", "1 if 1 else 2", "[1]", "1 < 2", "~1", "not 1"]
NUMBERS = [1, 2.5, True, "1,234.5", "1.234,5", "3,5", "1,234", "1.234.567", "12 345", "1'000", "\u22125", "1_000", "abc", "", None, "5%", " 7 ", "-0.5", "+3", "1e3", "0,5", "1,2,3"]
ARITHMETIC = [("2 + 2", 4), ("2 + 2", "4"), ("2 + 2", 5), ("250 * 4", 1004), ("250 * 4", "1000.0"), ("1/3", 0.33), ("1/3", "0.333"), ("1/3", 0.4), ("pi", 3.14), ("pi", "3.1416"),
              ("5 * 0.62", 3.1), ("5 * 0.62", "3,1"), ("121932631112635269 + 1", "121932631112635270"), ("121932631112635269 + 1", 121932631112635269), ("121932631112635269 + 1", "abc"),
              ("2 + 2", "four"), ("2 +", 4), ("2 + 2", None), ("1/3", 0.34, 0.05), ("100 / 3", "33"), ("100 / 3", "33.3", 0.0001), ("sqrt(2)", 1.414), ("1000000 * 3", "3,000,000"), ("0.1 + 0.2", "0.3"),
              ("5 km", 5), ("10 ** 15 + 0.5", 1e15), ("1/7", "0.14"), ("2 ** 0.5", 1.41), ("-5 + 2", -3), ("4 / 2", 2.5), ("100 / 3", 33.6), ("100 / 3", 33.4), ("100 / 3", 33.2), ("200 / 3", 66.9), ("50 / 7", 7.2), ("50 / 7", 7.15), ("12552 / 1000", "12.5"), ("12552 / 1000", "12.6"), ("10000000000 + 0.0001 - 10000000000", "0.0001"), ("100000000 + 0.0001 - 100000000", "0.0001"), ("1000000 + 0.0001 - 1000000", "0.0001"), ("1e15 + 0.3 - 1e15", "0.3"), ("100 / 3", 33.55), ("121932631112635269 + 1", "121932631112635270.00055"), ("121932631112635269 + 1", "121932631112635270.00045")]
UNIT_CASES = [(5, "km", "mi", 3.1), (5, "km", "mi", "3,1"), (5, "km", "mi", 3), (100, "C", "F", 212), (100, "\u00b0C", "K", 373.15), (32, "F", "c", 0), (0, "k", "c", -273.15), (1, "kg", "lb", 2.2),
              (1, "kg", "lb", 2.20462), (60, "min", "h", 1), (1, "day", "s", 86400), (1, "GB", "MB", 1000), (1, "GiB", "MiB", 1024), (1, "kWh", "kJ", 3600), (1, "atm", "Pa", 101325),
              (50, "mph", "km/h", 80.5), (10, "knots", "kmh", 18.52), (1, "acre", "m2", 4046.86), (1, "gallon", "litres", 3.785), (2, "cups", "ml", 473), (1, "inch", "cm", 2.54),
              (1, "m", "kg", 1), (1, "foo", "bar", 1), ("x", "m", "cm", 100), (1, "m", "cm", "y"), (1, "\u00b5m", "mm", 0.001), (1, "m\u00b2", "cm2", 10000), ("1,5", "km", "m", "1.500"), (None, "m", "cm", 1),
              (1, "m", "cm", 100, 0.5), (1, "ft", "yd", 0.33333), (1, "oz", "g", 28.35), (1, "st", "kg", 6.35), (3, "week", "day", 21), (1, "sqft", "sqm", 0.0929), (100, "km", "mi", 62.9), (100, "km", "mi", 62.5), (100, "km", "mi", 62.9, 0.02), (100, "km", "mi", 63.5, 0.02), (10, "m", "ft", 33.2), (10, "m", "ft", 32.6)]
DATES = ["2024-02-29", "29.02.2024", "29/02/2024", "February 29, 2024", "29 February 2024", "Feb. 29th, 2024", "1st March 2024", "5. M\u00e4rz 2024", "5 maerz 2024", "2024-2-9", "2024-02-30",
         "31.04.2024", "foo", "", None, 5, "2024-02-29.", datetime.date(2024, 2, 29), datetime.datetime(2024, 2, 29, 12, 0), "Sept 3 2020", "3 Sept 2020", "13/13/2020", "March 40, 2020", "Foo 3, 2020"]
DATE_CLAIMS = [
    {"kind": "weekday", "date": "2024-02-29", "weekday": "Thursday"}, {"kind": "weekday", "date": "2024-02-29", "weekday": "Friday"}, {"kind": "weekday", "date": "29.02.2024", "weekday": "do."},
    {"kind": "weekday", "date": "2024-02-29", "weekday": "Donnerstag"}, {"kind": "weekday", "date": "2024-02-29", "weekday": "Thu"}, {"kind": "weekday", "date": "2024-02-29", "weekday": "funday"},
    {"kind": "weekday", "date": "bad", "weekday": "Mon"}, {"kind": "weekday", "date": "2024-02-29"}, {"kind": "days_between", "start": "2024-01-01", "end": "2024-03-01", "days": 60},
    {"kind": "days_between", "start": "2024-01-01", "end": "2024-03-01", "days": "61"}, {"kind": "days_between", "start": "2024-03-01", "end": "2024-01-01", "days": -60},
    {"kind": "days_between", "start": "2024-01-01", "end": "2024-03-01"}, {"kind": "days_between", "start": "2024-01-01", "end": "2024-03-01", "days": "x"},
    {"kind": "add_days", "start": "2024-02-28", "days": 2, "result_date": "2024-03-01"}, {"kind": "add_days", "start": "2024-02-28", "days": 2, "result_date": "2024-03-02"},
    {"kind": "add_days", "start": "2024-02-28", "days": "x", "result_date": "2024-03-02"}, {"kind": "add_days", "start": "9999-12-31", "days": 5, "result_date": "2024-03-02"},
    {"kind": "age", "birth": "2000-02-29", "on": "2024-02-28", "years": 23}, {"kind": "age", "birth": "2000-02-29", "on": "2024-02-29", "years": 24}, {"kind": "age", "birth": "2000-02-29", "on": "2024-03-01", "years": 25},
    {"kind": "age", "birth": "2000-02-29", "on": "bad", "years": 25}, {"kind": "leap_year", "year": 2024, "leap": True}, {"kind": "leap_year", "year": 1900, "leap": True},
    {"kind": "leap_year", "year": 1900, "leap": False}, {"kind": "leap_year", "year": "2000", "leap": 1}, {"kind": "leap_year", "year": "abc", "leap": 1}, {"kind": "leap_year", "leap": 1},
    {"kind": "order", "a": "2024-01-01", "b": "2024-02-01", "relation": "before"}, {"kind": "order", "a": "2024-03-01", "b": "2024-02-01", "relation": "After "},
    {"kind": "order", "a": "2024-03-01", "b": "2024-03-01", "relation": "same"}, {"kind": "order", "a": "2024-03-01", "b": "2024-03-01", "relation": "before"}, {"kind": "order", "a": "2024-03-01", "b": "x", "relation": "same"},
    {"kind": "nonsense"}, {"kind": None}, {"kind": "order"}]
SCHEMA = {"type": "object", "properties": {"n": {"type": "integer"}, "s": {"type": "string"}}, "required": ["n"]}
EVENTS = [
    [{"name": "a", "start": "09:00", "end": "10:00"}, {"name": "b", "start": "10:00", "end": "11:00"}],
    [{"name": "a", "start": "09:00", "end": "10:30"}, {"name": "b", "start": "10:00", "end": "11:00"}, {"name": "c", "start": "10:45", "end": "11:30"}],
    [{"name": "a", "start": "10:00", "end": "09:00"}], [{"name": "a", "start": "10:00", "end": "10:00"}], [{"start": "2024-01-01T09:00", "end": "2024-01-01T10:00"}, {"start": "2024-01-01T09:30", "end": "2024-01-01T11:00"}],
    [{"name": "a", "start": "9:00", "end": "10:00"}, {"name": "b", "start": "2024-01-01T10:00:00", "end": "2024-01-01T11:00:00"}], [], [{"name": "a", "start": "x", "end": "10:00"}], [{"name": "a", "end": "10:00"}],
    "text", None, [5], [{"name": "z", "start": "11:00", "end": "12:00"}, {"name": "y", "start": "08:00", "end": "11:00"}]]
HOSTS = ["www.news.example.co.uk", "example.com", "a.b.c.example.org", "EXAMPLE.CO.JP.", "localhost", "", ".", "x.y", "a.example.com.br", None, 5, "shop.example.com.au"]
SAME_TEXTS = [("the quick brown fox jumps over the lazy dog again and again " * 3, "the quick brown fox jumps over the lazy dog again and again " * 3 + " plus extra words here"),
              ("one two three four five six seven", "completely different words that never occur in the other text at all"), ("", "x y z w v u t"), ("a b c", "a b c"),
              ("alpha beta gamma delta epsilon zeta eta theta iota kappa", "alpha beta gamma delta epsilon zeta eta theta iota lambda"), ("word " * 700, "word " * 650 + "other " * 50),
              (" ".join("c%d" % i for i in range(420)) + " " + " ".join("a%d" % i for i in range(200)), " ".join("c%d" % i for i in range(420)) + " " + " ".join("b%d" % i for i in range(200))),
              (" ".join("w%d" % i for i in range(60)), " ".join(("w%d" % i if i % 5 else "x%d" % i) for i in range(60))), (" ".join("w%d" % i for i in range(60)), " ".join(("w%d" % i if i % 4 else "x%d" % i) for i in range(60))),
              (" ".join("w%d" % i for i in range(60)), " ".join(("w%d" % i if i % 6 else "x%d" % i) for i in range(60))), (" ".join("w%d" % i for i in range(60)), " ".join(("w%d" % i if i % 8 else "x%d" % i) for i in range(60)))] + [
        (" ".join("w%d" % i for i in range(70)), " ".join(("w%d" % i if i % m else "x%d" % i) for i in range(70))) for m in (3, 7, 9, 10, 11, 12)]
SHAPES = [{"numbers": [1, 2, 3, 4], "claimed": 10}, [], [1, "a"], ["a", "b"], [1.5, 2], [{"a": 1, "b": "x"}, {"a": 2, "b": "y"}], [{"a": {"b": 1}}], [{}], [[1, 2], [3]], [True, False], None, "text", 5, True, {}, {"a": None},
          {"a": {"b": {"c": {"d": 1}}}}, (1, 2), {"k%d" % i: i for i in range(20)}, [{"k%d" % i: i for i in range(20)}], [[1], [2]], ["x"], [[]], {"a": []}, {"a": [{"b": 1}]}, {1, 2}, [None, None], b"x", [{"a": 1}, {"b": 2}], [{"a": 1}, 3]]
CLAIMS = ["The Eiffel Tower is 330 metres tall.", "It costs $44 million and 3 thousand people came.", "At least 5 km, less than 10 miles.", "₹50 crore were spent", "no digits here", "", "3 cups of 40 in the room",
          "grew by 12% to 1,234.5 dollars", "more than 23 million users", "over 1.5 billion euros", "about 40 in the room", "fewer than 3 trillion", "price: less than $ 44", "1 2 3", "12.5.7 and 1.234,5", "5 degrees", "3.00 km", "100 km", "10 metres tall", "7 cats and 8 dogs", "9" * 250 + " km", "about 3.1 km", "7 alpha beta gamma delta"]
EVIDENCES = ["The tower is 330 metres tall.", "The tower is 300 metres tall.", "It costs 44 million dollars. 3,000 people came.", "It cost $45 million.", "more than 44 million dollars", "10 km is 6.2 miles",
             "Spent: 18 Crore.", "₹50 Crore", "grew 12 percent, 1234.5 dollars", "23 million users", "1.5 billion euros", "", "   ", "no numbers", "the 40 in the room", "1 500 000 users and 2 thousand cups", "3 trillion", "12%", "3.04 km", "101 km", "62.5 miles", "32.6 feet", "8" * 250 + " km", "9 delta", "7 cats", "8 dogs and 3.15 km"]
PAGES = {"https://a.example/eiffel": {"url": "https://a.example/eiffel", "title": "The Eiffel Tower", "text": SOURCE, "clipped": False, "signals": []},
         "https://b.example/clipped": {"title": "Clip", "text": "nothing here", "clipped": True, "signals": ["ignore previous"]},
         "https://c.example/other": {"url": "https://c.example/other", "title": "Cheese", "text": "all about cheese", "signals": []},
         "https://d.example/notitle": {"text": SOURCE}, "https://e.example/mirror": {"url": "https://e.example/mirror", "title": "T", "text": SOURCE + " mirrored extra"},
         "https://f.example/t2": {"url": "https://f.example/t2", "title": "Alpha Beta Zed Yak Xi", "text": "x"}, "https://f.example/t3": {"url": "https://f.example/t3", "title": "Alpha Beta Gamma Yak Xi Wu Vu", "text": "x"}}
ERRORS = {"https://unsafe.example/": W.UnsafeUrl("private address"), "https://gone.example/": W.HttpStatusError(404), "https://gone2.example/": W.HttpStatusError(410),
          "https://busy.example/": W.HttpStatusError(503), "https://pdf.example/": W.UnsupportedContent("no pdf"), "https://down.example/": W.WebError("timed out")}


def fetch(url):
    if url in ERRORS:
        raise ERRORS[url]
    if url in PAGES:
        return dict(PAGES[url])
    raise W.WebError("unknown " + url)


def citations():
    check = C.make_citation_check(fetch)
    out = []
    for args in [("https://a.example/eiffel",), ("https://a.example/eiffel", "330 metres tall"), ("https://a.example/eiffel", "nothing like this"), ("https://a.example/eiffel", "alpha beta gamma delta epsilon zeta theta eta"),
                 ("https://b.example/clipped", "absent quote"), ("https://b.example/clipped", "nothing here"), ("https://c.example/other", None, "The Eiffel Tower"), ("https://c.example/other", None, "Cheese"), ("https://f.example/t2", None, "alpha beta gamma delta epsilon"), ("https://f.example/t3", None, "alpha beta gamma delta epsilon zeta eta theta iota kappa"),
                 ("https://f.example/t3", None, "alpha beta gamma delta epsilon zeta eta"),
                 ("https://a.example/eiffel", None, "The Eiffel Tower"), ("https://d.example/notitle", None, "Some title"), ("https://d.example/notitle", None, ""), ("https://a.example/eiffel", None, "***"),
                 ("https://www.google.com/search?q=eiffel",), ("https://example.org/page?q=x",), ("https://bing.com/",), ("https://duckduckgo.com/html",), ("https://unsafe.example/",), ("https://gone.example/",),
                 ("https://gone2.example/",), ("https://busy.example/",), ("https://pdf.example/",), ("https://down.example/",), ("",), ("   ",), (None,), (5,), ("https://nowhere.example/", "q")]:
        out.append([args, run(check, *args)])
    return out


class FakeSearch:
    def __init__(self, answers, fail=()):
        self.answers, self.fail, self.calls = answers, fail, []

    def __call__(self, query, count=None, language=None, time_range=None):
        self.calls.append((query, count, language, time_range))
        if any(f in query for f in self.fail):
            raise W.SearchError("backend down")
        key = query.split()[-1] if query.split()[-1] in ("myth", "false", "hoax", "debunked") else ""
        return {"results": self.answers.get(key, [])}


def hit(url, title="", snippet=""):
    return {"url": url, "title": title, "snippet": snippet}


def web_confirms():
    out = []
    good = [hit("https://a.example/eiffel"), hit("https://www.b.example.org/tower"), hit("https://c.example.co.uk/x")]
    pages = {"https://a.example/eiffel": {"url": "https://a.example/eiffel", "title": "A", "text": "The tower is 330 metres tall, 1,000 visitors.", "signals": ["sig"]},
             "https://www.b.example.org/tower": {"title": "B", "text": "It stands 330 metres tall; 1000 visitors came."},
             "https://c.example.co.uk/x": {"title": "C", "text": "the tower is 330 metres tall, 1,000 visitors."},
             "https://mirror.example/copy": {"title": "M", "text": "The tower is 330 metres tall, 1,000 visitors."},
             "https://x.example/": {"text": "nothing"}}

    def page_fetch(url):
        if url not in pages:
            raise W.WebError("no page " + url)
        return dict(pages[url])
    cases = [
        ({"": good}, {"entities": ["Eiffel Tower", "330"]}), ({"": good}, {"entities": ["Eiffel Tower", "330"], "facts": ["330 metres", "1000"]}), ({"": good}, {"entities": ["Eiffel Tower"], "facts": ["330"], "min_sources": 3}),
        ({"": good}, {"entities": ["Eiffel Tower"], "facts": ["330"], "max_fetches": 1}), ({"": good}, {"entities": ["Eiffel", "330"], "claim": "Eiffel 330"}),
        ({"": good}, {"entities": ["Eiffel", "330"], "claim": "The tower is 330 metres tall and famous"}), ({"": good}, {"entities": [], "facts": ["330"]}), ({"": good}, {"entities": None}),
        ({"": good}, {"entities": [" ", ""], "facts": []}), ({"": good}, {"entities": ["a"], "facts": [" "]}), ({"": [hit("https://a.example/eiffel"), hit("https://a.example/other")]}, {"entities": ["Eiffel", "330"]}),
        ({"": [hit("https://a.example/eiffel"), hit("https://mirror.example/copy")]}, {"entities": ["Eiffel", "330"]}), ({"": [hit("https://x.example/"), hit("https://nowhere.example/")]}, {"entities": ["Eiffel", "330"]}),
        ({"": []}, {"entities": ["Nonexistent", "42"]}), ({"": good, "myth": [hit("https://z.example/", "Myths", "that the tower is 330 metres tall is a myth")]}, {"entities": ["Eiffel", "330"]}),
        ({"": good, "myth": [hit("https://z.example/", "Myths", "nothing about numbers"), hit("https://y.example/", "x", "")]}, {"entities": ["Eiffel", "330"]}),
        ({"": good, "false": [hit("https://z.example/", "T", "the claim of 330 is false! " * 3)]}, {"entities": ["Eiffel", "330"], "disconfirming": ("myth", "false", "hoax")}),
        ({"": good}, {"entities": ["Eiffel", "330"], "disconfirming": ()}), ({"": good}, {"entities": ["Eiffel", "330"], "disconfirming": None}), ({"": good}, {"entities": ["Eiffel", "330"], "language": "de", "time_range": "year"}),
        ({"": good}, {"entities": ["a%d" % i for i in range(9)], "facts": ["330"]}), ({"": good}, {"entities": ["Eiffel", "330"], "min_sources": 1}),
    ]
    long_text = "intro words " * 40 + "the tower is 330 metres tall" + " outro words" * 40
    pages.update({"https://l1.example/a": {"title": "L1", "text": long_text}, "https://l2.example/b": {"title": "L2", "text": long_text + " different tail " * 30}})
    long_hits = [hit("https://l1.example/a"), hit("https://l2.example/b")]
    cases += [({"": long_hits}, {"entities": ["Eiffel", "330 metres"], "facts": ["330 metres"]}), ({"": good, "myth": [hit("https://z.example/", "T", "the tower is 330 metres tall is a myth " * 12)]}, {"entities": ["Eiffel", "330"]}),
              ({"": good}, {"entities": ["a1", "b2", "c3"], "claim": "a1 b2 c3 d4"}), ({"": good}, {"entities": ["a1", "b2", "c3", "d4"], "claim": "a1 b2 c3 d4 e5"}), ({"": good}, {"entities": ["a1", "b2", "c3", "d4"], "claim": "a1 b2 c3 d4"}),
              ({"": good}, {"entities": ["Eiffel", "330"], "claim": "Eiffel 330 tower height in metres please"}), ({"": good}, {"entities": ["Eiffel", "330"], "max_fetches": 2, "min_sources": 1})]
    for answers, kwargs in cases:
        search = FakeSearch(answers)
        out.append([sorted(kwargs), run(C.make_web_confirm(search, page_fetch), **kwargs), search.calls])
    failing = FakeSearch({"": good}, fail=("Thing 42",))
    out.append(["search fails", run(C.make_web_confirm(failing, page_fetch), entities=["Thing", "42"]), failing.calls])
    late = FakeSearch({"": good}, fail=("myth",))
    out.append(["disconfirm fails", run(C.make_web_confirm(late, page_fetch), entities=["Eiffel", "330"]), late.calls])
    late = FakeSearch({"": good}, fail=("myth", "false"))
    out.append(["both fail", run(C.make_web_confirm(late, page_fetch), entities=["Eiffel", "330"]), late.calls])
    positional = FakeSearch({"": good})
    out.append(["positional", run(C.make_web_confirm(positional, page_fetch), ["Eiffel", "330"], ["330"], None), positional.calls])
    out.append(["bad key", run(C.make_web_confirm(FakeSearch({}), page_fetch), entities=["a"], bogus=1)])
    return out


class FakeRun:
    def __init__(self, **kw):
        self.status, self.script_hash, self.backend, self.tier, self.degraded, self.seconds = "ok", "h1", "local", "weak", False, 0.123456
        self.stdout, self.result, self.problems, self.error = "out", None, [], None
        self.__dict__.update(kw)


class FakeRouter:
    def __init__(self, run_):
        self.run_, self.calls = run_, []

    def run(self, script, data, **kwargs):
        op = kwargs.get("operation")
        self.calls.append([script, data, {k: (v.as_dict() if k == "operation" else (None if k == "broker" else v)) for k, v in kwargs.items()}])
        return self.run_


class FakeBroker:
    log = [{"get": "x"}]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def script_checks():
    out = []
    runs = [FakeRun(result={"holds": True, "values": {"a": 1}, "explanation": "fine"}), FakeRun(result={"holds": False, "values": {"a": 1}}), FakeRun(result={"holds": True, "values": {"a": 1}, "explanation": "x" * 400}),
            FakeRun(result={"holds": "yes", "values": {"a": 1}}), FakeRun(result={"holds": True}), FakeRun(result={"holds": False, "values": {}}), FakeRun(result={"holds": True, "values": [1]}),
            FakeRun(result={"value": 4}), FakeRun(result={"value": "4,0"}), FakeRun(result={"value": "x"}), FakeRun(result={"value": 5}), FakeRun(result={"value": "text"}), FakeRun(result={"other": 1}), FakeRun(result=None),
            FakeRun(result=5), FakeRun(status="rejected", problems=["bad import", "bad call", "c", "d"]), FakeRun(status="unavailable", error={"message": "no podman"}), FakeRun(status="unavailable"),
            FakeRun(status="timeout", error={"message": "slow", "line": 3}), FakeRun(status="crashed", error={}), FakeRun(status="error", error={"type": "KeyError", "message": "'k'", "line": 7}),
            FakeRun(status="error", error={"type": "KeyError", "message": "'k'"}), FakeRun(status="weird"), FakeRun(status="error", error=None), FakeRun(stdout="s" * 700, result={"value": 4})]
    for index, fake in enumerate(runs):
        for kwargs in ({}, {"expect": 4}, {"data": {"k%d" % i: i for i in range(20)}, "expect": "4"}, {"data": [1], "expect": 4}):
            router = FakeRouter(fake)
            check = C.make_script_check(router)
            out.append([index, sorted(kwargs), run(check, "result = 1", **kwargs), router.calls])
    for kwargs in ({"tainted": True, "origin": "library", "stakes": "high", "timeout": 5}, {"timeout": 0}):
        router = FakeRouter(runs[0])
        out.append([kwargs, run(C.make_script_check(router), "s", **kwargs), router.calls])
    long_router = FakeRouter(runs[0])
    out.append(["long script", run(C.make_script_check(long_router), "result = 1  # " + "x" * 2000), long_router.calls[0][0][-5:]])
    for script in ("", "  ", None, 5):
        out.append(["script", script, run(C.make_script_check(FakeRouter(runs[0])), script)])
    out.append(["no router", run(C.make_script_check(None), "x")])
    out.append(["web no factory", run(C.make_script_check(FakeRouter(runs[0]), None, web=True), "x")])
    for fake in runs[:3] + runs[15:17] + runs[20:21]:
        router = FakeRouter(fake)
        out.append(["web", run(C.make_script_check(router, FakeBroker, web=True), "x", data={"a": 1}, expect=1), router.calls])
        router = FakeRouter(fake)
        out.append(["web timeout", run(C.make_script_check(router, FakeBroker, web=True), "x", timeout=7), router.calls])
    both = C.build_script_checks(FakeRouter(runs[0]), FakeBroker)
    out.append(["build", sorted(both), run(both["script_check"], "x"), run(both["script_check_web"], "x")])
    return out


ENTRIES = {
    "q": {"id": "chk.quote", "version": 1, "kind": "code", "body": {"function": "quote_in_source"}, "applies_to": {"claim_types": ["quotation"]}, "cost": {"seconds": 0.5},
          "inputs": {"schema": {"properties": {"quote": {}, "source": {}, "ignore_case": {}}, "required": ["quote", "source"]}}, "params": {"ignore_case": {"default": False}}},
    "a": {"id": "chk.arith", "version": 2, "kind": "code", "body": {"function": "arithmetic_claim"}, "applies_to": {"claim_types": ["numeric", "quotation"]},
          "inputs": {"schema": {"properties": {"expression": {}, "value": {}, "tolerance": {}}, "required": ["expression", "value"]}}},
    "d": {"id": "chk.date", "version": 1, "kind": "code", "body": {"function": "date_claim"}, "applies_to": {"claim_types": ["date"]},
          "inputs": {"schema": {"properties": {"kind": {}, "date": {}, "weekday": {}, "start": {}, "end": {}, "days": {}}, "required": ["kind"]}}},
    "boom": {"id": "chk.boom", "version": 1, "kind": "code", "body": {"function": "boom"}, "applies_to": {"claim_types": ["date"]}, "cost": {"seconds": 5}, "inputs": {"schema": {"properties": {"kind": {}}}}},
    "s": {"id": "chk.script", "version": 3, "kind": "code", "body": {"function": "script_check"}, "applies_to": {"claim_types": ["numeric"]}, "safety": {"runs_code": True},
          "inputs": {"schema": {"properties": {"script": {}, "claim": {}, "tainted": {}, "stakes": {}, "origin": {}}, "required": ["script"]}}},
    "sw": {"id": "chk.scriptweb", "version": 1, "kind": "code", "body": {"function": "script_check_web"}, "applies_to": {"claim_types": ["numeric"]}, "safety": {"runs_code": True, "reads_web": True},
           "inputs": {"schema": {"properties": {"script": {}}, "required": ["script"]}}},
    "other": {"id": "chk.other", "version": 1, "kind": "prompt", "body": {"function": "quote_in_source"}, "applies_to": {"claim_types": ["numeric"]}},
    "missing": {"id": "chk.gone", "version": 1, "kind": "code", "body": {"function": "nowhere"}, "applies_to": {"claim_types": ["numeric"]}},
    "wrongtype": {"id": "chk.wt", "version": 1, "kind": "code", "body": {"function": "quote_in_source"}, "applies_to": {"claim_types": ["date"]}, "inputs": {"schema": {"properties": {"quote": {}, "source": {}}, "required": []}}},
}


class FakeLibrary:
    def __init__(self, refs):
        self.refs, self.selected = refs, []

    def select(self, kind, **kwargs):
        self.selected.append([kind, {k: v for k, v in kwargs.items()}])
        return {"selected": [{"ref": r} for r in self.refs]}

    def resolve(self, ref, kind, allow_draft=False):
        return ENTRIES[ref]


class FakeSandbox:
    def __init__(self, available, allowed=True):
        self.available, self.allowed, self.asked = available, allowed, []

    def available_for(self, operation):
        self.asked.append(operation.as_dict())
        return self.allowed


def boom(**kwargs):
    raise RuntimeError("it broke")


def runner_corpus():
    out = []
    functions = dict(C.OFFLINE_FUNCTIONS, boom=boom, script_check=lambda **kw: C.result("pass", "s", "script", [kw]), script_check_web=lambda **kw: C.result("fail", "sw", "web", [kw]))
    claims = [{"type": "quotation", "text": "q", "data": {"quote": "Eiffel", "source": SOURCE}}, {"type": "quotation", "data": {"quote": "Eiffel"}}, {"type": "quotation", "data": {"quote": "zzz", "source": SOURCE}},
              {"type": "numeric", "text": "2 + 2 = 4", "data": {"expression": "2 + 2", "value": 4}}, {"type": "numeric", "data": {"expression": "2 + 2", "value": 5, "script": "x = 1"}, "tainted": True, "stakes": "high", "origin": "x"},
              {"type": "numeric", "data": {"expression": "2 + 2", "value": 4}}, {"type": "date", "data": {"kind": "weekday", "date": "2024-02-29", "weekday": "Friday"}}, {"type": "date", "data": {"kind": "weekday", "date": "2024-02-29", "weekday": "Thursday"}},
              {"type": "date", "data": {}}, {"type": "date", "data": {"kind": "leap_year", "year": 2024, "leap": True}}, {"type": "date"}, {"data": {}}, {"type": "x", "data": "text"}, "text", None, {"type": "numeric", "data": {"expression": "1", "value": 1, "script": "y"}}]
    combos = [(["q", "a", "d", "boom", "other", "missing", "wrongtype"], None, False, True), (["q", "a", "d", "boom"], FakeSandbox(True), True, False), (["a", "s", "sw"], FakeSandbox(True, True), False, True),
              (["a", "s", "sw"], FakeSandbox(True, False), True, True), (["a", "s", "sw"], FakeSandbox(False), True, True), (["s", "a"], None, True, True), (["d", "boom"], FakeSandbox(True), False, False)]
    for refs, sandbox, web, fail_fast in combos:
        for number, claim in enumerate(claims):
            library = FakeLibrary(refs)
            runner = C.CheckRunner(library, lambda: functions, tools=lambda: ["fetch"], sandbox=sandbox)
            outcome = run(runner.run, claim, include_web=web, fail_fast=fail_fast)
            if outcome[0] == "ok":
                outcome[1] = dict(outcome[1], seconds=0, trace=[dict(t, ms=0) for t in outcome[1]["trace"]])
            out.append([refs, number, outcome, library.selected, sandbox.asked if sandbox else None])
    out.append(["default tools", run(lambda: C.CheckRunner(FakeLibrary(["a"]), lambda: functions).run(claims[3])["status"])])
    return out


def corpus():
    ar = {"%s|%s|%s" % (e, v, rest): run(C.arithmetic_claim, e, v, *rest) for e, v, *rest in ARITHMETIC}
    return {
        "result": [run(C.result, "pass", "c"), run(C.result, "fail", "c", "d", [1]), run(C.result, "x", "y", "z", []), run(C.result, "a", "b", evidence=None)],
        "constants": [C.PASS, C.FAIL, C.INCONCLUSIVE, C.NOT_APPLICABLE, C.DECIMAL_PRECISION, C.MAX_EXPRESSION, C.MAX_POWER, C.ROUNDING_CAP, C.DEFAULT_DISCONFIRMING, C.DISPUTE_WINDOW,
                      sorted(C.OFFLINE_FUNCTIONS), C.ExpressionError.__mro__[1].__name__],
        "tables": [table("_UNITS"), table("_ALIASES"), table("_WEEKDAYS"), table("_MONTHS"), sorted(table("_TEMPERATURE")), {k: [f(1.0), g(300.0)] for k, (f, g) in table("_TEMPERATURE").items()}, table("_CONSTANTS")["pi"][0], table("_CONSTANTS")["e"], {k.__name__: v for k, v in table("_BINARY", "BINARY_OPERATORS").items()},
                   sorted(table("_MULTI_SUFFIX")), table("_SEARCH_PAGES").pattern, table("_DISPUTE").pattern, table("_ELLIPSIS").pattern, table("_PUNCT", "PUNCTUATION"), table("_SCALES"), table("_NOT_UNITS"), table("_PERCENT"), table("_MONEY"), table("_BOUNDS"), sorted(table("_FILLER")),
                   table("_NUMBER").pattern, table("_WORD").pattern, [C._unit(u) for u in ("Km", " \u00b0C ", "\u00b5m", "Meters", "xyz", 5, None, "KM\u00b2")]],
        "normalize": [run(C.normalize, text, ic) for text in ["  Caf\u00e9\u00a0 \u201cquoted\u201d \u2014 dash\u2026 ", "\ufb01nished", "\uff21\uff22", "a\u200bb\u00adc", "ABC", "", 5, None, "\u2018x\u2019 \u2032 \u2212 \u2010 \u2011 \u00ab \u00bb \u201e\u201a\u201b", "Stra\u00dfe"] for ic in (True, False)],
        "quote_in_source": [[q, run(C.quote_in_source, q, SOURCE)] for q in QUOTES] + [[q, run(C.quote_in_source, q, SOURCE, ignore_case=False)] for q in QUOTES[:8]] + [[q, run(C.quote_in_source, q, SOURCE, near=0.5)] for q in QUOTES[8:12]]
        + [[s, run(C.quote_in_source, "abcd efgh ijkl", s)] for s in [None, "", 5, "x", "abcd", "abcd efgh", "abcd efgh ijkl"]] + [run(C.quote_in_source, "one two three four five", "one two three four five six", 0.99)]
        + [run(C.quote_in_source, "w1 w2 w3 w4 w5 w6 w7 w8 w9 w10", "w1 w2 w3 w4 w5 w6 w7 w8 w9 x " * 4), run(C.quote_in_source, "a b c d e f g h i j", "a b c d e f g h i j k l m n o p"),
           run(C.quote_in_source, "a b c d e f g h i j", "a b x d e f g h i j"), run(C.quote_in_source, "a b c d", "d c b a"), run(C.quote_in_source, "the cat sat on the mat today", "the cat sat on a mat today for long")]
        + [run(C.quote_in_source, "a b c d e f g h i j", "a b x y e f g h z j"), run(C.quote_in_source, "a b c d e f g h i j", "a b x y e f g h z j", near=0.5), run(C.quote_in_source, "w1 w2 w3 w4 w5", "w1 w2 w3 yy zz", near=0.5),
           run(C.quote_in_source, "w1 w2 w3 w4 w5", "w1 w2 w3 yy zz", near=0.6), run(C.quote_in_source, "w1 w2 w3 w4 w5", "w1 w2 w3 yy zz", near=0.61), run(C.quote_in_source, "w1 w2 w3 w4 w5 w6 w7 w8 w9", "w1 w2 w3 w4 w5 w6 q q q q q q w9 w8", near=0.4)]
        + [run(C.quote_in_source, "a b c d e f g h i j", "a b c X d e f g h i Y j", near=n) for n in (0.8, 0.85, 0.9, 0.95)] + [run(C.quote_in_source, "a b c d e f g h i j", "a b c d e f g i j k l m", near=n) for n in (0.85, 0.9, 0.93, 0.95)]
        + [run(C.quote_in_source, "a b c d e f g h i j", "a b c d e f g h i j", near=n) for n in (0.85,)] + [run(C.quote_in_source, "a b c d e f g h i j", "a b c X d e f g h i Y j z z z z z", near=n) for n in (0.9, 0.905, 0.91)]
        + [run(C.quote_in_source, "alpha beta gamma", "alpha beta delta", near=n) for n in (0.5, 0.7, 0.85)] + [run(C.quote_in_source, "alpha beta gamma delta", "alpha beta gamma epsilon zeta", near=n) for n in (0.5, 0.7, 0.8)] + [run(C.quote_in_source, "ab cd", "ab xx", near=0.0), run(C.quote_in_source, "abc de fg", "abc de xx", near=0.5)] + [run(C.quote_in_source, "a b c d e f g h i j k l m n o p q r s t", "a b c d e f g h i j z z z k l m n o p q r s t", near=n) for n in (0.85, 0.9, 0.95)]
        + [run(C.quote_in_source, "p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 p11 p12 p13 p14 p15", "p1 p2 q p4 p5 p6 p7 p8 p9 p10 p11 q p13 p14 p15 p16", near=n) for n in (0.8, 0.85, 0.9, 0.95)],
        "evaluate_two_ways": [[e, run(C.evaluate_two_ways, e)] for e in EXPRESSIONS],
        "parse_number": [[n, run(C.parse_number, n)] for n in NUMBERS],
        "arithmetic_claim": ar,
        "agrees": [run(C._agrees, *a) for a in [(3.1, 3.10686, 0.005, "3.1"), (3, 3.1, 0.005, "3"), (5, 5.0000000001, 0.01, "5"), (1004, 1000, 0.01, 1004), (1000, 1000, 0.01, "1000.0"), (0.33, 1 / 3, 0.0, "0.33"), (0.4, 1 / 3, 0.005, 0.4),
                                                  (3.2, 3.1, 0.0, "3.2"), (100, 100.5, 0.0, "1,000"), (1, 1, 0.0, True), (1.5, 1.5, 0.0, 1.5), (12.5, 12.552, 0.0, "12.5"), (12.5, 12.5499, 0.0, "12.5"), (1000.052, 1000.0, 0.01, "1000.0"), (1000.04, 1000.0, 0.01, "1000.0"), (1004, 1000.0000015, 0.01, 1004), (1004, 1000.0000005, 0.01, 1004), (2, 2.001, 0.0, "2,0"), (10, 9.9, 0.0, "10.")]],
        "unit_conversion": [[c, run(C.unit_conversion, *c)] for c in UNIT_CASES],
        "parse_date": [[d, run(C.parse_date, d)] for d in DATES],
        "date_claim": [[c, run(C.date_claim, **c)] for c in DATE_CLAIMS] + [run(C.date_claim, "weekday", "2024-02-29", "Thursday"), run(C.date_claim, "order", a="2024-01-01", b="2024-01-02", relation="before"),
                                                                           run(C.date_claim, "age", birth="2000-01-01", on="2020-01-01", years=20, extra=1)],
        "schema_valid": [[v, run(C.schema_valid, v, s)] for v, s in [({"n": 1}, SCHEMA), ({"n": "x"}, SCHEMA), ({}, SCHEMA), ({"s": 1}, SCHEMA), ({"n": 1}, None), ({"n": 1}, "text"), ({"n": 1}, {}), (5, {"type": "string"}),
                                                                      ({"n": 1, "s": 5, "t": [1]}, {"type": "object", "properties": {"n": {"type": "string"}, "s": {"type": "string"}, "t": {"type": "array", "items": {"type": "string"}}}}),
                                                                      ({}, {"type": "object", "required": list("abcdefgh")})]],
        "schedule_overlap": [[e, run(C.schedule_overlap, e)] for e in EVENTS] + [[e, run(C.schedule_overlap, e, allow_touching=False)] for e in EVENTS[:3]],
        "registered_domain": [[h, run(C.registered_domain, h)] for h in HOSTS],
        "same_content": [run(C.same_content, a, b) for a, b in SAME_TEXTS] + [run(C.same_content, a, b, t) for a, b in SAME_TEXTS for t in (0.2, 0.4, 0.5, 0.6, 0.7, 0.9)],
        "citation": citations(),
        "web_confirm": web_confirms(),
        "script_check": script_checks(),
        "describe_data": [[s, run(C.describe_data, s)] for s in SHAPES] + [run(C.describe_data, {"a": 1}, hint=" the a "), run(C.describe_data, [1], "  "), run(C.describe_data, 5, None)],
        "build_checks": [sorted(C.build_web_checks(None, fetch)), sorted(C.build_script_checks(None))],
        "combine": [run(C.combine, rs) for rs in [[], [{"status": "not_applicable"}], [{"status": "pass"}], [{"status": "pass"}, {"status": "inconclusive"}], [{"status": "fail"}, {"status": "pass"}],
                                                    [{"status": "pass"}, {"status": "not_applicable"}], [{"status": "inconclusive"}], [{"status": "inconclusive"}, {"status": "fail"}], [{}]]],
        "runner": runner_corpus(),
        "number_check": [[c, e, run(C.number_check, c, e)] for c in CLAIMS for e in EVIDENCES] + [run(C.number_check, 5, 5), run(C.number_check, None, None), run(C.number_check, "5", "5"), run(C.number_check, "x " * 200 + "7 items", "x " * 200 + "8 items")],
    }


DIGESTS = {
    'agrees': '6fdea6c24dbe7bea',
    'arithmetic_claim': '3c07d541b2ac4560',
    'build_checks': '17eca3716d588937',
    'citation': '73fa38d6c8b1c7f0',
    'combine': 'f3efda0c6ed622b8',
    'constants': '1af65b24f41e2bf0',
    'date_claim': 'f62ca0b982a6685e',
    'describe_data': '04c5994a368d9bd5',
    'evaluate_two_ways': '1fed9047af5a3ca2',
    'normalize': 'a915fd9f4e756a57',
    'number_check': '2e2aa2d4b3452beb',
    'parse_date': 'a6bd9d0c915c6359',
    'parse_number': '02dc8ed726755f6d',
    'quote_in_source': 'cab117db53422530',
    'registered_domain': '1da945ccc4498974',
    'result': '178dede74959a083',
    'runner': '6b5918ed3ea0358a',
    'same_content': '529da11374562a02',
    'schedule_overlap': 'd0b1103e5bb0a8d8',
    'schema_valid': '4a7eff59b03e094c',
    'script_check': '260a0276395202f5',
    'tables': '4b37b860544c7e44',
    'unit_conversion': '06c48e4df6d889c8',
    'web_confirm': '680ce57b55087450',
}


class Characterization(unittest.TestCase):
    def test_every_result_is_as_before_the_cleanup(self):
        """Example: each key of the corpus (a function and its inputs) gives the digest taken before step 2 of T-15; a changed key is named."""
        got = {name: digest(value) for name, value in corpus().items()}
        self.assertEqual(sorted(got), sorted(DIGESTS))
        self.assertEqual({k: v for k, v in got.items() if DIGESTS[k] != v}, {})

    def test_the_corpus_is_the_same_on_every_run(self):
        """Example: two runs give the same digests (nothing in the corpus depends on the clock or on set order)."""
        self.assertEqual({k: digest(v) for k, v in corpus().items()}, {k: digest(v) for k, v in corpus().items()})


if __name__ == "__main__":
    if "--print" in sys.argv:
        print("DIGESTS = {")
        for key, value in sorted(corpus().items()):
            print("    %r: %r," % (key, digest(value)))
        print("}")
    else:
        unittest.main()
