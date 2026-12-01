"""Acceptance tests of the builder's reading, chunks and model steps (G-V4.BUILDER, A-292, protected after the plan gate):
TC-CGB-005 to TC-CGB-012, TC-CGB-052 and TC-CGB-053 (the warm-up, A-298) (the stage-0 twin of the equivalence TC-CGB-024: both paths on scripted replies).
The model is scripted (TR-BUILDER-003); the oracle is spike C at 3bebc69f (TR-BUILDER-002). Red until the module `context_builder` exists.
Run with: python tests/acceptance/test_builder_steps.py"""
import io
import unittest

from builder_common import RecordingModel, builder
from markers import mark
import builder_fixtures as fx
import pypdf

OPTIONS = {"num_ctx": 8192, "temperature": 0, "think": False}     # option 1's settings (REQ-CGB-012)


def simple_reply(messages):
    """a deterministic stand-in for any document: every sentence proposes its first word as an item, the first two capitalised words as a
    relation, and the sentence itself as a stated fact (enough to drive every branch of the checks on real text)"""
    o1, _, _ = fx.oracle()
    text = fx.chunk_of(messages)
    sentences = list(o1.split_sentences(text))
    if messages[-1]["content"].startswith(fx.ITEMS_PROMPT_START):
        ents, rels = [], []
        for s in sentences:
            words = s.split()
            if words:
                ents.append({"name": words[0].strip(".,;:()\"'"), "quote": s})
            caps = [w.strip(".,;:()\"'") for w in words if w[:1].isupper()]
            if len(caps) >= 2:
                rels.append({"source": caps[0], "relation": "is near", "target": caps[1], "quote": s})
        return {"entities": ents, "relations": rels}
    return {"definitions": [], "facts": [{"statement": s, "quote": s} for s in sentences[:5]]}


class Documents(unittest.TestCase):
    @mark.req("REQ-CGB-005")
    def test_text_and_markdown_are_read_as_they_are(self):
        """TC-CGB-005: the read step passes the text of each sample document unchanged.
        Example: read_document("Citation.txt", its bytes)["text"] == its bytes decoded as UTF-8."""
        cb = builder()
        # Given the 13 sample documents
        for name, text in fx.sample_documents().items():
            # When the read step reads it (as .txt, and the same bytes as .md)
            for n in (name, name[:-4] + ".md"):
                got = cb.read_document(n, text.encode("utf-8"))
                # Then the text is unchanged and the format named
                self.assertEqual((got["text"], got["format"]), (text, n.rsplit(".", 1)[1]))

    @mark.req("REQ-CGB-006")
    def test_the_text_of_a_pdf_page_by_page(self):
        """TC-CGB-006: F-6 (two pages) gives the page texts of pypdf 7.2.0 joined by one empty line.
        Example: "First page text.\\n\\nSecond page text."."""
        # Given F-6, two pages, and the text pypdf gives for it
        cb = builder()
        data = fx.pdf(fx.F6_PAGES)
        expected = "\n\n".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(data)).pages)
        self.assertEqual(expected, "First page text.\n\nSecond page text.")      # the fixture is what it says (P11)
        # When the read step reads F-6; Then the page texts joined by one empty line
        self.assertEqual(cb.read_document("F-6.pdf", data), {"text": expected, "format": "pdf"})

    @mark.req("REQ-CGB-007")
    def test_other_formats_are_refused(self):
        """TC-CGB-007: notes.docx is refused unknown_format with the accepted formats named.
        Example: read_document("notes.docx", ...) raises Refused("unknown_format", "accepted: .txt, .md, .pdf")."""
        # Given notes.docx
        cb = builder()
        # When it is read; Then it is refused unknown_format with the accepted formats
        with self.assertRaises(cb.Refused) as got:
            cb.read_document("notes.docx", b"PK\x03\x04 any bytes")
        self.assertEqual((got.exception.code, got.exception.detail), ("unknown_format", "accepted: .txt, .md, .pdf"))

    @mark.req("REQ-CGB-008")
    def test_no_text_and_not_utf8_are_refused(self):
        """TC-CGB-008: a scanned PDF (no text layer) and white space only give no_text; a Latin-1 'ä' gives not_utf8.
        Example: "\u00e4" in Latin-1 as latin.txt gives not_utf8."""
        # Given a scanned PDF, white space, an empty file, Latin-1 text and a malformed PDF
        cb = builder()
        # When each is read; Then each is refused with its code
        for name, data, code in (("scan.pdf", fx.SCANNED_PDF, "no_text"), ("blank.md", b" \n\t\n", "no_text"),
                                 ("empty.txt", b"", "no_text"), ("latin.txt", "ä".encode("latin-1"), "not_utf8"),
                                 ("broken.pdf", fx.MALFORMED_PDF, "no_text")):
            with self.subTest(name=name):
                with self.assertRaises(cb.Refused) as got:
                    cb.read_document(name, data)
                self.assertEqual(got.exception.code, code)


