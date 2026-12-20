"""A Storage with MIA's tables for the unit tests: the Storage layer has no default agent tables (G-V4.KOKORO, D-973); this is the one place the unit tests get them
(the protected tests use tests/helpers/mia_agent.py, which this wraps)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers"))

from mia_agent import Storage      # noqa: E402,F401
