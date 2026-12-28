"""
Acceptance tests of the shared reader of G-V4.CTXQUALITY slice S1a (A-342, D-1016, D-1017): TC-CTQ-024 to TC-CTQ-026 (REQ-CTQ-043 to REQ-CTQ-049).

TC-CTQ-024 reads the owner's 20 sample PDFs against `reader/expected.json`, which the owner checked (SHA-256 5b4d40f2…a5b5, w20 the outlier);
they are private under ~/.local/state/mia-live/ctxquality/reader/ and the check skips with the reason when they or Docling are missing, never
passes (TR-CTQ-016). TC-CTQ-025 and TC-CTQ-026 use fictional texts and stand-ins for Docling and pdftotext with a fake clock. Red until
paper_reader.py is built.

Interface fixed by these tests (the implementer may add, not change):
  paper_reader.cut(text) -> {"sections": [(heading, text)], "introduction": heading or None, "conclusion": heading or None, "body_end": heading or None}
  paper_reader.read_pdf(path, docling=None, pdftotext=None, timeout=120, clock=time.monotonic) -> cut(...) plus {"text", "fallback": None or reason}
      docling and pdftotext: callables path -> text; None means the real ones
  paper_reader.docling_available() -> bool
  paper_reader.split_parts(text, context_tokens) -> [part]      paper_reader.count_tokens(text) -> int

Run with: python tests/acceptance/test_read_step.py
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE
while not os.path.exists(os.path.join(REPO, "storage.py")):
    REPO = os.path.dirname(REPO)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                                       # noqa: E402
import paper_reader                                            # noqa: E402

SAMPLE = os.path.expanduser("~/.local/state/mia-live/ctxquality/reader")
EXPECTED_SHA = "5b4d40f2578352c077dd6510e3d996e196b9ab747dce70bdf2860bc2dc51a5b5"
CITATION = re.compile(r"\[\d+(?:\s*[,–-]\s*\d+)*\]")


def norm(text):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", (text or "").lower()).split())


def section(result, heading):
    return next((text for name, text in result["sections"] if name == heading), "")


class OwnerCheckedSample(unittest.TestCase):
    @mark.req("REQ-CTQ-043", "REQ-CTQ-045", "REQ-CTQ-046", "REQ-CTQ-047", "REQ-CTQ-048")
    def test_introductions_and_conclusions_of_the_sample(self):
        """TC-CTQ-024: on the owner-checked sample, 19 of 19 introductions and 19 of 19 conclusions start where expected.json says.

        Example: w09's body keeps "VII. CONCLUSION" (the early "References" line inside a table does not end it).
        """
        # Given: the private sample and the owner-checked expected values (skip with the reason when absent)
        path = os.path.join(SAMPLE, "expected.json")
        if not os.path.exists(path) or not paper_reader.docling_available():
            self.skipTest("private sample under %s or Docling missing: not run (TR-CTQ-016)" % SAMPLE)
        with open(path, "rb") as fp:
            raw = fp.read()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), EXPECTED_SHA, "expected.json is not the owner-checked file")
        expected = {k: v for k, v in json.loads(raw).items() if k != "w20"}          # w20: the owner's outlier
        intro_ok = conclusion_ok = 0
        for wid, exp in sorted(expected.items()):
            # When: the reader reads the PDF
            result = paper_reader.read_pdf(os.path.join(SAMPLE, "pdfs", wid + ".pdf"))
            intro = section(result, result["introduction"])
            conclusion = section(result, result["conclusion"])
            # Then: introduction and conclusion start where the owner's check says
            intro_ok += norm(exp["intro_starts"])[:40] in norm(intro)[:400]
            conclusion_ok += norm(exp["conclusion_starts"])[:40] in norm(conclusion)[:400]
            # And: no conclusion holds a reference list
            self.assertLessEqual(len(CITATION.findall(conclusion)), 2, wid)
            # And: w09 keeps its conclusion in the body
            if wid == "w09":
                self.assertTrue(any("CONCLUSION" in name.upper() for name, _ in result["sections"]), "w09 lost VII. CONCLUSION")
        self.assertEqual((intro_ok, conclusion_ok), (19, 19))


class RulesOnFictionalText(unittest.TestCase):
    TEXT = "\n".join([
        "A study of release work", "",
        "I. I NTRODUCTION", "Teams release software often. A B testing is one of the methods.", "",
        "TABLE II", "Counts per team", "References 12 4", "",
        "Fig. 3. Results of the survey.", "",
        "IV. RESULTS", "The teams released weekly.", "",
        "V. C ONCLUSION", "Weekly releases were common.", "",
        "R EFERENCES", "[1] A. Author, A paper, 2020."])

    @mark.req("REQ-CTQ-045", "REQ-CTQ-046", "REQ-CTQ-047")
    def test_headings_small_caps_captions_and_body_end(self):
        """TC-CTQ-025 (rules): small caps are rejoined, captions are no headings, the body ends at the last References.

        Example: "V. C ONCLUSION" -> "V. CONCLUSION"; "TABLE II" and "Fig. 3. …" are not headings; body_end "REFERENCES".
        """
        # Given: the fictional text with split small caps, a table, a caption and an early "References" inside the table
        # When: the reader cuts it
        result = paper_reader.cut(self.TEXT)
        headings = [name for name, _ in result["sections"]]
        # Then: the real headings are found, rejoined
        for name in ("I. INTRODUCTION", "IV. RESULTS", "V. CONCLUSION"):
            self.assertIn(name, headings)
        # And: the table title and the figure caption are not headings
        self.assertFalse([h for h in headings if h.startswith("TABLE") or h.startswith("Fig")])
        # And: the body ends at the last REFERENCES, so results and conclusion stay in it
        self.assertEqual(result["body_end"], "REFERENCES")
        self.assertEqual(result["conclusion"], "V. CONCLUSION")
        self.assertEqual(result["introduction"], "I. INTRODUCTION")
        # And: two single letters in a sentence stay apart
        self.assertIn("A B testing", section(result, "I. INTRODUCTION"))

    @mark.req("REQ-CTQ-049")
    def test_text_without_headings_split_at_paragraph_ends(self):
        """TC-CTQ-025 (parts): a text without headings is split at paragraph ends into parts of at most a quarter of the context.

        Example: 10000 tokens of paragraphs for a model with 8192 tokens -> parts of at most 2048 tokens, each a run of whole paragraphs.
        """
        # Given: paragraphs without any heading, about 10000 tokens in all
        paragraphs = ["paragraph %d says that teams release software with care and measure what happens after each release." % i
                      for i in range(1, 2000)]
        text = "\n\n".join(paragraphs)
        while paper_reader.count_tokens(text) > 10000:
            paragraphs.pop()
            text = "\n\n".join(paragraphs)
        # When: the reader splits it for a model with 8192 tokens
        parts = paper_reader.split_parts(text, 8192)
        # Then: no part is over 2048 tokens and there is more than one part
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(paper_reader.count_tokens(p) <= 2048 for p in parts))
        # And: every part is whole paragraphs, in order, nothing lost
        self.assertEqual([p for part in parts for p in part.split("\n\n") if p.strip()], paragraphs)


class ReaderFallback(unittest.TestCase):
    @mark.req("REQ-CTQ-044")
    def test_pdftotext_when_docling_is_missing_or_slow(self):
        """TC-CTQ-026: when Docling is not available or takes longer than 120 s, the reader uses pdftotext and the record names why.

        Example: Docling missing -> fallback "not available"; Docling 121 s -> fallback "120 s"; Docling 5 s -> no fallback.
        """
        with tempfile.TemporaryDirectory() as folder:
            pdf = os.path.join(folder, "two-pages.pdf")
            with open(pdf, "wb") as fp:
                fp.write(b"%PDF-1.4 fictional two pages")
            now = [0.0]
            clock = lambda: now[0]                                                         # noqa: E731
            used = []

            def pdftotext(path):
                used.append("pdftotext")
                return "Fallback text\n\nI. INTRODUCTION\nText.\n\nII. CONCLUSION\nDone."

            def missing(path):
                raise OSError("docling is not available")

            def slow(path):
                now[0] += 121
                return "## I. INTRODUCTION\nDocling text."

            def quick(path):
                now[0] += 5
                return "## I. INTRODUCTION\nDocling text."

            # Given / When: (a) Docling missing
            a = paper_reader.read_pdf(pdf, docling=missing, pdftotext=pdftotext, timeout=120, clock=clock)
            # Then: pdftotext's text, and the record names the fallback and why
            self.assertIn("Fallback text", a["text"])
            self.assertIn("not available", a["fallback"])
            # (b) Docling slower than 120 s
            b = paper_reader.read_pdf(pdf, docling=slow, pdftotext=pdftotext, timeout=120, clock=clock)
            self.assertIn("Fallback text", b["text"])
            self.assertIn("120", b["fallback"])
            # And: (c) Docling in 5 s: its text, no fallback
            c = paper_reader.read_pdf(pdf, docling=quick, pdftotext=pdftotext, timeout=120, clock=clock)
            self.assertIn("Docling text", c["text"])
            self.assertIsNone(c["fallback"])
            self.assertEqual(used, ["pdftotext", "pdftotext"])


if __name__ == "__main__":
    unittest.main()
