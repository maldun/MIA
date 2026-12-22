# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The constants of the graph services: the statuses and the build models."""

from typing import Final

# the statuses of the refusals (IF-104 v2/v3, IF-106)
HTTP_BAD_REQUEST: Final = 400
HTTP_NOT_FOUND: Final = 404
HTTP_CONFLICT: Final = 409
HTTP_UNPROCESSABLE: Final = 422
# the model profiles a build may name (IF-106)
BUILD_MODELS: Final = ("light", "full")
