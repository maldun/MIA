"""The shared reader of G-V4.CTXQUALITY slice S1a (D-1016, REQ-CTQ-043 to 049): Docling, pdftotext fallback, cutter rules, parts for texts
without headings. Stub of the plan's red phase: the interface the acceptance tests fix, no behaviour yet."""
import time


def cut(text):
    return {"sections": [], "introduction": None, "conclusion": None, "body_end": None}


def read_pdf(path, docling=None, pdftotext=None, timeout=120, clock=time.monotonic):
    return dict(cut(""), text="", fallback=None)


def docling_available():
    return False


def count_tokens(text):
    return len(text.split())


def split_parts(text, context_tokens):
    return [text]
