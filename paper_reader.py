"""The shared reader of G-V4.CTXQUALITY slice S1a (D-1016, REQ-CTQ-043 to 049): Docling (OCR off) through a docling-serve instance, pdftotext in its wall as fallback, the cutter
rules of reader B (workflow-review.md section 9), and parts for texts without headings.

  R1  read_pdf asks Docling first; if it raises or needs longer than `timeout` seconds, pdftotext reads the file and "fallback" names why (REQ-CTQ-044)
  R2  cut() finds headings by the rules of reader B: small caps rejoined, numbered / capital / usual names, no Table or Fig lines, the body ends at the last
      References-like heading, the conclusion is chosen by name (REQ-CTQ-045 to 048)
  R3  split_parts() cuts a text without headings at paragraph ends into parts of at most a quarter of the context (REQ-CTQ-049)

Docling runs outside MIA's process, as the docling-serve image (DEP-4): URL from MIA_DOCLING_URL, default http://localhost:5001.
"""
import math
import os
import re
import time

try:
    from . import config as _config
    from .constants import READER_DOCLING_SECONDS_KEY
    from .pdf_text import pdf_to_text
    from .review_constants import DOCLING_HEALTH_TIMEOUT, CHARS_PER_TOKEN, PART_SHARE_DIVISOR, READER_DOCLING_SECONDS_DEFAULT
except ImportError:  # used as plain script / in tests
    import config as _config
    from constants import READER_DOCLING_SECONDS_KEY
    from pdf_text import pdf_to_text
    from review_constants import DOCLING_HEALTH_TIMEOUT, CHARS_PER_TOKEN, PART_SHARE_DIVISOR, READER_DOCLING_SECONDS_DEFAULT

DOCLING_URL = "http://localhost:5001"
SMALL_CAPS = re.compile(r"\b([A-Z]) ([A-Z]{2,})\b")          # pdftotext writes the small caps of IEEE headings as "C ONCLUSION"
NUMBER = re.compile(r"^(?:[IVX]+|\d+(?:\.\d+)*)\.?\s+(\S.*)$")
CAPTION = re.compile(r"^\s*(table\s+[ivx\d]+|fig\.?\s*\d+|figure\s+\d+)\s*[.:]?\s*$", re.I)
STOP = re.compile(r"^(references|bibliography|acknowledge?ments?|acknowledgment|appendix|appendices|biograph|about the authors?)\b", re.I)
CONCLUSION = re.compile(r"conclu", re.I)
SUMMARY = re.compile(r"summary|concluding|discussion", re.I)
MAIN = re.compile(r"introduction|method|results|evaluation|discussion|conclu", re.I)
MARKDOWN = re.compile(r"^#{1,6}\s+(.*)$")
LIST_HEADING = re.compile(r"^-\s+((?:[IVX]+|\d+(?:\.\d+)*)\.?\s+[A-Z][A-Z &/-]{3,})$")   # Docling sometimes makes a heading a list item
SMALL_WORDS = {"a", "an", "and", "as", "at", "by", "for", "from", "in", "of", "on", "or", "the", "to", "with", "vs", "via"}
USUAL = {"abstract", "introduction", "conclusion", "conclusions", "summary", "discussion", "results", "methods", "related work", "background"}


def rejoin(line):
    return SMALL_CAPS.sub(r"\1\2", line)


def heading(line):
    """the heading's name (rejoined, number kept), or None, for one line of pdftotext output"""
    s = rejoin(line.strip())
    if not s or len(s) > 80 or s.endswith((".", ",", ";", ":")) or re.match(r"^(table|fig\.?|figure)\b", s, re.I):
        return None
    m = NUMBER.match(s)
    rest = m.group(1) if m else s
    words = re.findall(r"[A-Za-z][A-Za-z&'/-]*", rest)
    if not words or len(words) > 10 or not rest[0].isupper():
        return None
    if STOP.match(rest) or rest.isupper() and len(rest) >= 4:
        return s
    if m:                                                    # numbered: Title Case or ALL CAPS, not a footnote sentence
        content = [w for w in words if w.lower() not in SMALL_WORDS]
        caps = sum(w[0].isupper() for w in content) / max(1, len(content))
        return s if caps >= 0.6 else None
    return s if rest.lower() in USUAL else None


def unnumbered(name):
    m = NUMBER.match(name)
    return m.group(1) if m else name


def blocks_of(text):
    """[(name or None, text)] in document order; markdown headings of Docling are trusted, plain lines go through heading()"""
    blocks, name, lines, caption = [], None, [], False
    for line in text.splitlines():
        md = MARKDOWN.match(line)
        if md:
            h = rejoin(md.group(1).strip())
        elif caption:                                        # the line after "TABLE III" or "Fig. 2" is a caption, not a heading
            h = None
        else:
            item = LIST_HEADING.match(line.strip())
            h = heading(item.group(1) if item else line)
        if line.strip():
            caption = bool(CAPTION.match(line))
        if not h:
            lines.append(line)
            continue
        blocks.append((name, "\n".join(lines)))
        name, lines = h, []
    blocks.append((name, "\n".join(lines)))
    return blocks


