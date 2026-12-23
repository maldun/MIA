# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the file backend of the Storage layer."""

from typing import Final

# the format of a set of files this code writes and reads (REQ-SLY-032)
FORMAT: Final = 1
# the format marker in the root of a set of files
MARKER: Final = "mia-store.json"
# a record is one file <quoted id>.json holding the list of its versions
RECORD_SUFFIX: Final = ".json"
ENCODING: Final = "utf-8"