class Steps(unittest.TestCase):
    @mark.req("REQ-CGB-009")
    def test_chunks_are_option_1s(self):
        """TC-CGB-009: for each sample document and F-1 the chunks equal option1.chunk's, one for one.
        Example: chunk(F-1) gives the same 2 chunks as option1.chunk(F-1)."""
        # Given the oracle and the sample documents with F-1
        cb = builder()
        o1, _, _ = fx.oracle()
        # When the chunk step cuts each; Then the chunks are option 1's
        for name, text in list(fx.sample_documents().items()) + [("F-1", fx.f1_text())]:
            with self.subTest(name=name):
                self.assertEqual(cb.chunk(text), o1.chunk(text))
        # And F-1 needs two chunks
        self.assertEqual(len(cb.chunk(fx.f1_text())), 2)                       # F-1 needs two chunks by construction

    @mark.req("REQ-CGB-010", "REQ-CGB-012")
    def test_the_items_step_asks_as_option_1(self):
        """TC-CGB-010: one call per chunk with option 1's prompt and schema; num_ctx 8192, temperature 0, thinking off.
        Example: options == {"num_ctx": 8192, "temperature": 0, "think": False}, model "MP-light"."""
        # Given a recording model and the first chunk of F-1
        cb = builder()
        o1, _, _ = fx.oracle()
        model = RecordingModel(fx.f1_model)
        chunk = o1.chunk(fx.f1_text())[0]
        # When the items step asks for it
        cb.ask_items(chunk, model)
        # Then one call with option 1's prompt, schema, options and the light model
        self.assertEqual(len(model.calls), 1)
        call = model.calls[0]
        self.assertEqual(call["messages"], [{"role": "user", "content": o1.PROMPT.format(text=chunk)}])
        self.assertEqual((call["schema"], call["options"], call["model"]), (o1.SCHEMA, OPTIONS, "MP-light"))

    @mark.req("REQ-CGB-011", "REQ-CGB-012")
    def test_the_definitions_step_asks_as_option_df(self):
        """TC-CGB-011: as TC-CGB-010 with option_df's prompt and schema.
        Example: the one message is {"role": "user", "content": option_df.PROMPT.format(text=chunk)}."""
        # Given a recording model and the first chunk of F-1
        cb = builder()
        o1, odf, _ = fx.oracle()
        model = RecordingModel(fx.f1_model)
        chunk = o1.chunk(fx.f1_text())[0]
        # When the definitions step asks for it
        cb.ask_definitions(chunk, model)
        # Then the call holds option_df's prompt, schema and options
        call = model.calls[0]
        self.assertEqual(call["messages"], [{"role": "user", "content": odf.PROMPT.format(text=chunk)}])
        self.assertEqual((call["schema"], call["options"]), (odf.SCHEMA, OPTIONS))

    @mark.req("REQ-CGB-013", "REQ-CGB-003")
    def test_the_model_of_a_run(self):
        """TC-CGB-012: without a choice MP-light, with 'full' MP-full; the record names the pin and the document with its SHA-256.
        Example: model="full" calls gemma4:26b and the record names MP-full."""
        # Given F-1 and a recording model
        cb = builder()
        import hashlib
        data = fx.f1_text().encode()
        # When it is built without a choice and with full; Then each calls its pin and the record names it with the document
        for choice, pin in ((None, "MP-light"), ("full", "MP-full")):
            model = RecordingModel(fx.f1_model)
            r = cb.build("F-1.md", data, model) if choice is None else cb.build("F-1.md", data, model, model=choice)
            self.assertEqual({c["model"] for c in model.calls}, {pin})
            self.assertEqual(r["model"], pin)
            self.assertEqual(r["document"], {"name": "F-1.md", "sha256": hashlib.sha256(data).hexdigest(), "format": "md", "chars": len(fx.f1_text())})


