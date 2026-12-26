#!/usr/bin/env python3
"""
The skills and their stored graphs (run_workflow.sync_skills, REQ-WFM-227): which skill's pipeline is stored as its graph and which is not imported yet.

  python3 tools/sync_workflows.py                 list the skills, their graph <pipeline>@<version> and whether it is stored
  options: --dir data/db   the folder of the file storage (config key accounts_dir)

Writes nothing: a skill's graph is stored by the import (python -m MIA.migrate import SKILL...); the document form (D-112) gets no new rows since
G-V4.GRAPHSTORE.MIGRATION. No model is called.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, REPO)
from core import Core                                  # noqa: E402
from library import Library                            # noqa: E402
from mia_registrations import registry as mia_registry  # noqa: E402
from run_workflow import sync_skills                   # noqa: E402
from storage import Storage                            # noqa: E402
from storage_files import FileBackend                  # noqa: E402
from workflow_library import WorkflowLibrary           # noqa: E402


def main(argv=None, show=print):
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--dir", default=os.path.join(REPO, "data", "db"))
    args = parser.parse_args(argv)
    library = WorkflowLibrary(Storage(FileBackend(args.dir)))
    core = Core(os.path.join(REPO, "skills"), Library(os.path.join(REPO, "library"), os.path.join(REPO, "data", "library")), os.path.join(REPO, "data", "runs"), registry=mia_registry())
    report = sync_skills(library, core)
    for name in sorted(report["graphs"]):
        show("%-22s %-28s %s" % (name, report["graphs"][name], "stored" if name in report["stored"] else "not imported yet"))
    for name, problem in sorted(report["problems"].items()):
        show("problem %s: %s" % (name, problem))
    return 0


if __name__ == "__main__":
    sys.exit(main())
