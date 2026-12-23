# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of kokoro_setup.py."""

import os
from typing import Final

# the repository, above the package
HERE: Final = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# where Ollama listens when the settings name neither `ollama_host` nor these
OLLAMA_HOST: Final = "localhost"
OLLAMA_PORT: Final = 11434
