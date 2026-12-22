# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The access check of the agent, as the graph web part asks it (IF-410 v2).

The core keeps no accounts: for each request it asks the agent's object who is logged in
and, for a change, whether that account is an owner. An error of the check is an answer
of its own (500 check_failed), and nothing is read or changed.
"""

import logging
from dataclasses import dataclass
from typing import Any, Protocol

from .graph_api_constants import (
    CHECK_FAILED,
    HTTP_FORBIDDEN,
    HTTP_SERVER_ERROR,
    HTTP_UNAUTHORIZED,
    NOT_LOGGED_IN,
    NOT_OWNER,
)


class AccessCheck(Protocol):
    """What the agent hands to the graph web part (IF-410 v2)."""

    def account_of(self, request: Any) -> str | None:
        """The account of the request; None when nobody is logged in."""
        ...

    def is_owner(self, account: str) -> bool:
        """True if the account may change; False if it may only read."""
        ...


@dataclass(frozen=True)
class Verdict:
    """The account of a request, or the status and code that refuse it."""

    account: str = ""
    owner: bool = False
    status: int = 0
    code: str = ""


def judge(access: AccessCheck, request: object, *, write: bool, owner: bool) -> Verdict:
    """Ask the agent's check about a request.

    Args:
        access: the agent's check.
        request: the request, handed to the check as it is.
        write: the request changes something, so only an owner passes.
        owner: the answer needs to say whether the account is an owner.

    Returns:
        The account (and `owner`), or the refusal: 401, 403 or 500.
    """
    try:
        account = access.account_of(request)
        if account is None:
            return Verdict(status=HTTP_UNAUTHORIZED, code=NOT_LOGGED_IN)
        is_owner = (write or owner) and bool(access.is_owner(account))
    except Exception:
        # whatever the agent's check raises: refuse, and say so in the log
        logging.getLogger(__name__).exception("the agent's access check failed")
        return Verdict(status=HTTP_SERVER_ERROR, code=CHECK_FAILED)
    if write and not is_owner:
        return Verdict(status=HTTP_FORBIDDEN, code=NOT_OWNER)
    return Verdict(account=account, owner=is_owner)
