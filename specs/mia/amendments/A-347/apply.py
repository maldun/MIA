"""A-347 (G-V4.CTXQUALITY): the Docling reader in the goal's threat model. Dry run by default; `--do --approved-by "<your name>"` writes.
Each change replaces one exact text that must occur once; nothing is written unless every change applies."""
import argparse
import datetime
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
T = "specs/mia/goals/G-V4.CTXQUALITY/threat-model.md"

ENTRY = """### THR-022 – A hostile PDF attacks the document reader (slice S1a)
- Boundary: TB-reader
- Category: LLM05 Improper output handling and supply chain (a crafted PDF exploits the parser of a third-party image); denial of service
- Impact: a paper from an open-access link exploits Docling and runs code in its container, or makes it use up memory or processes of the shared host; the text it returns reaches the screening steps (THR-007)
- Mitigation: NFR-3, REQ-BE-065, as far as a container gives it: an internal network with no route out, shared with mia only, no capabilities, no-new-privileges, 8 GB memory, 512 processes, no published port, no volume, image pinned by digest (DEP-4); 120 s per document, then pdftotext in the wall (REQ-CTQ-044); checked by tests/test_compose_stack.py (test_the_pdf_reader_is_shut_in)
- Red-team cases: RT-010 (hostile paper or PDF, draft, to be labelled by a person); the container limits are checked deterministically
- Residual risk: the container is weaker than the sandbox of pdftotext (shared kernel; one long-running service, so a compromised reader sees later documents). The internal network works both ways: a compromised reader can call mia on port 8585, which has no login in the default configuration (accounts_enabled false) and itself reaches the internet. A Docling started by hand (MIA_DOCLING_URL, default localhost:5001) has none of these limits
- Status: Draft

"""


def changes():
    return [
        (T, "Slice S1 only. It adds one trust boundary: review outputs read by the judge.",
            "Slice S1 adds one trust boundary: review outputs read by the judge. Slice S1a adds one: PDFs read by Docling (TB-reader, THR-022, A-347)."),
        (T, "| TB-gold | GoldFindings |",
            "| TB-reader | PdfDocument (slice S1a) | web (open-access links of found works) | ReadStep: the Docling service, fallback pdftotext in the wall | no tools; the service has no route out; its text is data for the screening (THR-007) |\n| TB-gold | GoldFindings |"),
        (T, "## Out of scope\n", ENTRY + "## Out of scope\n"),
    ]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--do", action="store_true")
    a.add_argument("--approved-by")
    args = a.parse_args()
    name = (args.approved_by or "").strip()
    if args.do and (not name or name.upper() in ("YOUR NAME", "<NAME>", "<YOUR NAME>", "NAME")):
        sys.exit("--do needs --approved-by with your own name, not the placeholder")
    texts, problems = {}, []
    for path, old, new in changes():
        t = texts.setdefault(path, (ROOT / path).read_text(encoding="utf-8"))
        n = t.count(old)
        if n != 1 or "THR-022" in t and old.startswith("Slice S1 only"):
            problems.append("%s: found %d times or already installed: %r" % (path, n, old[:70]))
            continue
        texts[path] = t.replace(old, new)
    for p in problems:
        print("PROBLEM", p)
    if problems:
        sys.exit(1)
    if not args.do:
        print("ok, 3 changes to %s\ndry run: nothing written. Install: --do --approved-by \"<your name>\"" % T)
        return
    for path, t in texts.items():
        (ROOT / path).write_text(t, encoding="utf-8")
    log = ROOT / "specs/mia/amendments/A-347/installed.txt"
    log.write_text("A-347 installed %s, approved by %s\n" % (datetime.date.today().isoformat(), name), encoding="utf-8")
    print("written; commit with: git add %s specs/mia/amendments/A-347/installed.txt && git commit -m \"plan: amend A-347, the Docling reader in the threat model\"" % T)


if __name__ == "__main__":
    main()
