# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the scoring of research answers."""

from typing import Final

# the filler of a long recorded page
FILLER: Final = "The quick brown fox jumps over the lazy dog. "
# how much of a quote that is not in its page is kept in the score
UNANCHORED_QUOTE_CHARS: Final = 80
