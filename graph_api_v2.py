"""graph_api_v2 moved into the package, mia_kokoro.web.graph_api_v2 (G-V4.KOKORO.FOLDER T-17): the routes of IF-104 v2 and IF-106.
This file stays so that the old name keeps working (`import graph_api_v2`, `from . import graph_api_v2` in the package MIA, a loader that reads this path): it is the very
same module object as mia_kokoro.web.graph_api_v2, with MIA's `create_app` (mia_graph_web) under the old name."""
import importlib
import os
import sys

_folder = os.path.dirname(os.path.abspath(__file__))
if not __package__ and _folder not in sys.path:
    sys.path.append(_folder)      # last: the package is found also where only this file was loaded, by its path (the loaders of the contract suites)

_module = importlib.import_module("mia_kokoro.web.graph_api_v2")
# the core module is one for both names (it is installed): the flat name's create_app stays, so that a patch through the flat modules reaches it
if not __package__ or not hasattr(_module, "create_app"):
    _module.create_app = importlib.import_module(".mia_graph_web" if __package__ else "mia_graph_web", __package__ or None).create_app
# a loader that executes this file under another name (spec_from_file_location) gets the attributes too
globals().update({k: v for k, v in vars(_module).items() if k not in ("__name__", "__file__", "__spec__", "__loader__", "__package__", "__builtins__")})
sys.modules[__name__] = _module
