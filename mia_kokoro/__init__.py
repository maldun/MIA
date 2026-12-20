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
