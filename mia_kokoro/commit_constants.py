# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The commit of a source archive: `git archive` writes it here (.gitattributes)."""

from typing import Final

# in a checkout it keeps the placeholder; write that word nowhere else in this file
COMMIT: Final = "$Format:%H$"
