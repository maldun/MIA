# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""
What an agent adds to the core from outside (G-V4.KOKORO, finding 6, IF-407): functions for the pipelines' library nodes (by name) and evaluation targets for the
harness (a kind of suite and the function that scores a case of it). The core names none of them; it asks the Registry it was built with.

One Registry belongs to one set-up (kokoro_setup.build) or one Core and Harness: there is no module-level registry, no default agent and no listener (D-973), so two
agents in one process see only their own parts. MIA's parts come from mia_registrations.registry().
"""


class AgentParts:
    """`functions` {name: callable} for the library nodes; `targets` a callable(harness) -> {suite kind: function(case, variant, suite) -> (status, output)}"""

    def __init__(self, name, functions=None, targets=None):
        self.name, self.functions, self.targets = name, dict(functions or {}), targets


class Registry:
    """the parts of the agents of one set-up: the union of their functions and targets; the same name twice keeps the first"""

    def __init__(self, parts=()):
        self.parts = []
        for one in parts:
            if all(known.name != one.name for known in self.parts):
                self.parts.append(one)

    def functions(self):
        out = {}
        for one in self.parts:
            out.update(one.functions)
        return out

    def targets(self, harness=None):
        """the evaluation targets of every agent, bound to `harness`"""
        out = {}
        for one in self.parts:
            if one.targets is not None:
                out.update(one.targets(harness))
        return out


def registry(parts=()):
    return Registry(parts)
