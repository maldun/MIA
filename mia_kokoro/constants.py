"""The setting keys the core reads. MIA's own keys (character, chat, accounts, ports, routes ...) are in constants.py of MIA, which imports these."""
from typing import Final

MODEL_KEY: Final = "version"                        # the full model of the chat (pin MP-full of eval-spec.md)
MODEL_LIGHT_KEY: Final = "version_light"            # the light model (pin MP-light)
