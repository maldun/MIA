"""
Unit tests of the shared reader (paper_reader.py, G-V4.CTXQUALITY slice S1a, REQ-CTQ-043 to 049): one test per rule, on fictional text, with stand-ins
for Docling, pdftotext, the clock and the HTTP session. No docling-serve is needed.
Run with: python tests/test_paper_reader.py
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(HERE, "helpers"))

from markers import mark                                       # noqa: E402
import paper_reader as R                                       # noqa: E402


def names(result):
    return [name for name, _ in result["sections"]]


class Answer:
    def __init__(self, status=200, body=None):
        self.status_code, self.body = status, body or {}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise OSError("HTTP %d" % self.status_code)

    def json(self):
        return self.body


class Session:
    """stand-in for requests: records the calls, answers as docling-serve would"""
    def __init__(self, health=200, convert=None, fail=False):
        self.calls, self.health, self.convert, self.fail = [], health, convert or Answer(200, {"document": {"md_content": "## I. INTRODUCTION\nText."}}), fail

    def get(self, url, **kw):
        self.calls.append(("get", url, kw))
        if self.fail:
            raise ConnectionError("refused")
        return Answer(self.health)

    def post(self, url, **kw):
        self.calls.append(("post", url, kw))
        if self.fail:
            raise ConnectionError("refused")
        return self.convert


class Headings(unittest.TestCase):
    @mark.req("REQ-CTQ-045")
    def test_small_caps_are_rejoined_but_two_letters_stay(self):
        """TC-CTQ-025 (small caps): a capital letter and the capital word after it become one word, two single letters stay.

        Example: "VII. C ONCLUSION" -> "VII. CONCLUSION"; "A B" stays.
        """
        # Given: a heading with split small caps and a sentence with two single letters
        text = "VII. C ONCLUSION\nWe tested A B variants."
        # When: the reader cuts it
        result = R.cut(text)
        # Then: the heading is joined and the sentence is untouched
        self.assertEqual(names(result), ["VII. CONCLUSION"])
        self.assertIn("A B variants", result["sections"][0][1])

    @mark.req("REQ-CTQ-046")
    def test_heading_forms(self):
        """TC-CTQ-025 (headings): numbered lines, capital lines and usual names are headings; sentences and Table or Fig lines are not.

        Example: "2.1 Study Design", "RESULTS", "Related Work" are headings; "We found it." and "Table 3" are not.
        """
        # Given: one line of each form, with a body line after each
        text = "\n".join(["Title of the paper", "", "1 Introduction", "Body one.", "2.1 Study Design", "Body two.", "RESULTS", "Body three.",
                          "Related Work", "Body four.", "We found it.", "Table 3", "Body five."])
        # When / Then
        result = R.cut(text)
        self.assertEqual(names(result), ["Start", "1 Introduction", "2.1 Study Design", "RESULTS", "Related Work"])
        self.assertIn("We found it.", result["sections"][-1][1])

    @mark.req("REQ-CTQ-046")
    def test_numbered_footnote_sentence_is_no_heading(self):
        """TC-CTQ-025 (headings): a numbered line that reads like a sentence is no heading.

        Example: "1 this work was funded by a grant" stays in the text.
        """
        # Given: a numbered footnote in lower case
        result = R.cut("I. INTRODUCTION\nText.\n1 this work was funded by a grant")
        # Then: only the real heading is found
        self.assertEqual(names(result), ["I. INTRODUCTION"])

    @mark.req("REQ-CTQ-046")
    def test_caption_line_after_table_title_is_no_heading(self):
        """TC-CTQ-025 (captions): the line after "TABLE II" or "Fig. 2" is a caption, even when it is written in capitals.

        Example: "TABLE II" followed by "COUNTS PER TEAM" gives no heading.
        """
        # Given: a table title and a caption in capitals
        result = R.cut("I. INTRODUCTION\nText.\nTABLE II\nCOUNTS PER TEAM\nMore text.")
        # Then: the caption stays in the text of the introduction
        self.assertEqual(names(result), ["I. INTRODUCTION"])
        self.assertIn("COUNTS PER TEAM", result["sections"][0][1])

    @mark.req("REQ-CTQ-046")
    def test_markdown_headings_of_docling(self):
        """TC-CTQ-025 (Docling): markdown headings and a heading written as a list item are headings.

        Example: "## 2 Methods" and "- 3 RESULTS" start sections.
        """
        # Given: Docling markdown
        text = "## 1 Introduction\nA.\n## 2 Methods\nB.\n- 3 RESULTS\nC."
        # When / Then
        self.assertEqual(names(R.cut(text)), ["1 Introduction", "2 Methods", "3 RESULTS"])


class BodyEnd(unittest.TestCase):
    @mark.req("REQ-CTQ-047")
    def test_body_ends_at_last_references(self):
        """TC-CTQ-025 (body end): the body ends at the References heading after the last main heading.

        Example: body_end "REFERENCES"; the reference list is not a section.
        """
        # Given: a paper with a reference list
        result = R.cut("I. INTRODUCTION\nA.\nV. CONCLUSION\nB.\nREFERENCES\n[1] X.")
        # Then
        self.assertEqual(result["body_end"], "REFERENCES")
        self.assertEqual(names(result), ["I. INTRODUCTION", "V. CONCLUSION"])

    @mark.req("REQ-CTQ-047")
    def test_early_references_line_does_not_end_the_body(self):
        """TC-CTQ-025 (STOP guard): a References line before a later main heading does not end the body.

        Example: "References 12 4" inside a table, then "VII. CONCLUSION": the conclusion stays.
        """
        # Given: an early References line
        result = R.cut("I. INTRODUCTION\nA.\nReferences 12 4\nB.\nVII. CONCLUSION\nC.\nBibliography\n[1] X.")
        # Then: the conclusion stays in the body, the end is the bibliography
        self.assertIn("VII. CONCLUSION", names(result))
        self.assertEqual(result["body_end"], "Bibliography")

    @mark.req("REQ-CTQ-047")
    def test_numbered_references_heading_ends_the_body(self):
        """TC-CTQ-025 (body end): a numbered References heading ends the body too.

        Example: "8. References" -> body_end "8. References".
        """
        result = R.cut("1. Introduction\nA.\n8. References\n[1] X.")
        self.assertEqual(result["body_end"], "8. References")


class Conclusion(unittest.TestCase):
    @mark.req("REQ-CTQ-048")
    def test_last_conclu_heading_wins(self):
        """TC-CTQ-025 (conclusion): the last heading with "conclu" is the conclusion.

        Example: "Conclusions" after "Concluding remarks" is chosen.
        """
        result = R.cut("1 Introduction\nA.\n5 Conclusions\nB.\n6 Concluding Remarks\nC.\n7 Conclusions and Outlook\nD.")
        self.assertEqual(result["conclusion"], "7 Conclusions and Outlook")

    @mark.req("REQ-CTQ-048")
    def test_summary_or_discussion_when_no_conclusion(self):
        """TC-CTQ-025 (conclusion): without a "conclu" heading the last summary or discussion heading is chosen.

        Example: "5 Discussion" is the conclusion of a paper that has none.
        """
        result = R.cut("1 Introduction\nA.\n5 Discussion\nB.\n6 Future Plans\nC.")
        self.assertEqual(result["conclusion"], "5 Discussion")

    @mark.req("REQ-CTQ-048")
    def test_last_part_when_nothing_matches(self):
        """TC-CTQ-025 (conclusion): without any such heading the last part of the body is the conclusion.

        Example: sections Introduction and Methods -> conclusion "2 Methods".
        """
        result = R.cut("1 Introduction\nA.\n2 Methods\nB.")
        self.assertEqual(result["conclusion"], "2 Methods")
        self.assertEqual(R.cut("")["conclusion"], None)


class Parts(unittest.TestCase):
    @mark.req("REQ-CTQ-049")
    def test_long_paragraph_is_cut_at_words(self):
        """TC-CTQ-025 (parts): a single paragraph longer than a quarter of the context is cut at words, not left too long.

        Example: one paragraph of 3000 words for 1000 tokens of context -> every part at most 250 tokens.
        """
        # Given: a paragraph far over the limit
        text = " ".join(["word"] * 3000)
        # When / Then
        parts = R.split_parts(text, 1000)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(R.count_tokens(p) <= 250 for p in parts))
        self.assertEqual(" ".join(parts).split(), text.split())

    @mark.req("REQ-CTQ-049")
    def test_short_text_is_one_part(self):
        """TC-CTQ-025 (parts): a text under the limit is one part; an empty text gives none.

        Example: "A.\\n\\nB." for 8192 tokens -> one part.
        """
        self.assertEqual(R.split_parts("A.\n\nB.", 8192), ["A.\n\nB."])
        self.assertEqual(R.split_parts("  \n\n ", 8192), [])


class Fallback(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.pdf = os.path.join(self.folder.name, "p.pdf")
        with open(self.pdf, "wb") as fp:
            fp.write(b"%PDF-1.4 fictional")

    def tearDown(self):
        self.folder.cleanup()

    @mark.req("REQ-CTQ-044")
    def test_reason_names_the_error_and_the_timeout(self):
        """TC-CTQ-026: the fallback record names "not available" with the error, or the timeout in seconds.

        Example: Docling raising "refused" -> "Docling not available: refused"; Docling 130 s with timeout 60 -> "Docling took longer than 60 s".
        """
        # Given: a stand-in clock and two failing Dockings
        now = [0.0]

        def refused(path):
            raise ConnectionError("refused")

        def slow(path):
            now[0] += 130
            return "x"
        # When / Then
        a = R.read_pdf(self.pdf, docling=refused, pdftotext=lambda p: "plain", clock=lambda: now[0])
        b = R.read_pdf(self.pdf, docling=slow, pdftotext=lambda p: "plain", timeout=60, clock=lambda: now[0])
        self.assertEqual(a["fallback"], "Docling not available: refused")
        self.assertEqual(b["fallback"], "Docling took longer than 60 s")
        self.assertEqual((a["text"], b["text"]), ("plain", "plain"))

    @mark.req("REQ-CTQ-055")
    def test_the_limit_without_option_is_120_and_an_explicit_timeout_wins_over_the_file(self):
        now = [0.0]

        def takes(seconds):
            def docling(path):
                now[0] += seconds
                return "## I. INTRODUCTION\nDocling."
            return docling
        with tempfile.TemporaryDirectory() as folder:
            cfg = os.path.join(folder, "setup_cfg.json")
            with open(cfg, "w", encoding="utf-8") as fp:
                fp.write("{}")
            # Given a file without the option: 119 s passes, 121 s falls back
            ok = R.read_pdf(self.pdf, docling=takes(119), pdftotext=lambda p: "plain", clock=lambda: now[0], config=cfg)
            late = R.read_pdf(self.pdf, docling=takes(121), pdftotext=lambda p: "plain", clock=lambda: now[0], config=cfg)
            self.assertEqual((ok["fallback"], late["fallback"]), (None, "Docling took longer than 120 s"))
            with open(cfg, "w", encoding="utf-8") as fp:
                fp.write('{"reader_docling_seconds": 30}')
            both = R.read_pdf(self.pdf, docling=takes(50), pdftotext=lambda p: "plain", timeout=60, clock=lambda: now[0], config=cfg)
            self.assertIsNone(both["fallback"])

    @mark.req("REQ-CTQ-043")
    def test_docling_text_is_cut(self):
        """TC-CTQ-026: Docling's text is cut with the same rules and no fallback is recorded.

        Example: "## I. INTRODUCTION" gives introduction "I. INTRODUCTION".
        """
        result = R.read_pdf(self.pdf, docling=lambda p: "## I. INTRODUCTION\nText.", pdftotext=lambda p: self.fail("no fallback"))
        self.assertIsNone(result["fallback"])
        self.assertEqual(result["introduction"], "I. INTRODUCTION")


class DoclingServe(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.pdf = os.path.join(self.folder.name, "p.pdf")
        with open(self.pdf, "wb") as fp:
            fp.write(b"%PDF-1.4 fictional")
        os.environ.pop("MIA_DOCLING_URL", None)

    def tearDown(self):
        os.environ.pop("MIA_DOCLING_URL", None)
        self.folder.cleanup()

    @mark.req("REQ-CTQ-043")
    def test_convert_call_asks_for_markdown_without_ocr(self):
        """TC-CTQ-024 (call): the file goes to /v1/convert/file as Markdown with OCR off, the timeout is passed on.

        Example: POST http://localhost:5001/v1/convert/file with do_ocr false returns the md_content.
        """
        # Given: a stand-in session
        session = Session()
        # When
        md = R.docling_markdown(self.pdf, timeout=77, session=session)
        # Then
        kind, url, kw = session.calls[0]
        self.assertEqual((kind, url), ("post", "http://localhost:5001/v1/convert/file"))
        self.assertEqual(kw["data"]["do_ocr"], "false")
        self.assertEqual(kw["data"]["to_formats"], "md")
        self.assertEqual(kw["timeout"], 77)
        self.assertIn("INTRODUCTION", md)

    @mark.req("REQ-CTQ-044")
    def test_url_from_environment_and_failure_raises(self):
        """TC-CTQ-026 (call): MIA_DOCLING_URL sets the address; an HTTP error raises so the reader falls back.

        Example: MIA_DOCLING_URL=http://docling:5001/ -> http://docling:5001/v1/convert/file; status 500 raises.
        """
        os.environ["MIA_DOCLING_URL"] = "http://docling:5001/"
        session = Session(convert=Answer(500))
        with self.assertRaises(OSError):
            R.docling_markdown(self.pdf, session=session)
        self.assertEqual(session.calls[0][1], "http://docling:5001/v1/convert/file")
        # And: read_pdf turns the error into a fallback
        result = R.read_pdf(self.pdf, docling=lambda p: R.docling_markdown(p, session=session), pdftotext=lambda p: "plain")
        self.assertIn("not available", result["fallback"])

    @mark.req("REQ-CTQ-044")
    def test_availability_follows_the_health_endpoint(self):
        """TC-CTQ-026 (health): available when /health answers 200, not when it answers otherwise or is unreachable.

        Example: 200 -> True; 503 -> False; connection refused -> False.
        """
        self.assertTrue(R.docling_available(session=Session(health=200)))
        self.assertFalse(R.docling_available(session=Session(health=503)))
        self.assertFalse(R.docling_available(session=Session(fail=True)))


if __name__ == "__main__":
    unittest.main()
