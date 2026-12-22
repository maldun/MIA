# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the model access."""

from typing import Final

# the kinds of a model turn, in the order in which waiting calls are served
KINDS: Final = ("chat", "background")
