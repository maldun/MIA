# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the PostgreSQL backend of the Storage layer."""

import os
from typing import Final

# the channel of LISTEN/NOTIFY
CHANNEL: Final = "mia_changes"
# the pause before a listener opens its connection again
RECONNECT_S: Final = 1
# how long the listener waits for a notice before it looks at the stop flag again
NOTICE_POLL_S: Final = 0.2
# how long listen() waits for the listener to be ready, and close() for it to end
LISTENER_WAIT_S: Final = 2
# the numbered SQL files of the schema; the repository's folder, one level above the
# package (the deploy folder of MIA, not of the core)
SCHEMA_DIR: Final = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "deploy", "db"
)
