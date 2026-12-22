# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The harness target for a workflow of the platform (REQ-EVL-001, -004, -011).

A case is one run through the interface IF-105
(contracts/IF-105-evaluation-access.md), with the model pin, seed and temperature of
the run as options. The platform is whatever provides IF-105: the mock in the tests,
the Backend later. This module imports nothing of the platform (no runner, library or
store), only the standard library.

suite.json target:
  {"kind": "workflow", "workflow": "lookup", "version": 1,
   "status_field": "status", "budget": {...}}
The status of a case is the output field `status_field` of a run that ended `done`;
any other end is "error:<status>".
"""

from collections.abc import Callable, Mapping
from typing import Any


class WorkflowTarget:
    """Runs the cases of a suite of kind "workflow" through IF-105."""

    def __init__(
        self, platform: Any, pin_of: Callable[[], Mapping[str, Any] | None]
    ) -> None:
        """Takes the platform and the source of the model pin.

        Args:
            platform: a provider of IF-105.
            pin_of: a function that gives the pin of the running harness
                ({"id", "name", "digest", "seed", "temperature"}); IF-105 takes the
                pin id (e.g. "MP-light") as `model_pin`, the name is only the model
                tag (Verify F2).
        """
        self.platform, self._pin_of = platform, pin_of

    def options(self, variant: Mapping[str, Any], suite: Any) -> dict[str, Any]:
        """The options of a run: model pin, seed, temperature and budget.

        Raises:
            ValueError: the pin lacks an id, a seed or a temperature.
        """
        pin = self._pin_of()
        if not pin or any(pin.get(k) is None for k in ("id", "seed", "temperature")):
            raise ValueError(
                "a workflow suite needs a pin with id, seed and temperature"
            )
        options: dict[str, Any] = {
            "model_pin": pin["id"],
            "seed": pin["seed"],
            "temperature": pin["temperature"],
        }
        budget = variant.get("budget") or suite.target.get("budget")
        if budget:
            options["budget"] = dict(budget)
        return options

    def __call__(
        self, case: Mapping[str, Any], variant: Mapping[str, Any], suite: Any
    ) -> tuple[Any, dict[str, Any]]:
        """Runs one case; returns its status and what the run gave."""
        target = suite.target
        result = self.platform.run_case(
            target["workflow"],
            target["version"],
            case["input"],
            self.options(variant, suite),
        )
        outputs: Any = result.get("outputs") or {}
        status = _status(result, outputs, target.get("status_field", "status"))
        return status, {
            "outputs": outputs,
            "run_id": result["run_id"],
            "cost": result.get("cost") or {},
            "events": len(result.get("events") or []),
        }


def _status(result: Any, outputs: Any, field: str) -> Any:
    """The status of a case: the output field of a run that ended `done`."""
    ended = result["status"]
    if ended != "done":
        return "error:" + ended
    return outputs[field] if field in outputs else "error:no_" + field
