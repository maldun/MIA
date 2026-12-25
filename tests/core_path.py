"""Where the core's files are: the installed package `mia_kokoro` (REPO T-23). A test that reads a file of the core takes the folder from here, never from
the checkout; a missing core is an error, so that no scan of it passes by finding nothing."""
import importlib.util
import os

_spec = importlib.util.find_spec("mia_kokoro")
if _spec is None or not _spec.origin:
    raise ImportError("the core mia_kokoro is not installed: pip install --require-hashes -r requirements.lock")
CORE = os.path.dirname(_spec.origin)
