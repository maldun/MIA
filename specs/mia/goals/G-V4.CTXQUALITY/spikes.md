# Spikes, G-V4.CTXQUALITY (Plan, 2026-12-19..20)

Throwaway code in `spikes/` (`judge_spike.py`, `reader_spike.py`). Outputs stay private under `/home/maldun/.local/state/mia-live/` (they hold passages). The sample of 60 items and its ratings are spike material, seen while designing: they are **not** eval cases and do not judge the final measure. The gold review (amaro-2025) was never read by a spike.

## (a) Judge model (D-1003, D-1004)

**Question.** Which local model judges a context item the way the owner does (five letters F/S/O/V/?, the owner's bar from the TLS quality notion)?

**Setup.** `sample60.json`, owner ratings `sample60-rating.org` (56 rated, 4 "?"; read only by `report`). Temperature 0, seeds 11/12/13, `num_ctx` 8192, JSON schema output, think off (gpt-oss: think low). Pins by digest: gemma4:12b-it-qat `38044be4f923e5a5…`, gemma4:26b `001e5dafc3c77684…`, gpt-oss:20b `f38aa0c53da5f8c4…`. 540 calls, 0 invalid. Report: `/home/maldun/.local/state/mia-live/slice1/spike-a/report-2026-12-20.json`.

| Model | F/not-F agree | kappa | stricter | more lenient | exact 5-class | flips | median / p90 s |
|---|---|---|---|---|---|---|---|
| gemma4:12b-it-qat | 43/56 | 0.55 | 12 | 1 | 36 | 0 | 1.0 / 1.1 |
| gemma4:26b | 36/56 | 0.37 | 20 | 0 | 30 | 0 | 8.2 / 24.6 |
| **gpt-oss:20b** | **50/56** | **0.76** | 3 | 3 | **46** | 0 | 1.1 / 1.4 |

- gpt-oss:20b: stricter on items 24, 31, 54 (all three also stricter with 12b); more lenient on 1, 35, 42. The owner's "?" items: 33→O, 44→F, 45→O, 60→F.
- gemma4:26b is the worst and the slowest: it spills about 20 % to the CPU on the 16 GB card and is stricter on 20 items.
- The repeats add nothing at temperature 0: all three seeds gave the same answer on every item for every model. That is recorded as a finding (determinism), not as a measure of spread.
- Second look (D-1004): the owner checks gpt-oss's 6 disagreements (stricter 24, 31, 54; more lenient 1, 35, 42) and may correct their rating or accept the judge's.

**Results.**
- **ASM-CTQ-001:** gpt-oss:20b (digest `f38aa0c53da5f8c4…`, think low, temperature 0) judges context items close to the owner (kappa 0.76 F/not-F on the design sample). This is a proposal for the HLS judge pin; it holds only once confirmed on the people-labelled eval suite, never on this sample.
- **ASM-CTQ-002:** At temperature 0 the judge is deterministic on this host (0 flips over 3 seeds, 3 models, 180 calls each). Statistical repeats therefore need a source of spread other than the seed (other items, or temperature > 0). **Open for the owner:** is a round at temperature > 0 wanted, or does the eval spec count items rather than repeats?

## (b) Document reader (D-1002)

**Question.** Does a structure-aware reader remove what R-4 found in pypdf's text (citations in the body, running heads, broken words, lost tables) without losing body text?

**Setup.** Four DevOps sources (`/home/maldun/Documents/mia-reviews/devops-sources-2026-12-19`), each read by pypdf (today), GROBID 0.8.2 (podman, CPU) and Docling (throwaway venv `docling-spike`, CPU torch). Metrics from `reader_spike.py metrics`: citation lines in the text, repeated short lines (running heads), broken words. Body loss: pypdf sentences of at least 12 words that do not look like references, searched as 5-word windows in each reader's text. A miss is an upper bound, because pypdf sometimes glues words together.

| Document | pypdf cit/rep/broken | GROBID cit/rep/broken, tables | Docling cit/rep/broken, tables | Body sentences lost GROBID / Docling |
|---|---|---|---|---|
| amaro metrics KPIs MLR | 82 / 77 / 163 | 1 / 0 / 0, 4 | 3 / 12 / 0, 5 | 59 / 27 (of 422) |
| arxiv-1909.05409 | 14 / 28 / 43 | 0 / 0 / 0, 3 | 11 / 8 / 0, 4 | 55 / 10 (of 397) |
| arxiv-2211.04101 | 21 / 0 / 82 | 0 / 0 / 0, 1 | 0 / 3 / 0, 1 | 22 / 12 (of 127) |
| DORA 2024 | 4 / 565 / 25 | 0 / 69 / 1, 0 | 4 / 196* / 2, 16 | 73 / 11 (of 729) |

\* 180 of the 196 lines are `<!-- image -->` placeholders; strip them, and the rest are figure legends ("Error bar = 89% uncertainty interval").

Time per document: pypdf 0.5–14 s, GROBID 2–26 s, Docling 13–107 s (CPU; DORA is the slowest).

- **GROBID loses body text.** In arxiv-1909.05409 it drops the whole body of page 2 (the paper's three perspectives and its contribution statement), and this text is missing from its TEI output too. DORA loses sentences such as "continue experimenting…" and "desired state". Even in the TEI, 1–7 % of body sentences are missing. It finds no tables in DORA, and its 69 repeated lines there are chapter running heads turned into headings plus chart axis labels. Its strength is that it splits the bibliography off cleanly (38–219 entries).
- **Docling keeps the body.** Almost every sentence Docling misses is also missed by GROBID (match artifacts from pypdf's glued words). It keeps the page-2 passages, finds 16 tables in DORA, and removes running heads and broken words. Citations are cut at the references heading, which DORA does not have (4 citation lines remain there).
- **Docling's OCR fails.** The first run had OCR on: EasyOCR's checkpoint does not load under torch ≥ 2.6 (`weights_only=True`), and DORA came out as 714 characters. Loading it with `weights_only=False` was not done, because that would run arbitrary pickled code. The figures above come from the second run, with OCR off (`PdfPipelineOptions(do_ocr=False)`); the failed output is kept in `spike-b/docling-ocr-failed/`.

**Results.**
- **ASM-CTQ-003:** Docling with OCR off reads text-layer PDFs without measurable body loss, keeps tables, and removes running heads and hyphen breaks. GROBID silently drops whole passages, so it is not used as the only reader. Docling is proposed as the HLS reader; it is a new dependency (torch CPU, model weights) that the owner approves in the HLS.
- **ASM-CTQ-004:** The review sources are PDFs with a text layer; scanned PDFs are out of scope until an OCR path loads safely (Docling's EasyOCR does not, under torch ≥ 2.6). A scanned source must fail visibly, not come out nearly empty as DORA did.

## Owner decisions (2026-12-20)
- **D-1007:** The judge pin is gpt-oss:20b (ASM-CTQ-001).
- **D-1008:** The eval statistics count items: one call per item at temperature 0. Repeats only check determinism (ASM-CTQ-002).
- **D-1009:** Docling without OCR is approved as a new dependency and runs in its own podman container on a local port, outside MIA's requirements (ASM-CTQ-003).
- **D-1015:** the comparison's review runs (both conditions alike) use abstract limit 800, full-text limit 100 and a time cap of 2 hours, so the counts, not the clock, end a run (owner 2026-12-20: a bigger budget, the same in both conditions; numbers from the Q4 measurement: 277 works screened in 22.5 minutes, 23 full texts read, ended normally; Q1 to Q3 hold 647 to 765 works). Live reviews in the app keep today's settings (400 abstracts, 100 full texts, 30 minutes). A comparison of Q1 to Q4 takes about 7 hours.
- **D-1016:** Docling without OCR (D-1009) is the PDF reader of the review's full texts as well as of the builder: one reader for both (S2). The cutter rules of reader B run on top of it (small caps rejoined, numbered and all-caps headings, captions skipped, the body ends at References, Acknowledgements, Appendix or biographies, the conclusion chosen by name); pdftotext in the wall with the same rules is the fallback when Docling is not available or a paper takes too long (owner 2026-12-20; evidence: workflow-review.md section 9, 9 of 9 papers against 0 of 9 today). The S2 requirements carry it (FR-128 clean text extended to the review's full texts).

## Open for the HLS
1. The owner's second look at the 6 judge disagreements (stricter 24, 31, 54; more lenient 1, 35, 42).
2. The Docling container: image, pinned weights, and a time budget of about 2 minutes per long document, in the background (D-1002).
- **D-1017 (owner, 2026-12-20):** the findings of the search experiments (workflow-review section 10) and the reader comparison (D-1016) go into **shared steps** that both the review workflow and the CTXQUALITY workflows use, not into two copies ("workflows rely on steps; re-use the improved steps in both"). They are built **before** the S1 baseline comparison, so the comparison runs on the improved review (today's search reaches about 9 % of amaro's studies, the comparison would mostly end "not decided").
- **D-1018 (owner, 2026-12-20):** "we should be more lenient with changes to the old review skill: as long as it improves it, it shouldn't really need an amendment." The review skill's own requirements (REQ-WFM-018 and the review steps of N-2.3, the shared steps REQ-CTQ-034 to 053) count as **open** in the sense of the binding model (M52): a change that improves the review is a line in the change log of the requirements file, not an amendment. "Improves" is shown by the measure (HR-030) and the review's existing tests staying green. Still needing the owner: changes of protected material (eval suites, baselines, labels, protected tests, decomposition.yaml), model pins, new tools, permissions or services, and anything that makes the measure worse.
