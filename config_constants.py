"""The names and lowest values of the options that config.py checks. It imports nothing: deploy/up.sh loads config.py with the Python of the host,
which has neither the core (mia_kokoro) nor any other package of MIA."""
READER_DOCLING_SECONDS_KEY = "reader_docling_seconds"   # the time Docling may take per paper before the reader falls back (default: review_constants.py)
READER_DOCLING_SECONDS_MIN = 10        # lowest sane value; the loader refuses less at start (REQ-CTQ-056)
CHAR_LIMIT_CTX_NAME_KEY = "char_limit_ctx_name"   # the characters after which the graph page shortens a label (IF-104 v4 route 1 `limits.label_chars`, REQ-API-111)
GRAPH_ID_MAX_CHARS_KEY = "graph_id_max_chars"     # the most characters of the ID of a created graph (IF-104 v4 route 15, REQ-API-107, 111)
GRAPH_LIMIT_MIN = 10                              # lowest sane value of the two options above; the loader refuses less at start (REQ-API-111)
# the files store names the record of changes quote("<ID>/<version>") + ".json", at most 255 bytes: 3 for each ":" of the ID, 3 for "/", 7 digits (A-412)
GRAPH_ID_LIMIT_MAX = 80
