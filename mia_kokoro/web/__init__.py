# SPDX-License-Identifier: MPL-2.0
# This Source Code Form is subject to the terms of the Mozilla Public License,
# v. 2.0. If a copy of the MPL was not distributed with this file, You can
# obtain one at https://mozilla.org/MPL/2.0/.
"""The graph web part of the core: the HTTP routes of the graph pages.

The one place of the core that imports Flask; an agent without a web page leaves it out
(IF-410, G-V4.KOKORO). It keeps no accounts: every request is judged by the agent's
access object.
"""
