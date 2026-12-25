# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The core of MIA as a package: graph machinery, pipelines, skills, library, run log.

The graph machinery is model, rules, run, order, profiles and tables; the rest is the
toolbox, the events of a run, the control flow and the schema check, and the pipeline
runner with the library of nodes and pipelines, the snapshots, the skill files, the
run log and the conversion of a pipeline into a graph. It names no module of MIA's
agent, accounts or web part (HR-004); G-V4.KOKORO.FOLDER moves the other parts of the
core in here.
"""

import importlib.metadata
import json
import os

from .commit_constants import COMMIT


def core_commit() -> str | None:
    """The commit of MIA-Kokoro this installed package was built from.

    From the source archive (`commit_constants.py`) or, for an install from git, from
    pip's record of the install (D-1037).

    Returns:
        The full commit id, or None if this module is not an installed distribution
        (a folder on the path, an editable install).

    Requirements: REQ-KOK-050
    """
    try:
        found = importlib.metadata.distribution("mia-kokoro")
    except importlib.metadata.PackageNotFoundError:
        return None
    installed = str(found.locate_file("mia_kokoro/__init__.py"))
    if os.path.realpath(installed) != os.path.realpath(__file__):
        return None
    if not COMMIT.startswith("$Format"):
        return COMMIT
    record: str = found.read_text("direct_url.json") or "{}"
    commit: str | None = json.loads(record).get("vcs_info", {}).get("commit_id")
    return commit
