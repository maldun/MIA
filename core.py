"""
The core of an agent's tasks (ui/REQUIREMENTS_CORE.md): skills (skills/*.md), the library of nodes and pipelines (library.py), the runner and the run log together.
`Core.run("research", {"text": ...})` loads the skill, takes its pipeline from the library (the highest tested or trusted version, or the one the skill pins as "id@version"),
expands it into the graph of the runner, checks that the skill may use what the pipeline needs (web access, code), runs it and logs the run with the library entries it used.
"""
import logging
import time

try:
    from . import agent_registry, checks, context_builder, extraction, number_gate, research, verification
    from . import graph_rule_set, skill_converter
    from .library import LibraryError
    from .pipeline import PipelineError, RunResult, Runner, Tool, reaches_internet, validate_pipeline
    from .run_log import RunLog
    from .skill_store import SkillStore
    from .storage import StorageError
except ImportError:  # used as plain script / in tests
    import graph_rule_set
    import skill_converter
    import checks
    import extraction
    import agent_registry
    import context_builder
    import number_gate
    import research
    import verification
    from library import LibraryError
    from pipeline import PipelineError, RunResult, Runner, Tool, reaches_internet, validate_pipeline
    from run_log import RunLog
    from skill_store import SkillStore
    from storage import StorageError

log = logging.getLogger("core")


