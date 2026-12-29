"""The named numbers of the search and reading steps (G-V4.CTXQUALITY S1b), in one place so a change shows in one diff.
Used by review_steps_core.py and paper_reader.py, which import them back under the same names."""

# search: OpenAlex page sizes per mode; title_and_abstract takes a larger page because it is the narrower query
MODES = (("default", 50), ("title_and_abstract", 200))

# snowball
BATCH = 100             # OpenAlex allows up to 100 values in one openalex_id filter
CITING_PAGE = 200       # one page of citing works per seed; the largest page OpenAlex gives

# order: a venue's 2-year mean citedness counts up to this value
VENUE_CAP = 10
QUERY_WEIGHT = 2        # a hit of a further query counts more than a link (1) ...
TITLE_WEIGHT = 5        # ... and the core term in the title more than a few hits (spikes/search_experiment6.py, D-1018)
LINK_WEIGHT = 1

# reading
READER_DOCLING_SECONDS_DEFAULT = 120   # seconds Docling may take per paper before pdftotext reads it; the option reader_docling_seconds of setup_cfg.json (REQ-CTQ-055)
READER_DOCLING_SECONDS_MIN = 10        # lowest sane value; the loader refuses less at start (REQ-CTQ-056)
DOCLING_HEALTH_TIMEOUT = 2   # seconds: a health check must not stall the step when docling-serve is down
CHARS_PER_TOKEN = 3          # PDF text with numbers and symbols has fewer characters per token than prose; errs on too many tokens
PART_SHARE_DIVISOR = 4       # a part holds at most a quarter of the context, the rest is left for prompt and answer
