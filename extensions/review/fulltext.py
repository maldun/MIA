"""
The full text of a work for the review (RV34, REQ-WFM-028): the open access link of the work, the text of the page or of the PDF, cut by code into sections that fit a model (RV2).
Open access only: a work without a link, or one that cannot be read, stays at abstract level and the reason is kept in `notes`.

  F1  a heading is a whole line of at most 60 characters, optionally numbered ("1.", "2 ", "II."), that is one of the usual section names; a sentence with such a word is not one
  F2  the text before the first heading is the section "Start"; References, Bibliography and Acknowledgements and everything after them are dropped
  F3  a section longer than max_chars is cut at blank lines into parts "Name (1)", "Name (2)" (one paragraph longer than max_chars is cut hard); without any heading the parts are "Part n"
  F4  the conclusion is the section Conclusion(s), else the last section, else ""
  F5  a PDF is read by paper_reader.read_pdf (Docling, and pdftotext inside the wall of pdf_text.py, W1 to W3, as fallback); its sections are used when it has headings;
      a pdf_to_text handed in replaces the reader; without the wall and without Docling the work stays at abstract level
  F6  the page is untrusted (TB-paper): phrases that look like instructions are listed in `signals`; the model prompts delimit the text as data
"""
import importlib
import os
import re
import tempfile

HEADINGS = {"abstract", "introduction", "background", "related work", "methods", "method", "materials and methods", "methodology", "results", "discussion", "results and discussion",
            "conclusion", "conclusions", "limitations", "summary"}
STOPS = {"references", "bibliography", "acknowledgements", "acknowledgments"}
_NUMBER = re.compile(r"^(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+")
_PARAGRAPHS = re.compile(r"\n\s*\n")
PDF_TYPE = "application/pdf"
MAX_PDF_BYTES = 20 * 1024 * 1024


def _heading(line):
    line = line.strip()
    if not line or len(line) > 60:
        return None
    name = _NUMBER.sub("", line).strip().rstrip(":")
    return name if name.lower() in HEADINGS | STOPS else None


def _parts(name, text, max_chars, numbered=False):
    """[(name, text)]: the text cut at blank lines into parts of at most max_chars"""
    pieces = []
    for paragraph in (p.strip() for p in _PARAGRAPHS.split(text)):
        while len(paragraph) > max_chars:
            pieces.append(paragraph[:max_chars])
            paragraph = paragraph[max_chars:].strip()
        if paragraph:
            pieces.append(paragraph)
    parts = []
    for piece in pieces:
        if parts and len(parts[-1]) + 2 + len(piece) <= max_chars:
            parts[-1] += "\n\n" + piece
        else:
            parts.append(piece)
    if numbered:
        return [("%s %d" % (name, i), part) for i, part in enumerate(parts, 1)]
    if len(parts) == 1:
        return [(name, parts[0])]
    return [("%s (%d)" % (name, i), part) for i, part in enumerate(parts, 1)]


def cut_sections(text, max_chars=6000):
    """{"sections": [{"name", "text"}], "conclusion": text}"""
    raw, name, lines, headed = [], "Start", [], False
    for line in text.splitlines():
        heading = _heading(line)
        if heading is None:
            lines.append(line)
            continue
        raw.append((name, "\n".join(lines).strip()))
        if heading.lower() in STOPS:
            lines, name = [], None
            break
        name, lines, headed = heading, [], True
    if name is not None:
        raw.append((name, "\n".join(lines).strip()))
    raw = [(n, t) for n, t in raw if t]
    if not raw:
        return {"sections": [], "conclusion": ""}
    if not headed:
        sections = _parts("Part", "\n\n".join(t for _, t in raw), max_chars, numbered=True)
    else:
        sections = [part for n, t in raw for part in _parts(n, t, max_chars)]
    conclusion = next((t for n, t in raw if n.lower().startswith("conclusion")), sections[-1][1])
    return {"sections": [{"name": n, "text": t} for n, t in sections], "conclusion": conclusion[:max_chars]}



def _core(name):
    """a module of the core, loaded when it is needed: as a part of the package (python -m MIA) by its place, as a script (the tests) by its name"""
    if __package__:
        try:
            return importlib.import_module("..." + name, package=__package__)
        except (ImportError, ValueError):             # ValueError: as a script (extensions.review.fulltext) there is no package above
            pass
    return importlib.import_module(name)

def _from_reader(read, max_chars):
    """the cut of paper_reader.read_pdf in the form of cut_sections; a text without headings is cut by cut_sections (parts)"""
    if not any(name != "Start" for name, _ in read["sections"]):
        return cut_sections(read["text"], max_chars)
    sections = [part for name, text in read["sections"] for part in _parts(name, text, max_chars)]
    conclusion = next((t for n, t in read["sections"] if n == read["conclusion"]), sections[-1][1] if sections else "")
    return {"sections": [{"name": n, "text": t} for n, t in sections], "conclusion": conclusion[:max_chars]}


class FullTextSource:
    """full_text(work) for ReviewRun: the cut text of the open access link of the work, or None (the reason is in notes[id]). get(url, accept, max_bytes) is WebClient.get;
    pdf_to_text(bytes) replaces the reader of PDFs (paper_reader.read_pdf, Docling with the pdftotext fallback) when given; extract_text (gives {"title", "text"}) and injection_signals are those of web_tools (the defaults are loaded only when needed)"""

    def __init__(self, get, pdf_to_text=None, extract_text=None, injection_signals=None, max_chars=6000):
        self.get, self.max_chars, self.notes = get, max_chars, {}
        self._pdf, self._extract, self._signals = pdf_to_text, extract_text, injection_signals

    def _note(self, work, why):
        self.notes[work.get("doi") or work.get("title") or ""] = why

    @staticmethod
    def _read_pdf(body):
        """the reader takes a file: the bytes go to a temporary one, removed at once"""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "paper.pdf")
            with open(path, "wb") as fp:
                fp.write(body)
            return _core("paper_reader").read_paper(path)       # read_paper: the Docling limit is the option of the app's setup_cfg.json (REQ-CTQ-055)

    def __call__(self, work):
        url = work.get("oa_url")
        if not url:
            return self._note(work, "no open access link")
        web_tools = _core("web_tools")
        ALLOWED_TYPES = web_tools.ALLOWED_TYPES
        if self._extract is None:
            self._extract, self._signals = web_tools.extract_text, web_tools.injection_signals
        try:
            page = self.get(url, accept=tuple(ALLOWED_TYPES) + (PDF_TYPE,), max_bytes=MAX_PDF_BYTES)
            cut = None
            if page["content_type"] == PDF_TYPE and self._pdf is None:
                read = self._read_pdf(page["body"])
                text, cut = read["text"], _from_reader(read, self.max_chars)
                cut["fallback"] = read["fallback"]
            elif page["content_type"] == PDF_TYPE:
                text = self._pdf(page["body"])["text"]
            else:
                text = self._extract(page["text"])["text"]
        except Exception as exc:                  # WebError, PdfError, PdfUnavailable: the work stays at abstract level
            return self._note(work, "%s: %s" % (type(exc).__name__, exc))
        cut = cut or cut_sections(text, self.max_chars)
        if not cut["sections"]:
            return self._note(work, "the page has no text")
        cut["source"] = page["url"]
        cut["truncated"] = page["truncated"]
        cut["signals"] = self._signals(text) if self._signals else []
        return cut