class Equivalence(unittest.TestCase):
    @mark.req("REQ-CGB-028", "REQ-CGB-021")
    def test_the_list_before_the_merge_is_option_1s_on_scripted_replies(self):
        """TC-CGB-052 (stage-0 twin of TC-CGB-024): on F-1 and on the 13 sample documents with the same scripted replies, the accepted
        and the refused proposals of both kinds equal those of option1.build and option_df.build, in order.
        Example: F-1 gives 31 accepted items and relations, 2 refused, as the oracle."""
        # Given the oracle, F-1 with its scripted model and the sample documents with a deterministic reply
        cb = builder()
        o1, odf, _ = fx.oracle()
        for name, text, reply in [("F-1", fx.f1_text(), fx.f1_model)] + [(n, t, simple_reply) for n, t in fx.sample_documents().items()]:
            with self.subTest(name=name):
                # When the builder's checked list and the oracle run on the same replies
                got = cb.checked(text, RecordingModel(reply))
                want_items = o1.build(text, lambda c: reply([{"role": "user", "content": o1.PROMPT.format(text=c)}]))
                want_df = odf.build(text, lambda c: reply([{"role": "user", "content": odf.PROMPT.format(text=c)}]))
                # Then accepted and refused proposals of both kinds and the chunks are equal, in order
                self.assertEqual(got["items"]["accepted"], want_items["accepted"])
                self.assertEqual([r["item"] for r in got["items"]["refused"]], [r["item"] for r in want_items["refused"]])
                self.assertEqual(got["definitions"]["accepted"], want_df["accepted"])
                self.assertEqual([r["item"] for r in got["definitions"]["refused"]], [r["item"] for r in want_df["refused"]])
                self.assertEqual(got["chunks"], want_items["chunks"])


    @mark.req("REQ-CGB-028", "REQ-CGB-014")
    def test_a_quote_from_another_chunk_is_checked_against_the_whole_document(self):
        """TC-CGB-052 (edge, A-297): a fact in chunk 2's reply that quotes a sentence of chunk 1 is accepted, as option_df accepts it: the
        checks look at the whole document, not the chunk (spike C finding; the planted defect of TR-BUILDER-009).
        Example: chunk 2's reply adds {"statement": "A sentence of the first chunk.", "quote": <chunk 1's first sentence>}; it is accepted."""
        # Given F-1, its two chunks and a reply that quotes chunk 1's first sentence when asked about chunk 2
        cb = builder()
        o1, odf, _ = fx.oracle()
        text = fx.f1_text()
        first, second = o1.chunk(text)
        back = next(o1.split_sentences(first))

        def reply(messages):
            got = fx.f1_model(messages)
            if fx.chunk_of(messages) == second and "facts" in got:
                got = dict(got, facts=got["facts"] + [{"statement": "A sentence of the first chunk.", "quote": back}])
            return got
        # When the builder's checked list and option_df.build run on these replies
        got = cb.checked(text, RecordingModel(reply))
        want = odf.build(text, lambda c: reply([{"role": "user", "content": odf.PROMPT.format(text=c)}]))
        # Then the oracle accepts the fact (P11) and the builder's accepted definitions and facts equal the oracle's, in order
        self.assertIn(("A sentence of the first chunk.", back), [(p.get("statement"), p["quote"]) for p in want["accepted"]])
        self.assertEqual(got["definitions"]["accepted"], want["accepted"])


class WarmUp(unittest.TestCase):
    """TC-CGB-053 (REQ-CGB-044, A-298): the first request after a model load gives other wording than every later one (D-884); one fixed
    request before the first chunk puts every run into the repeatable state (D-885)."""

    @mark.req("REQ-CGB-044")
    def test_one_fixed_request_comes_before_the_first_chunk(self):
        """TC-CGB-053: a build sends exactly one warm-up request, first, with the definitions prompt and schema, the sentence
        "A sample is a set of documents that the owner marks." and the settings of REQ-CGB-012; every later call is a chunk.
        Example: calls[0] has option_df's prompt on that sentence, calls[1] the items prompt on F-1's first chunk."""
        # Given a recording model and F-1; When it is built
        _, odf, _ = fx.oracle()
        model = RecordingModel(fx.f1_model)
        builder().build("F-1.md", fx.f1_text().encode(), model, settings={"measured": fx.BOTH_MEASURED})
        # Then the first call is the warm-up, and no other call is
        first = model.calls[0]
        self.assertEqual(first["messages"], [{"role": "user", "content": odf.PROMPT.format(text=fx.WARMUP_TEXT)}])
        self.assertEqual((first["schema"], first["options"], first["model"]), (odf.SCHEMA, OPTIONS, "MP-light"))
        self.assertEqual([fx.is_warmup(c["messages"]) for c in model.calls].count(True), 1)

    @mark.req("REQ-CGB-044")
    def test_the_warm_up_runs_on_the_pin_of_the_run_and_a_failure_does_not_stop_it(self):
        """TC-CGB-053 (edge): with the full model the warm-up asks MP-full; when it raises, the run goes on and gives the same proposals.
        Example: a model that raises on the warm-up gives the record it gives without the raise."""
        cb = builder()
        data = fx.f1_text().encode()
        # Given a model that raises on the warm-up request only
        def broken(messages):
            if fx.is_warmup(messages):
                raise RuntimeError("model not ready")
            return fx.f1_model(messages)
        plain = cb.build("F-1.md", data, RecordingModel(fx.f1_model), settings={"measured": fx.BOTH_MEASURED})
        full = RecordingModel(fx.f1_model)
        # When F-1 is built on the full model, and on the broken one
        cb.build("F-1.md", data, full, model="full")
        failing = cb.build("F-1.md", data, RecordingModel(broken), settings={"measured": fx.BOTH_MEASURED})
        # Then the warm-up asked MP-full, and the broken warm-up changed nothing in the record
        self.assertEqual(full.calls[0]["model"], "MP-full")
        self.assertEqual(failing, plain)


if __name__ == "__main__":
    unittest.main()