def cut(text):
    """{"sections": [(heading, text)], "introduction", "conclusion", "body_end"}: the sections of the body, the names of the introduction and
    the conclusion, and the heading that ended the body (all None when absent)"""
    blocks = blocks_of(text)
    main = [i for i, (n, _) in enumerate(blocks) if n and MAIN.search(n)]
    body, body_end = [], None
    for i, (name, block) in enumerate(blocks):
        if name and STOP.match(unnumbered(name)) and not any(j > i for j in main):   # an early "References" (a table row) must not end the body
            body_end = name
            break
        if block.strip():
            body.append((name or "Start", block.strip()))
    names = [n for n, _ in body]
    introduction = next((n for n in names if re.search("introduction", n, re.I)), None)
    pick = next((i for i in range(len(names) - 1, -1, -1) if CONCLUSION.search(names[i])), None)
    if pick is None:
        pick = next((i for i in range(len(names) - 1, -1, -1) if SUMMARY.search(names[i])), None)
    if pick is None and names:
        pick = len(names) - 1
    return {"sections": body, "introduction": introduction, "conclusion": names[pick] if pick is not None else None, "body_end": body_end}


def count_tokens(text):
    """an estimate, three characters per token: PDF text with numbers and symbols has fewer characters per token than prose, so this errs on the
    side of too many tokens and the parts stay inside the context"""
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def split_parts(text, context_tokens):
    """parts of whole paragraphs with at most a quarter of the context in tokens; a paragraph over the limit is cut at words"""
    limit = max(1, context_tokens // PART_SHARE_DIVISOR)
    parts, current = [], []
    for paragraph in (p for p in re.split(r"\n\s*\n", text) if p.strip()):
        pieces = [paragraph]
        if count_tokens(paragraph) > limit:
            pieces, line = [], ""
            for word in paragraph.split():
                if line and count_tokens(line + " " + word) > limit:
                    pieces.append(line)
                    line = word
                else:
                    line = (line + " " + word).strip()
            pieces.append(line)
        for piece in pieces:
            if current and count_tokens("\n\n".join(current + [piece])) > limit:
                parts.append("\n\n".join(current))
                current = []
            current.append(piece)
    if current:
        parts.append("\n\n".join(current))
    return parts


def _url():
    return os.environ.get("MIA_DOCLING_URL", DOCLING_URL).rstrip("/")


def docling_available(session=None, timeout=DOCLING_HEALTH_TIMEOUT):
    """True if the docling-serve instance answers its health endpoint; False when it is unreachable"""
    try:
        if session is None:
            import requests as session
        return session.get(_url() + "/health", timeout=timeout).status_code == 200
    except Exception:
        return False


def docling_markdown(path, timeout=READER_DOCLING_SECONDS_DEFAULT, session=None):
    """Markdown of a PDF from docling-serve, OCR off; raises on any failure so that read_pdf can fall back"""
    if session is None:
        import requests as session
    with open(path, "rb") as fp:
        answer = session.post(_url() + "/v1/convert/file", files={"files": (os.path.basename(path), fp, "application/pdf")},
                              data={"to_formats": "md", "do_ocr": "false"}, timeout=timeout)
    answer.raise_for_status()
    return answer.json()["document"]["md_content"]


def _pdftotext(path):
    return pdf_to_text(path)["text"]


def read_pdf(path, docling=None, pdftotext=None, timeout=None, clock=time.monotonic, config=None):
    """cut(text) plus {"text", "fallback"}; fallback is None when Docling read the file, else the reason pdftotext was used.
    The Docling limit is `timeout` if given, else the option reader_docling_seconds of the setup_cfg.json at `config` (a path), else the default (REQ-CTQ-055)"""
    if timeout is None:
        timeout = READER_DOCLING_SECONDS_DEFAULT if config is None else _config.load(config).get(READER_DOCLING_SECONDS_KEY, READER_DOCLING_SECONDS_DEFAULT)
    docling = docling or (lambda p: docling_markdown(p, timeout=timeout))
    started, fallback, text = clock(), None, None
    try:
        text = docling(path)
        if clock() - started > timeout:
            fallback, text = "Docling took longer than %g s" % timeout, None
    except Exception as error:
        fallback = "Docling not available: %s" % (str(error)[:100] or type(error).__name__)
    if text is None:
        text = (pdftotext or _pdftotext)(path)
    return dict(cut(text), text=text, fallback=fallback)


def read_paper(path, timeout=None):
    """the code node code.read_paper: read_pdf under a name the library knows; the limit comes from the same setup_cfg.json that the app started with"""
    return read_pdf(path, timeout=timeout, config=_config.default_path(os.path.dirname(os.path.abspath(__file__))))


FUNCTIONS = {"read_paper": read_paper}
