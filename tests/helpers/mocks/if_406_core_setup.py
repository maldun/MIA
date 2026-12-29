"""Mock of IF-406 v2, the set-up of the core (protected, A-321). Complexity 2: the real argument checks of the contract in front of an in-memory store and a
scripted model; `core.run` answers with the model's reply for the skill. Fidelity: no library, no runner, no files; `settings` are only checked and kept (also `trusted_code`, v2: the refusal itself is checked on the real core, TC-KOK-012).
No state is shared between two builds (D-973)."""
try:
    from .if_407_agent_registration import Registry, SharedStore, check_sets
    from .if_409_model_access import ModelAccessMock
except ImportError:
    from if_407_agent_registration import Registry, SharedStore, check_sets
    from if_409_model_access import ModelAccessMock

STORES = ("files", "database")


class Result:
    def __init__(self, status, answer):
        self.status, self.answer, self.error = status, answer, None


class Services:
    pass


class _Core:
    def __init__(self, model):
        self._model = model

    def run(self, skill, inputs, started_by="command"):
        return Result("done", self._model.chat([{"role": "user", "content": "%s %s" % (skill, inputs)}]))


class _NoAccess:
    """IF-410 v2 without an agent's check: nobody is logged in, nobody is owner"""
    def account_of(self, request):
        return None

    def is_owner(self, account):
        return False


class CoreSetupMock:
    def __init__(self, ollama_installed=False):
        self._ollama = ollama_installed

    def build(self, settings=None, *, model=None, tables=(), parts=(), access=None):
        settings = dict(settings or {})
        store = settings.get("store", "files")
        if store not in STORES or (store == "database" and not settings.get("database_url")):
            raise ValueError('the setting "store" is "files" or "database" (with "database_url")')
        check_sets(list(tables))
        if model is None and not self._ollama:
            raise ImportError("no model and no ollama package")
        services = Services()
        services.settings = settings
        services.model = model if model is not None else ModelAccessMock(["from ollama"])
        services.profiles = getattr(services.model, "profiles", None)
        services.store = SharedStore().view(list(tables))
        services.registry = Registry(parts)
        services.core = _Core(services.model)
        services.access = access if access is not None else _NoAccess()
        services.trusted_code = settings.get("trusted_code", True)
        return services
