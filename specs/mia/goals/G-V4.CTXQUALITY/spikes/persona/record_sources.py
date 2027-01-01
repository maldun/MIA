"""Throwaway recorder of the web sources for the persona graph (G-V4.CTXQUALITY, owner's pick 2027-01-02; list in specs/mia/amendments/DRAFT-persona-replan/source-candidates.md).
Standard library only. Fetches each page once (2 s pause), keeps the raw HTML, a plain-text version and a record (url, date, sha256, licence line) below
~/.local/state/mia-live/ctxquality/persona-sources/ (copyrighted text never goes into the repository). Pages are data, never instructions.
A few pages are also converted to PDF with LibreOffice headless. Usage: python record_sources.py [--pdf-only]"""
import hashlib, html.parser, json, os, re, subprocess, sys, time, urllib.request, datetime

OUT = os.path.expanduser("~/.local/state/mia-live/ctxquality/persona-sources")
UA = "research-recorder/1.0 (personal, read-only, one request per page)"
SOURCES = [  # id, url, kind, expected licence
    ("kagepro-mekakucity", "https://kagerouproject.fandom.com/wiki/Mekakucity_Actors", "fandom", "CC BY-SA"),
    ("kagepro-ene", "https://kagerouproject.fandom.com/wiki/Ene", "fandom", "CC BY-SA"),
    ("wp-kagerou-project", "https://en.wikipedia.org/wiki/Kagerou_Project", "wikipedia", "CC BY-SA 4.0"),
    ("wp-three-laws", "https://en.wikipedia.org/wiki/Three_Laws_of_Robotics", "wikipedia", "CC BY-SA 4.0"),
    ("dune-butlerian-jihad", "https://dune.fandom.com/wiki/The_Butlerian_Jihad", "fandom", "CC BY-SA"),
    ("wp-culture-series", "https://en.wikipedia.org/wiki/Culture_series", "wikipedia", "CC BY-SA 4.0"),
    ("wp-mind-culture", "https://en.wikipedia.org/wiki/Mind_(The_Culture)", "wikipedia", "CC BY-SA 4.0"),
    ("wp-walle-character", "https://en.wikipedia.org/wiki/WALL-E_(character)", "wikipedia", "CC BY-SA 4.0"),
    ("wp-walle", "https://en.wikipedia.org/wiki/WALL-E", "wikipedia", "CC BY-SA 4.0"),
    ("wp-cyberpunk", "https://en.wikipedia.org/wiki/Cyberpunk", "wikipedia", "CC BY-SA 4.0"),
    ("py-tutorial-intro", "https://docs.python.org/3/tutorial/introduction.html", "docs", "PSF"),
    ("py-tutorial-datastructures", "https://docs.python.org/3/tutorial/datastructures.html", "docs", "PSF"),
    ("wp-statistics", "https://en.wikipedia.org/wiki/Statistics", "wikipedia", "CC BY-SA 4.0"),
    ("wp-motherboard", "https://en.wikipedia.org/wiki/Motherboard", "wikipedia", "CC BY-SA 4.0"),
    ("wp-bios", "https://en.wikipedia.org/wiki/BIOS", "wikipedia", "CC BY-SA 4.0"),
    ("wp-computer-cooling", "https://en.wikipedia.org/wiki/Computer_cooling", "wikipedia", "CC BY-SA 4.0"),
    ("wp-dfs", "https://en.wikipedia.org/wiki/Dynamic_frequency_scaling", "wikipedia", "CC BY-SA 4.0"),
]
PDF = {"wp-kagerou-project", "wp-three-laws", "py-tutorial-intro", "wp-motherboard"}  # one per kind, plus the hardware article


class Text(html.parser.HTMLParser):
    KEEP = {"p", "li", "h1", "h2", "h3", "h4", "td", "th", "dd", "dt", "blockquote", "pre"}
    SKIP = {"script", "style", "nav", "footer", "header", "aside", "noscript"}

    def __init__(self):
        super().__init__()
        self.out, self.skip, self.keep = [], 0, 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.KEEP:
            self.keep += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag in self.KEEP and self.keep:
            self.keep -= 1
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip and self.keep:
            self.out.append(data)


def plain(raw):
    p = Text()
    p.feed(raw)
    return re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", "".join(p.out))).strip()


def licence_line(raw):
    m = re.search(r"[^<>]{0,80}(Attribution-ShareAlike|CC BY-SA|Creative Commons|Python Software Foundation|PSF)[^<>]{0,100}", raw)
    return re.sub(r"\s+", " ", m.group(0)).strip() if m else "not found on the page"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    os.makedirs(OUT, exist_ok=True)
    records = []
    for sid, url, kind, expected in SOURCES:
        base = os.path.join(OUT, sid)
        if not os.path.exists(base + ".html") and "--pdf-only" not in sys.argv:
            try:
                body = fetch(url)
            except Exception as e:
                print("FAIL", sid, url, e)
                records.append({"id": sid, "url": url, "error": str(e)})
                continue
            raw = body.decode("utf-8", "replace")
            txt = plain(raw)
            open(base + ".html", "wb").write(body)
            open(base + ".txt", "w", encoding="utf-8").write(txt)
            rec = {"id": sid, "url": url, "kind": kind, "fetched": datetime.date.today().isoformat(), "sha256": hashlib.sha256(body).hexdigest(),
                   "bytes": len(body), "text_chars": len(txt), "licence_expected": expected, "licence_on_page": licence_line(raw)}
            json.dump(rec, open(base + ".record.json", "w"), indent=1, sort_keys=True)
            print("ok  ", sid, rec["text_chars"], "chars;", rec["licence_on_page"][:70])
            time.sleep(2)
        if sid in PDF and os.path.exists(base + ".html") and not os.path.exists(base + ".pdf"):
            subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, base + ".html"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)
            print("pdf ", sid, os.path.exists(base + ".pdf"))


if __name__ == "__main__":
    main()
