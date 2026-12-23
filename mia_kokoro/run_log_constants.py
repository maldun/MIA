# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the run log: the file names, the time formats and the limits."""

from typing import Final

MAX_TEXT: Final = 20000  # longer texts in the log are cut (research pages can be huge)

FILE_PREFIX: Final = "runs-"
FILE_SUFFIX: Final = ".jsonl"  # one file per month: runs-YYYY-MM.jsonl
MONTH_FORMAT: Final = "%Y-%m"
STAMP_FORMAT: Final = "%Y-%m-%dT%H:%M:%SZ"
ID_STAMP_FORMAT: Final = "%Y%m%d%H%M%S"
ID_RANDOM_BYTES: Final = 2  # hex digits of the end of a run id: twice this
SECONDS_DIGITS: Final = 3  # the duration of a run is kept to the millisecond

KIND_RUN: Final = "run"
KIND_FEEDBACK: Final = "feedback"
KIND_SIGNAL: Final = "signal"
PENALTY: Final = "penalty"
REWARD: Final = "reward"
# the line of a replaced trusted transform (REQ-WFM-093); read() joins no such line
KIND_TRANSFORM_REPLACED: Final = "transform_replaced"

# RunLog.start: the options that may be given by position, in their order
START_POSITIONAL: Final = ("pipeline", "pipeline_version", "model", "input", "uses")
