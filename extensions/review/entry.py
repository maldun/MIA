"""/review question [until DATE]: the literature review (review_chat.py). The skills run through the core, the questions to the user through the chat (ask), the figures to the status card
(monitor), the report as a record and as files (reports, files) and as the run report (run_report). The questions and a short result are spoken, never the whole report."""
import logging

from . import review_chat, review_entry
from .fulltext import FullTextSource

try:
    from ... import openalex_access, research_chat
except ImportError:  # used as plain script / in tests
    import openalex_access
    import research_chat

log = logging.getLogger("review")


def make(services):
    full_text = FullTextSource(services.web_get)                  # open access links only; a PDF only through the wall of pdf_text.py
    def run(text, on_delta, on_emotion, should_stop, ask=None, options=None, monitor=None, files=None, reports=None, run_report=None):
        openalex_key, why = openalex_access.read_key()      # when a review starts, not when the app does; the key goes into OpenAlex headers only (REQ-CTQ-050)
        if why:
            log.warning("review: %s", why)
        # REQ-WFM-226: the review's graph is seeded as a stored graph when a review run starts, not when the app starts: a start writes no graph
        # into the live store (the copy and its lag of REQ-API-062, 064 stay as they were; D-576)
        try:
            review_entry.ensure_review_graph(services.library.storage, graphs=services.library.graph_storage)
        except Exception as err:      # REQ-WFM-234: the review never reads that graph, so a store that is down or a refused seed must not stop it
            log.warning("review: the stored review graph was not seeded: %s", err)
        def run_skill(name, inputs):
            result = services.core.run(name, inputs, should_stop=should_stop, started_by="command")
            if result.status == "stopped":
                raise RuntimeError("the review was stopped")
            if result.status != "done":
                raise RuntimeError(research_chat.friendly_error(result.error))
            return result.answer
        return review_chat.run_review(text, run_skill, services.scholar, full_text, ask, on_event=services.pipeline_event, should_stop=should_stop, cfg=services.cfg,
                                      speak=services.speaker("review"), options=options, monitor=monitor, files=files, reports=reports, run_report=run_report, openalex_key=openalex_key)
    return run
