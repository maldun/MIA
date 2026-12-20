"""Spike (b) of G-V4.CTXQUALITY: which local reader gives clean text of the DevOps sources?

Throwaway code (plan-phase spike). Readers: pypdf (today's reading, R-1), GROBID (TEI, body without
bibliography) and Docling (Markdown, references section dropped by its heading). The gold review
amaro-2025 is never read here (D-1002 (2)).

  <python with pypdf>  reader_spike.py pypdf   SRC_DIR OUT_DIR
  <any python>         reader_spike.py grobid  SRC_DIR OUT_DIR [URL]
  <docling venv>       reader_spike.py docling SRC_DIR OUT_DIR
  <any python>         reader_spike.py metrics OUT_DIR
"""
import json
import re
import sys
import time
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

GOLD = "amaro-2025"
TEI = "{http://www.tei-c.org/ns/1.0}"


def sources(src_dir):
    return sorted(p for p in Path(src_dir).glob("*.pdf") if not p.name.startswith(GOLD))


def save(out_dir, reader, pdf, text, secs, extra=None):
    d = Path(out_dir) / reader
    d.mkdir(parents=True, exist_ok=True)
    (d / (pdf.stem + ".txt")).write_text(text)
    meta = {"secs": round(secs, 1), **(extra or {})}
    (d / (pdf.stem + ".json")).write_text(json.dumps(meta))
    print(reader, pdf.stem, meta, flush=True)


def read_pypdf(src_dir, out_dir):
    from pypdf import PdfReader
    for pdf in sources(src_dir):
        t0 = time.monotonic()
        text = "\n\n".join(page.extract_text() or "" for page in PdfReader(pdf).pages)
        save(out_dir, "pypdf", pdf, text, time.monotonic() - t0)


def multipart(field, path):
    boundary = uuid.uuid4().hex
    head = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{path.name}\"\r\n"
            "Content-Type: application/pdf\r\n\r\n").encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    return head + path.read_bytes() + tail, f"multipart/form-data; boundary={boundary}"


def tei_text(elem):
    return " ".join("".join(elem.itertext()).split())


def read_grobid(src_dir, out_dir, url="http://localhost:8070"):
    for pdf in sources(src_dir):
        data, ctype = multipart("input", pdf)
        req = urllib.request.Request(url + "/api/processFulltextDocument", data, {"Content-Type": ctype})
        t0 = time.monotonic()
        with urllib.request.urlopen(req, timeout=900) as r:
            tei = r.read()
        secs = time.monotonic() - t0
        (Path(out_dir) / "grobid").mkdir(parents=True, exist_ok=True)
        (Path(out_dir) / "grobid" / (pdf.stem + ".tei.xml")).write_bytes(tei)
        root = ET.fromstring(tei)
        body = root.find(f".//{TEI}text/{TEI}body")
        parts = []
        for div in body.iter(f"{TEI}div"):
            head = div.find(f"{TEI}head")
            if head is not None:
                parts.append("## " + tei_text(head))
            parts += [tei_text(p) for p in div.findall(f"{TEI}p")]
        tables = len(root.findall(f".//{TEI}figure[@type='table']"))
        refs = len(root.findall(f".//{TEI}listBibl/{TEI}biblStruct"))
        save(out_dir, "grobid", pdf, "\n\n".join(parts), secs, {"tables": tables, "bib_entries_split_off": refs})


REF_HEAD = re.compile(r"^#+\s*(\d+\.?\s*)?(references|bibliography|literature cited|works cited)\s*$", re.I | re.M)


def read_docling(src_dir, out_dir):
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    # OCR off: all sources have a text layer, and EasyOCR's checkpoint does not load under
    # torch >= 2.6 with weights_only=True (first run 2026-12-20 lost DORA to it).
    opts = PdfPipelineOptions(do_ocr=False)
    conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})
    for pdf in sources(src_dir):
        t0 = time.monotonic()
        doc = conv.convert(str(pdf)).document
        md = doc.export_to_markdown()
        secs = time.monotonic() - t0
        m = REF_HEAD.search(md)
        body = md[:m.start()] if m else md
        save(out_dir, "docling", pdf, body, secs,
             {"tables": len(doc.tables), "refs_heading_found": bool(m), "chars_after_refs": len(md) - len(body)})


# --- metrics: the problems R-4 found, counted the same way for every reader ---
CITATION = re.compile(r"(doi\.org|doi:|\bet al\.,?\s*\(?\d{4}|\[\d+\]\s+[A-Z][a-z]+,|\bIn Proceedings\b|\bpp\.\s*\d+)", re.I)
HYPHEN_BREAK = re.compile(r"\b[a-z]{2,}-\s*\n\s*[a-z]{2,}\b")
HYPHEN_SPACE = re.compile(r"\b[a-z]{2,}- [a-z]{2,}\b")


def metrics(out_dir):
    rows = []
    for reader_dir in sorted(p for p in Path(out_dir).iterdir() if p.is_dir()):
        for txt in sorted(reader_dir.glob("*.txt")):
            text = txt.read_text()
            lines = [l.strip() for l in text.splitlines() if l.strip()]
            short = Counter(l for l in lines if len(l) < 80)
            meta = json.loads(txt.with_suffix(".json").read_text())
            rows.append({
                "reader": reader_dir.name, "doc": txt.stem, "chars": len(text),
                # reference entries left in the body text
                "citation_lines": sum(bool(CITATION.search(l)) for l in lines),
                # running headers and footers: short lines repeated on three or more pages
                "repeated_short_lines": sum(c for l, c in short.items() if c >= 3 and not l.startswith("|")),
                # words broken at a line end, or left as "deploy- ment"
                "broken_words": len(HYPHEN_BREAK.findall(text)) + len(HYPHEN_SPACE.findall(text)),
                **meta,
            })
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"pypdf": read_pypdf, "grobid": read_grobid, "docling": read_docling, "metrics": metrics}[cmd](*args)