class Core:
    def __init__(self, skills_dir, library, runs_dir, model=None, tools=None, functions=None, rng=None, sandbox=None, broker_factory=None, environment=None, store=None, store_texts=None,
                 tool_calls=None, door_tools=None, run_events=None, conversion_dir=None, graph_store=None, registry=None, default_user=None):
        """conversion_dir: the folder of the acceptance records (accept_conversion.py, D-256): a skill with a record runs on the graph path, see run; None = every skill on the old runner;
        registry: the agent_registry.Registry of the agent's parts (None = the core's own functions only, no default agent);
        sandbox: a sandbox.SandboxRouter (None = no scripts can run); broker_factory: makes a web broker per script (broker.WebBroker), None = scripts have no web"""
        self.skills = SkillStore(skills_dir)
        self.conversion_dir = conversion_dir
        self.graph_store = graph_store      # a GraphModel: a skill whose graph is stored runs from it (REQ-RUN-042, D-480)
        self.library = library
        self.run_log = RunLog(runs_dir)
        tools = dict(tools or {})
        tools.setdefault("library_select", Tool(self._select, None))
        tools.setdefault("library_describe", Tool(self._describe, None))
        self.sandbox = sandbox
        self.registry = registry or agent_registry.Registry()
        functions = {**checks.OFFLINE_FUNCTIONS, **extraction.FUNCTIONS, **self.registry.functions(), **verification.FUNCTIONS, **number_gate.FUNCTIONS, **research.FUNCTIONS, **context_builder.FUNCTIONS, **context_builder.build_read_context(graph_store), **checks.build_script_checks(sandbox, broker_factory), **(functions or {})}
        self.runner = Runner(model=model, tools=tools, functions=functions, run_log=self.run_log, rng=rng, sandbox=sandbox, broker_factory=broker_factory,
                             environment=environment, store=store,
                             store_texts=store_texts,
                             tool_calls=tool_calls, door_tools=door_tools, run_events=run_events, **({} if default_user is None else {"default_user": default_user}))
        # the hard checks of the library, picked per claim (checks.CheckRunner); the web variant needs a skill that may read the web
        self.checks = checks.CheckRunner(library, lambda: self.runner.functions, lambda: list(self.runner.tools), sandbox=sandbox)
        self.runner.functions.setdefault("hard_checks_offline", lambda claim, fail_fast=True: self.checks.run(claim, include_web=False, fail_fast=fail_fast))
        self.runner.functions.setdefault("hard_checks_web", lambda claim, fail_fast=True: self.checks.run(claim, include_web=True, fail_fast=fail_fast))

    # -- the library as tools for planning steps (reading only; new entries are drafts made by people or on request) --
    def _select(self, entry_type="pipeline", tags=(), applies_to=None, max_seconds=None, task=None):
        return self.library.select(entry_type, tags=tags, applies_to=applies_to, max_seconds=max_seconds, task=task, tools=self.runner.tools,
                                   sandbox=self.sandbox is not None and self.sandbox.available)

    def _describe(self, ref, entry_type="pipeline"):
        entry = self.library.resolve(ref, entry_type, allow_draft=True)
        return {k: v for k, v in entry.items() if not k.startswith("_")}

    def graph(self, skill):
        """(graph, uses, safety) of the pipeline the skill names; raises PipelineError"""
        try:
            entry = self.library.resolve(skill["pipeline"], "pipeline")
            graph, uses, safety = self.library.expand(entry)
        except LibraryError as exc:
            raise PipelineError(str(exc))
        allowed = skill.get("max_safety") or {}
        for flag, needed in safety.items():
            if needed and not allowed.get(flag):
                raise PipelineError("the pipeline '%s' needs '%s', which the skill '%s' does not allow (max_safety)" % (skill["pipeline"], flag, skill["name"]))
        return graph, uses, safety

    def check(self, functions=None):
        """the problems of every skill with its pipeline: {skill name: [problems]} (skills without problems are left out); file errors under their path"""
        self.skills.reload()
        found = {path: [message] for path, message in self.skills.errors.items()}
        found.update({path: [message] for path, message in self.library.errors.items()})
        all_functions = {**self.runner.functions, **(functions or {})}
        for name in self.skills.names():
            skill = self.skills.skills[name]
            try:
                graph = self.graph(skill)[0]
                problems = validate_pipeline(graph, tools=self.runner.tools, functions=all_functions, skill=skill)
            except PipelineError as exc:
                problems = [str(exc)]
            if problems:
                found[name] = problems
        return found

    def run(self, task, inputs, pipeline=None, **kwargs):
        """runs the skill of the task; `pipeline` ("research.decompose@1") runs another pipeline of the library under the skill's settings"""
        skill = self.skills.get(task)
        if skill is None:
            raise PipelineError("there is no skill '%s'" % task)
        if pipeline:
            skill = dict(skill, pipeline=pipeline)
        graph = self.graph(skill)[0]
        # REQ-RUN-042, 043: a skill whose graph is in the store runs from its newest version; a variant (`pipeline=`) is not the skill's graph, so it stays on the old runner
        stored, unused = self._lookup(skill, pipeline)
        if stored is not None:
            converted = self._run_converted(task, skill, graph, inputs, stored=stored, **kwargs)
            if converted is not None:
                return converted
            # REQ-RUN-062: the stored graph exists but this run takes another path; the record says why, with the graph and its version
            asks = kwargs.get("ask") is not None and any(node.get("kind") == "ask_user" for node in graph["nodes"])
            unused = {"reason": "ask_user" if asks else "not_convertible", "graph": stored[0], "version": stored[1]}
        # a skill with an acceptance record that still fits the skill file, the pipeline and the run file runs as a graph (D-257, F-02); a variant (`pipeline=`) is not the accepted skill, so it stays on the old runner
        if not pipeline and self.conversion_dir and task in skill_converter.bound_checks(self.conversion_dir, self.skills.folder, self.library.shipped_dir):
            converted = self._run_converted(task, skill, graph, inputs, unused=unused, **kwargs)
            if converted is not None:
                return converted
        with self.run_log.next_run_fields(**({"graph_unused": unused} if unused else {})):
            return self.runner.run(skill, graph, inputs, task=task, **kwargs)

    def _lookup(self, skill, pipeline):
        """(the stored graph or None, the `graph_unused` of a run without it or None): no store = neither (REQ-RUN-061, 063). A storage error
        other than not_found runs the skill without its stored graph, so a store that is down does not stop every skill (TD-99)."""
        if self.graph_store is None:
            return None, None
        if pipeline:
            return None, {"reason": "variant"}
        try:
            stored = self._stored_graph(skill)
        except StorageError as error:
            return None, {"reason": "store_error", "detail": error.code}
        return stored, None if stored is not None else {"reason": "none_stored"}

    def _stored_graph(self, skill):
        """(graph ID, newest version, stored form) of the skill's graph `<pipeline>@<version>` in the store, None when the store has none (REQ-RUN-042, 043)"""
        graph_id = skill_converter.pipeline_ref(self.library.resolve(skill["pipeline"], "pipeline"))
        try:
            versions = self.graph_store.graph_versions(graph_id)
            if not versions:
                return None
            return graph_id, versions[-1]["version"], self.graph_store.read_graph(graph_id)
        except StorageError as error:
            if error.code != "not_found":
                raise
            return None
        except Exception as error:      # a driver error (lost connection) is a store that is down too (REQ-RUN-063, A-244)
            log.warning("graph store lookup of %s failed: %s: %s", graph_id, type(error).__name__, error)
            raise StorageError("unavailable") from error

    def _missing_answer(self, task, graph_id, version, stored_graph):
        """REQ-RUN-064 (TD-97): the error when the stored graph lacks the step that holds the skill's answer, else None; a pipeline that no
        longer converts is left to the run, which then falls back (REQ-RUN-062)"""
        try:
            step = skill_converter.answer_step(task, self.skills.folder, self.library.shipped_dir)
        except skill_converter.ConversionError:
            return None
        return None if step in {node["id"] for node in stored_graph["nodes"]} else _missing_answer_text(step, graph_id, version)

    def _run_converted(self, task, skill, graph, inputs, on_event=None, should_stop=None, ask=None, functions=None, tools=None, started_by="message", stored=None, unused=None, **ignored):
        """the run of an accepted skill on the graph path with the guards and the record of the old runner: the trust rule of REQ-RUN-001, the validation of the pipeline, a run log record, a
        result of the old shape. What it lacks so far: the events of single nodes (only run_start, run_end and the tool events), a stop in the middle of a top-level step, the
        cost of tokens and steps. A pipeline that cannot be converted gives None: the old runner runs the skill. `stored` = (graph ID, version, stored form) runs that graph
        instead of the converted one and names it in the record (REQ-RUN-042, 044)."""
        if started_by == "message" and reaches_internet(skill):
            raise PipelineError("'%s' reaches the internet and starts only by a command, not by a chat message" % skill.get("name"))
        all_tools = {**self.runner.tools, **{k: v if isinstance(v, Tool) else Tool(v, None) for k, v in (tools or {}).items()}}
        problems = validate_pipeline(graph, tools=all_tools, functions={**self.runner.functions, **(functions or {})}, skill=skill)
        if problems:
            raise PipelineError("; ".join(problems))
        if ask is not None and any(node.get("kind") == "ask_user" for node in graph["nodes"]):
            return None
        started = time.monotonic()
        record = self.run_log.start(task, skill["name"], skill["version"], pipeline=skill["pipeline"], pipeline_version=None, model=(skill["model"] or {}).get("name") or (skill["model"] or {}).get("profile"), input=inputs)
        graph_id, version, stored_graph = stored or (None, None, None)
        if unused:
            record.record.update(graph_unused=unused)
        if stored:
            record.record.update(graph=graph_id, graph_version=version)
            refused = _refusal(graph_id, version, stored_graph, inputs) or self._missing_answer(task, graph_id, version, stored_graph)
            if refused:
                record.finish("refused", {"answer": None}, time.monotonic() - started, refused)
                return RunResult(record.id, "refused", None, {"input": inputs}, 0.0, refused, [], [], {"seconds": 0.0, "converted": True})
        if should_stop is not None and should_stop():
            ended = None
        else:
            try:
                ended = skill_converter.run_converted(task, inputs, model=self.runner.model, tools=all_tools, skills_dir=self.skills.folder, library_dir=self.library.shipped_dir,
                                                      sandbox=self.sandbox, broker_factory=self.runner.broker_factory, tool_calls=self.runner.tool_calls,
                                                      door_tools=self.runner.door_tools, should_stop=should_stop, run_id=record.id, graph=stored_graph,
                                                      functions={"read_context": self.runner.functions["read_context"]})      # the app-built read stage (T-05)
            except skill_converter.ConversionError:
                return None
        seconds = time.monotonic() - started
        status, error, missing, answer, events = "stopped", None, [], None, []
        if ended is not None:
            answer, events = ended.answer, list(ended.events)
            if ended.status == "done":
                status = "done"
            elif ended.status == "budget":
                key = (ended.error or "").split(":", 1)[-1].strip()
                status, error, missing = "budget", "budget exceeded: %s" % key, [key]
            elif should_stop is not None and should_stop():
                status = "stopped"
            else:
                status, error = "error", ended.error
        if on_event is not None:
            for event in [{"kind": "run_start", "plain": skill.get("description", skill["name"]), "payload": {"skill": skill["name"], "show": skill["status_block"], "nodes": []}}] + \
                    events + [{"kind": "run_end", "plain": status, "payload": {"status": status, "seconds": round(seconds, 3)}}]:
                on_event(dict(event, run=record.id))
        record.finish(status, {"answer": answer}, seconds, error)
        return RunResult(record.id, status, answer, {"input": inputs}, seconds, error, events, missing, {"seconds": round(seconds, 3), "converted": True})


def _missing_answer_text(step, graph_id, version):
    return "the stored graph %s version %s lacks the answer step %s" % (graph_id, version, step)


def _refusal(graph_id, version, stored_graph, inputs):
    """REQ-RUN-045: the error of a stored graph the run check refuses, naming each broken rule with its parts, the graph ID and the version; None when it can run"""
    check = graph_rule_set.run_check(stored_graph, {"input." + field for field in inputs or {}})
    if check["status"] != "refused":
        return None
    broken = "; ".join("%s (%s)" % (item["rule"], ", ".join(str(p) for p in item["parts"])) for item in check["broken"])
    return "the stored graph %s version %s cannot run: %s" % (graph_id, version, broken)
