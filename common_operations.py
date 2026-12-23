"""common_operations moved into the package mia_kokoro (G-V4.KOKORO.FOLDER T-19): the common operations of the shipped library nodes.
This file stays so that the old name keeps working (`import common_operations`, `from . import common_operations` in the package MIA, a loader that reads this path): it is the very
same module object as mia_kokoro.common_operations. It imports by name, so that nothing here is a dependency of the module (REQ-RUN-047)."""
import importlib
import os
import sys

_folder = os.path.dirname(os.path.abspath(__file__))
if not __package__ and _folder not in sys.path:
    sys.path.append(_folder)      # last: the package is found also where only this file was loaded, by its path (the loaders of the contract suites)

_module = importlib.import_module(".mia_kokoro.common_operations" if __package__ else "mia_kokoro.common_operations", __package__ or None)
# a loader that executes this file under another name (spec_from_file_location) gets the attributes too
globals().update({k: v for k, v in vars(_module).items() if k not in ("__name__", "__file__", "__spec__", "__loader__", "__package__", "__builtins__")})
sys.modules[__name__] = _module
