# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""Types for the JSON-like values the graph machinery and the events pass around.

A value read from JSON holds anything. `isinstance(value, dict)` leaves the type checker
with a dict of unknown keys and values; these guards narrow to a dict or list of `Any`
instead, which is what a JSON value is.
"""

from typing import Any, TypeGuard

Json = dict[str, Any]


def is_dict(value: Any) -> TypeGuard[Json]:
    """True for a dict; the type checker then knows it as a dict of `Any`."""
    return isinstance(value, dict)


def is_list(value: Any) -> TypeGuard[list[Any]]:
    """True for a list; the type checker then knows it as a list of `Any`."""
    return isinstance(value, list)


def is_sequence(value: Any) -> TypeGuard[list[Any] | tuple[Any, ...]]:
    """True for a list or a tuple; the type checker then knows what they hold."""
    return isinstance(value, (list, tuple))
