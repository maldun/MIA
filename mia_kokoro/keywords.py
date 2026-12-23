# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The arguments of functions whose options are typed with a TypedDict.

A function typed `**options: Unpack[...]` accepts any keyword at run time; this keeps
the TypeError of a function that names its parameters. A function that took its options
by position takes `*positional` and names them with `add_positional`.
"""

from collections.abc import Collection, Iterable, Mapping, Sequence
from typing import Any


def check_keywords(
    function: str,
    given: Iterable[str],
    optional: Collection[str],
    required: Collection[str] = (),
) -> None:
    """Refuse a keyword the function does not know and name a missing one.

    Args:
        function: The name of the function, for the text of the error.
        given: The names of the keywords of the call.
        optional: The keywords that may be left out.
        required: The keywords that must be given.

    Raises:
        TypeError: For the first unknown keyword, else for the missing ones.
    """
    names = list(given)
    for name in names:
        if name not in optional and name not in required:
            raise TypeError(f"{function}() got an unexpected keyword argument '{name}'")
    missing = sorted(set(required) - set(names))
    if missing:
        raise TypeError(f"{function}() missing keyword arguments: {', '.join(missing)}")


def add_positional(
    function: str,
    names: Sequence[str],
    positional: Sequence[Any],
    given: Mapping[str, Any],
) -> dict[str, Any]:
    """Name the options that were given by position.

    Args:
        function: The name of the function, for the text of the error.
        names: The options that may be given by position, in their order.
        positional: The values given by position.
        given: The keywords of the call.

    Returns:
        The keywords together with the named positionals.

    Raises:
        TypeError: For more positionals than names, or a value given both ways.
    """
    if len(positional) > len(names):
        raise TypeError(
            f"{function}() got {len(positional) - len(names)} positional argument(s)"
            " too many"
        )
    named = dict(zip(names, positional, strict=False))
    for name in named:
        if name in given:
            raise TypeError(f"{function}() got multiple values for argument '{name}'")
    return {**given, **named}
