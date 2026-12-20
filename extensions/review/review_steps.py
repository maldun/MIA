"""The shared review steps (G-V4.CTXQUALITY S1a): the code is the top-level module review_steps_core.py, so the library code nodes and the core can name it
without importing from extensions/; this module keeps the place the review and the tests import it from."""
try:
    from ... import review_steps_core as _core
except ImportError:  # used as plain script / in tests
    import review_steps_core as _core

SELECT, MODES, BATCH, CITING_PAGE = _core.SELECT, _core.MODES, _core.BATCH, _core.CITING_PAGE
search_queries, SearchStep, SnowballStep, order, collect = _core.search_queries, _core.SearchStep, _core.SnowballStep, _core.order, _core.collect
