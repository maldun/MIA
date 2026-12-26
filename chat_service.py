#!/usr/bin/env python
# -*- coding: utf-8 -*-
#MIA - MIA Is not an Assistant
#Copyright (C) 2017  Stefan Reiterer

#This program is free software: you can redistribute it and/or modify
#it under the terms of the GNU General Public License as published by
#the Free Software Foundation, either version 3 of the License, or
#(at your option) any later version.

#This program is distributed in the hope that it will be useful,
#but WITHOUT ANY WARRANTY; without even the implied warranty of
#MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#GNU General Public License for more details.

#You should have received a copy of the GNU General Public License
#along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""
The conversation as messages (ui/REQUIREMENTS_CHAT.md 6): the page sends text, the server runs the exchange in the
background (one at a time, one more may wait), and pushes the result to all connected pages:

  chat_message  a complete message (yours, system notes, automatic MIA messages)
  chat_start    MIA starts a message           chat_delta  the text so far (cumulative)
  chat_done     the message is finished        chat_status {busy, activity, model, profile, queue, mood}
  chat_pipeline {id, event}  a step of the pipeline that makes the answer (only for skills with a status block, see pipeline_event)
  chat_error    a human readable problem

The service knows nothing about Flask or the model: `emit(event, payload)` and `run_exchange(text, on_delta,
on_emotion, should_stop)` are given to it (web_app.py), which makes it testable with a fake model.
"""
import collections
import datetime
import json
import queue
import random
import html
from urllib.parse import quote
import re
import threading
import time

try:
    from .chat_log import utc_now, MAX_PAGE
    from .pipeline_model import ModelServerUnreachableError
    from . import run_report
    from .storage import StorageError
    from .speech_text import speech_text
    from .mia_logger import logger
    from .skill_digest import strip_markup
    from .skill_run_observer import SkillRunObserver
    from .skill_runs import SkillRunRecorder
    from .task_monitor import TaskMonitor
    from .task_registry import TaskCommandError, TaskRegistry
except ImportError:  # used as plain script / in tests
    from chat_log import utc_now, MAX_PAGE
    from pipeline_model import ModelServerUnreachableError
    import run_report
    from storage import StorageError
    from speech_text import speech_text
    from mia_logger import logger
    from skill_digest import strip_markup
    from skill_run_observer import SkillRunObserver
    from skill_runs import SkillRunRecorder
    from task_monitor import TaskMonitor
    from task_registry import TaskCommandError, TaskRegistry

MAX_LENGTH = 8000
DELTA_INTERVAL = 0.05          # at most about 20 deltas per second per message
CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

COMMANDS = (
    {"command": "/light!", "description": "Switch to the small model (saves GPU memory)", "confirm": True},      # for all users at once (REQ-RUN-002)
    {"command": "/full!", "description": "Switch back to the large model", "confirm": True},
    {"command": "/tiny!", "description": "Switch to the tiny model (low load; back with /light! or /full!)", "confirm": True},     # REQ-RUN-054
    {"command": "/dream!", "description": "Sort and summarize MIA's memory", "confirm": False},
    {"command": "/time!", "description": "Send the current time to MIA", "confirm": False},
    {"command": "/tasks", "description": "Read all tasks back, word for word", "confirm": False},
    {"command": "/memos", "description": "Read all memos back, word for word", "confirm": False},
    {"command": "/goodnight!", "description": "Dream, then shut MIA down", "confirm": True},
    {"command": "/break!", "description": "Shut MIA down", "confirm": True},
)


SETTLED_END = re.compile(r"[.!?](?=\s|$)|(?=\n)")      # a sentence end, or the place of a line end


def settled(text):
    """the longest prefix of a growing answer that no behaviour rule can still change: it ends at a sentence or line end and has no open emphasis, code or bracket span"""
    for end in reversed([m.end() for m in SETTLED_END.finditer(text)]):
        prefix = text[:end]
        bold, single = prefix.count("**"), prefix.replace("**", "").count("*")      # an unclosed ** is as open as an unclosed *
        if bold % 2 == 0 and single % 2 == 0 and prefix.count("`") % 2 == 0 and prefix.count("(") <= prefix.count(")") and prefix.count("[") <= prefix.count("]"):
            return prefix
    return ""


RECITED_BY_COMMAND ={"/tasks": "tasks", "/memos": "memos"}
RECITED = tuple(RECITED_BY_COMMAND.values())


def normalize_text(text):
    """strips control characters and surrounding blanks; returns "" for anything that is not text"""
    if not isinstance(text, str):
        return ""
    return CONTROL_CHARACTERS.sub("", text).strip()
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
SKILL_RUNS_IN_HISTORY = 3      # runs whose messages the chat model sees
SKILL_TURN_KINDS = ("question", "phase", "done", "failed", "stopped", "start", "answered")      # IF-201 v3, v4 (A-158): start, answered
GENERIC_LINE, WAITING_LINE = "working", "waiting for your answer"      # texts of the status line of a run without phases and of a run that waits (REQ-CHA-068, 070)
SKILL_LINK = re.compile(r"\[(?:[^\[\]]|\[[^\]]{0,100}\]){0,200}\]\(\s*<?#run=[^)]{0,300}\)", re.I)      # a link to a run in a text of the model: one level of brackets in a label of usual size, any case
CUT_ROUNDS = 6        # the nicer cut: a link that is built from the parts of another needs another round; the rest below does not depend on it


FENCE_RUN = re.compile(r"`{3,}|~{3,}")             # a run of three or more backticks or tildes is a code fence when it starts a line
RISKY_END = re.compile(r"(?:^|\n)(?: {4}|\t)[^\n]*$|\|[^\n]*$")      # the last line is indented code or part of a table


def browser_view(text):
    """what the page and the browser make of a text before they look at a link: character references decoded, backslash escapes of punctuation resolved, tab and newline dropped by the URL
    parser, lower case. A link is judged by this view, never by the raw text."""
    try:
        text = html.unescape(text)
    except Exception:                                   # a reference with thousands of digits makes int() raise: fail closed, the text is made plain
        return "#run="
    text = re.sub(r"\\(?=[!-/:-@\[-`{-~])", "", text)
    return re.sub(r"[\t\n\r]", "", text).lower()


def neutralize_run_links(text):
    """REQ-CHA-066, by construction: if the browser view of the text holds `#run=` in any form, the text is made plain: every `&` is written as a reference of its own and every `#` as the
    full-width sign, so that no reference, escape or join can build a link to a run. A text without such a view is not touched."""
    if "#run=" in browser_view(text):
        text = text.replace("&", "&amp;").replace("#", "\uff03")
    return text


def cut_run_links(text):
    """REQ-CHA-066: the links to a run of the usual forms are cut (a few rounds, because cutting one can join the parts of another); what is left is made plain by neutralize_run_links.
    The patterns are bounded, so no input costs more than a few linear passes."""
    for _ in range(CUT_ROUNDS):
        cut = SKILL_LINK.sub("", text)
        if cut == text:
            break
        text = cut
    return neutralize_run_links(re.sub(r"#run=", "#run ", text, flags=re.I))


def clean_model_text(text):
    """the text of the digest step before it is shown or spoken (REQ-CHA-064, 066): both cuts together a few times, because each can join the parts of what the other removed, then the
    guarantees by construction: no `<` that starts markup (escape_markup) and no way to a link to a run (neutralize_run_links, last, so that nothing after it can build one)"""
    for _ in range(3):
        cleaned = cut_run_links(strip_markup(text))
        if cleaned == text:
            break
        text = cleaned
    return neutralize_run_links(strip_markup(text))


NET_NEGATIVE = 5               # REQ-CHA-017: from this many net negative votes a behaviour is shown only rarely
RARE_CHANCE = 0.002            # at most 1 % is required; a chance of exactly 1 % would break "at most 10 in 1000 opportunities" in about 4 of 10 checks


def show_chance(net):
    """the chance that a behaviour is shown at one opportunity: always, until it has NET_NEGATIVE net negative votes; plus votes raise the net and so the chance again"""
    return RARE_CHANCE if net <= -NET_NEGATIVE else 1.0


def behaviours_from_file(path):
    """() -> the names of the file {"behaviours": [...]}; read at every call so the list may change while MIA runs; a missing or broken file gives an empty list"""
    def read():
        try:
            with open(path, encoding="utf-8") as fp:
                names = json.load(fp).get("behaviours", [])
        except (OSError, ValueError, AttributeError):
            return []
        return [name for name in names if isinstance(name, str)] if isinstance(names, list) else []
    return read


class ChatError(Exception):
    """a refused operation of IF-201 (v1): `code` is not_found, not_the_last_answer, invalid_vote or queue_full; `rule` names what a vote broke"""
    def __init__(self, code, rule=None):
        super().__init__(code)
        self.code, self.rule = code, rule


class ChatService:
    def __init__(self, emit, log, mood, run_exchange, run_command=None, model_info=None, queue_size=1, user_limit=0,
                 rate_limit=(10, 60), spawn=None, clock=time.monotonic, votes=None, wall_clock=time.time,
                 behaviours=None, reputable=0.6, repair=None, remember=None, review_timeout=1800,
                 tasks=None, skill_options=None, prepare_task=None, argument_commands=None, files=None, unavailable=(), react=None, speak=None,
                 digest=None, declared_phases=None, recorder=None):
        self._emit = emit
        if recorder is None and votes is not None and hasattr(votes, "subscribe"):      # the run records live in the same Storage as the votes (IF-102, table skill_runs)
            recorder = SkillRunRecorder(votes, lambda event, payload: emit(event, payload) if event == "skill_run_changed" else None, clock=clock,
                                        now=lambda: datetime.datetime.fromtimestamp(self._wall_clock(), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))      # task_status comes from the monitor of the run, once
        self._recorder = recorder                                          # G-V3.PANEL (REQ-WFM-130..138): the SkillRunRecorder; a SkillRunObserver made in _do_chat reports every task run to it (stub of Plan step 4: not used yet)
        self._digest = digest                                              # G-V3.CHAT (A-142): the SkillDigestStep that words the status, summary, failure and stop messages of a skill run
        self._run_phases = {}                                              # run -> the phases its skill declares, for a service that has no `declared_phases` of its own (run_phases)
        self._line_lock = threading.Lock()                                 # guards `_lines` (check and set) against the threads of the run and of the page
        self._lines = {}                                                   # run -> the phase line it shows when it does not wait (A-158); not a record
        self._declared_phases = declared_phases                            # run -> the phases the manifest of its skill declares worth telling (REQ-WFM-039)
        self._speak = speak                                                # (sentence, should_stop) -> None: the voice route of live answers (sound server); None = speak again stays silent (REQ-CHA-030)
        self._speak_lock = threading.Lock()                                # one spoken-again playback at a time (REQ-CHA-034)
        self._speak_pending = 0                                            # spoken-again playbacks that run or wait
        self._speak_generation = 0                                         # a stop moves it on: a playback of an older generation ends (REQ-CHA-032)
        self._speak_before = None                                          # (activity,) before a spoken-again playback took the status; None = it took none (REQ-CHA-035)
        self._tasks = tasks if tasks is not None else TaskRegistry()      # REQ-WFM-029: the tasks (lookup, search, review, ...) register themselves, the core names none of them
        self._unavailable = {str(n).lower() for n in unavailable}         # ids of extensions that did not load: their command says so instead of going to the model
        self._skill_options = skill_options or {}                          # config `skill_options`: {task id: {option: value}}, the defaults of the options
        self._prepare_task = prepare_task                                  # (task, options, ask) -> options: before a task runs, e.g. the class of the model; may ask the user
        self._argument_commands = {k.lower(): v for k, v in (argument_commands or {}).items()}      # {name: fn(argument) -> text}: commands with an argument, e.g. /model paid <name>
        self._files = files                                                # the files volume (file_store.FileStore), None = tasks cannot store files
        self._observer = None                                              # the SkillRunObserver of the running task (REQ-WFM-136)
        self._monitor = None                                               # the status card of the running task
        self._late = False                                                 # the running task gives its result at the end (it asks questions)
        self._task_files = []                                              # the names of the files that the running task stored: chat_done names them
        self._review_timeout = review_timeout      # seconds a review waits for the answer of the user; no answer in time is "no"
        self._waiter = None                        # {"author", "replies"}: the question of a running review that waits for its answer
        self._author = None                        # the account whose task runs
        self.log = log
        self.mood = mood
        self._run_exchange = run_exchange
        self._run_command = run_command
        self._model_info = model_info or (lambda: (None, None))
        self.queue_size = max(0, int(queue_size))
        self.user_limit = max(0, int(user_limit))          # waiting messages per account (IF-101: 2); 0 = no limit
        self._rate_count, self._rate_window = rate_limit
        self._spawn = spawn or (lambda target: threading.Thread(target=target, daemon=True).start())
        self._clock = clock
        self._votes = votes                    # the Storage layer (IF-102): the votes table
        self._wall_clock = wall_clock          # seconds since the epoch; the time of a vote and so its week
        self._repair = repair                  # text -> the text with the violations of the behaviour rules repaired (behaviour.py); None = answers are streamed as they come
        self._behaviours = behaviours          # () -> the names of the behaviours that can be voted on (REQ-CHA-017); read at every use, the list may change; None: no list
        self._remember = remember              # (account, message_id, text) -> ids: the structured memory (REQ-CHA-011); called after a plain chat turn is done, None = off
        self._react = react                    # (expression) -> None: the character reacts outside an answer, e.g. shocked after a minus (REQ-CHV-006); None = no character
        self._reputable = reputable            # a source with at least this trust is reputable (owner 2026-10-27: a fact has at least one reputable source)
        self._lock = threading.RLock()
        self._queue = collections.deque()
        self._running = False
        self._current = None
        self._stop = threading.Event()
        self._stop_next = False                       # a stop that came before the worker took the first message
        self._unpaused = threading.Event()
        self._unpaused.set()
        self._hits = collections.defaultdict(collections.deque)
        self._commands = {c["command"] for c in COMMANDS}
        self._message_id = None          # the answer in progress: pipeline events belong to it
        self._pipeline = []
        self._steps = []                            # the steps of every answer, kept for its account (D-138); _pipeline is only what the block shows
        self._sources = []
        self._show_pipeline = False

    # --- state -----------------------------------------------------------------------------------
    def is_command(self, text):
        return text.strip().lower() in self._commands

    def status(self):
        model, profile = self._model_info()
        mood = self.mood.status()
        with self._lock:
            speaking = self._speak_pending > 0            # a repeat that runs or waits owns the stop button, also over a running answer (REQ-CHA-035)
            return {"busy": self._running or speaking, "activity": "speaking" if speaking else mood["activity"] or "idle", "model": model, "profile": profile,
                    "queue": len(self._queue), "mood": mood}

    def publish_status(self):
        self._emit("chat_status", self.status())

    def set_activity(self, activity):
        if self.mood.set_activity(activity):
            self.publish_status()

    def greet(self):
        """a user's page connected (REQ-CHA-009): she holds the mood of the situation greeting and the pages hear it; an answer in progress is never
        broken off for it; returns whether the mood changed"""
        with self._lock:
            if self._running:
                return False
        if self.mood.enter("greeting"):
            self.publish_status()
            return True
        return False

    # --- the page sends -------------------------------------------------------------------------------
    def _rate_limited(self, key):
        if not self._rate_count:
            return False
        now = self._clock()
        hits = self._hits[key]
        while hits and now - hits[0] > self._rate_window:
            hits.popleft()
        if len(hits) >= self._rate_count:
            return True
        hits.append(now)
        return False

    def author(self):
        """the account that wrote the message whose exchange runs now, "page" without an account: the user of the run events of a chat (REQ-LOG-001, D-129)"""
        return self._author or "page"

    def send(self, text, client_id=None, sender="page", author=None):
        """accepts a message; returns the acknowledgement for the page: {"ok", "message" | "error", "queued"}.
        sender is the key of the rate limit (a connection or an account); author the account that wrote it, stored as the `sender` of the message (IF-101)"""
        text = normalize_text(text)
        if not text:
            return {"ok": False, "error": "The message is empty.", "code": "empty_text"}
        if len(text) > MAX_LENGTH:
            return {"ok": False, "error": "The message is too long (at most %d characters)." % MAX_LENGTH, "code": "empty_text"}
        if self._rate_limited(sender):
            return {"ok": False, "error": "Too many messages, please wait a moment.", "code": "rate_limited"}      # IF-101: 429 rate_limited (D-149)
        with self._lock:
            own = sum(1 for item in self._queue if author and item[2] == author)
            if self._running and (len(self._queue) >= self.queue_size or (self.user_limit and author and own >= self.user_limit)):
                return {"ok": False, "error": "MIA is busy, please wait until she has answered.", "code": "queue_full"}
            command = self.is_command(text)
            given = re.fullmatch(r"/(\w+)(?:\s+(.*))?", text.strip(), re.S)
            if given and given.group(1).lower() in self._argument_commands:
                try:
                    answer = self._argument_commands[given.group(1).lower()]((given.group(2) or "").strip())
                except ValueError as exc:
                    answer = str(exc)
                self.note(answer, command=text.strip())
                return {"ok": True, "message": None, "queued": False, "command": True, "id": None, "position": 0}
            try:
                parsed = self._tasks.parse(text, self._skill_options)
            except TaskCommandError as exc:
                return {"ok": False, "error": str(exc), "code": "invalid_command"}
            gone = re.match(r"/(\w+)", text.strip())
            if parsed is None and gone and gone.group(1).lower() in self._unavailable:
                return {"ok": False, "error": "%s is not available." % gone.group(1).capitalize()}
            if parsed is not None and parsed["help"]:
                self.note(parsed["text"], command=text.strip())
                return {"ok": True, "message": None, "queued": False, "command": True, "id": None, "position": 0}
            task, argument, options = (parsed["task"], parsed["argument"], parsed["options"]) if parsed else (None, None, None)
            waiter = self._waiter
            if waiter is not None and not command and task is None and (not waiter["author"] or author == waiter["author"]):
                fields = dict(({"client_id": client_id} if client_id else {}), **({"sender": author} if author else {}))
                record = self.log.append("user", text, **fields)             # the reply to a question of the review is a message like any other, but it is not queued behind the review
                self._emit("chat_message", record)
                waiter["replies"].put(text)
                if self._observer is not None:
                    self._observer.answer(text)
                return {"ok": True, "message": record, "queued": False, "command": False, "id": record["id"], "position": 0}
            record = None
            if not command:
                fields = dict(({"client_id": client_id} if client_id else {}), **({"sender": author} if author else {}))
                record = self.log.append("user", text, **fields)
                self._emit("chat_message", record)
            queued = self._running
            self._queue.append(("command" if command else task if task is not None else "chat", argument if task is not None else text, author, author, record["id"] if record else None, options))
            position = len(self._queue)
            self._start_worker()
        self.publish_status()
        if parsed is not None and parsed["name"] != parsed["task"]:
            self.note("/%s is now called /%s; the old name still works." % (parsed["name"], parsed["task"]))
        return {"ok": True, "message": record, "queued": queued, "command": command, "id": record["id"] if record else None, "position": position}

    def stop(self):
        """stops the running answer (the text received so far stays) and any spoken-again playback; True only when an answer was stopped (IF-201: nothing running is stopped false)"""
        with self._lock:
            kind = self._current or (self._queue[0][0] if self._queue else None)
            running = self._running and kind not in (None, "command")
            if running and self._current is None:
                self._stop_next = True                # the worker has not taken the message yet: it would clear the stop (REQ-CHA-004)
            speaking = self._speak_pending > 0
            if speaking:
                self._speak_generation += 1           # ends the spoken-again playbacks that run or wait; with none, nothing is left set (REQ-CHA-032)
        if running:
            self._stop.set()
            self._unpaused.set()                      # a paused task wakes up and sees the stop
        return running

    def _emit_status(self, event, payload):
        """task_status with what the Skill run view reads: skill, start, phases and the state of the run, `reason` after a failure or a stop (IF-101 v16)"""
        run = payload.get("id") if isinstance(payload, dict) else None       # read before the try: the log line must not be able to raise
        try:
            record = self._recorder.record(payload["id"]) if event == "task_status" and self._recorder is not None else None
        except Exception as exc:                                 # a storage error must not reach the skill through its monitor (REQ-WFM-136), but it is not hidden either
            logger.error("The run record for the status of %s could not be read: %s", run, exc)
            record = None
        if record is not None:
            state = record["state"] if payload["done"] else "paused" if payload["paused"] else "running"
            payload = dict(payload, skill={"id": record["skill"], "version": record["version"]}, started=record["started"], phases=record["phases"], state=state,
                           **({"reason": record["reason"]} if state in ("failed", "stopped") and "reason" in record else {}))
        self._emit(event, payload)

    def shown_run(self, account):
        """the run record the Skill run view draws for the account, None before any run (IF-101 v16)"""
        run = self._recorder.shown(account) if self._recorder is not None else None
        return self._recorder.record(run) if run else None

    def skill_run(self, account, run):
        record = self._recorder.record(run, account) if self._recorder is not None else None
        if record is None:
            raise ChatError("not_found")
        return record

    def _file_putter(self, task, message_id):
        def put(name, data):
            if self._files is None:
                raise RuntimeError("no files volume is configured")
            info = self._files.put(name, data, task=task, message_id=message_id, account=self._author)
            self._task_files.append(info["name"])
            if self._observer is not None:
                self._observer.file(info["name"])
            self._emit("files_changed", {"name": info["name"], "task": task})
            return info["name"]
        return put

    def _keep_report(self, task, message_id, argument, created, outcome, reason, result, own):
        """REQ-WFM-139: the run report of every task run goes into the files volume and its name into the run record; None where the volume cannot take it (the run and its answer are never lost for it)"""
        if self._files is None or self._recorder is None:
            return None
        try:
            text = run_report.compose(outcome, reason, own=own, result=result, record=self._recorder.record(message_id))
            return self._file_putter(task, message_id)(run_report.report_name(task, created[:10], argument), text)
        except Exception as exc:
            logger.warning("The report of the run %s could not be stored: %s", message_id, exc)
            return None

    def _report_saver(self, entry, message_id, model):
        def save(question, report):
            if self._votes is None:
                raise RuntimeError("no storage is configured")
            self._votes.put("reports", message_id, {"task": entry.id, "skill": entry.id, "skill_version": entry.version, "question": question, "account": self._author or "page",
                                                    "model_pin": model or "unknown", "report": report}, self._author or "page")
        return save

    def _stopped(self):
        """should_stop for a task: waits here while the task is paused (so it starts no new step), then says whether it was stopped"""
        while not self._unpaused.wait(0.1):
            if self._stop.is_set():
                break
        return self._stop.is_set()

    def pause(self):
        """pauses the running task: it starts no new step (its should_stop() waits) and its time stops (REQ-WFM-033); False when no task runs"""
        with self._lock:
            monitor = self._monitor
        if monitor is None or monitor.paused:
            return False
        self._unpaused.clear()
        monitor.pause()
        return True

    def resume(self):
        with self._lock:
            monitor = self._monitor
        if monitor is None or not monitor.paused:
            return False
        monitor.resume()
        self._unpaused.set()
        return True

    def commands(self):
        """the commands for the page: the fixed ones and one for each task of the registry"""
        tasks = self._tasks.commands()
        ids = {c["command"].strip() for c in tasks}
        return [c for c in COMMANDS if c["command"].strip() not in ids] + tasks

    # --- operations on answers and votes (IF-201 v1) --------------------------------------------------------
    def _find(self, message_id):
        before = None
        while True:
            records, older = self.log.history(before=before, limit=MAX_PAGE)
            for record in records:
                if record["id"] == message_id:
                    return record
            if not older:
                return None
            before = records[0]["id"]

    def _answer(self, message_id):
        record = self._find(message_id)
        if record is None or record["role"] != "assistant":
            raise ChatError("not_found")
        return record

    def regenerate(self, account, message_id):
        """a new try for the last answer, queued like a message; the old answer stays and the question is not stored again"""
        record = self._find(message_id)
        if record is None:
            raise ChatError("not_found")
        if record["role"] != "assistant" or self.log.last("assistant")["id"] != record["id"]:
            raise ChatError("not_the_last_answer")
        records = self.log.history(before=record["id"], limit=MAX_PAGE)[0]
        asked = next((m for m in reversed(records) if m["role"] == "user"), None)
        if asked is None:
            raise ChatError("not_found")
        with self._lock:
            own = sum(1 for item in self._queue if item[2] == account)
            if self._running and (len(self._queue) >= self.queue_size or (self.user_limit and own >= self.user_limit)):
                raise ChatError("queue_full")
            self._queue.append(("chat", asked["text"], account, asked.get("sender"), None, None))        # the answer names who asked, not who clicked
            position = len(self._queue)
            self._start_worker()
        self.publish_status()
        return {"position": position, "asked": asked["id"]}

    def speak_again(self, message_id):
        """one audio_chunk per sentence of any answer; the page that owns the voice plays them"""
        record = self._answer(message_id)
        return {"sentences": self._voice(record["id"], record["text"])}

    def _voice(self, message_id, text):
        """the sentences of a message go to the page as audio_chunk events and, where a voice route exists, to the voice; returns their number"""
        sentences = [s for s in SENTENCE_END.split(speech_text(text)) if s]
        for index, sentence in enumerate(sentences):
            self._emit("audio_chunk", {"id": message_id, "index": index, "sentence": sentence})
        if self._speak is not None and sentences:
            with self._lock:
                self._speak_pending += 1
                generation = self._speak_generation
                takes_status = self._speak_pending == 1 and not self._running      # a running answer has its own status
                if takes_status:
                    self._speak_before = (self.mood.status()["activity"],)
            if takes_status:
                self.mood.set_activity("speaking")
            self.publish_status()                                  # busy and speaking: the page offers its stop button (REQ-CHA-035)
            self._spawn(lambda: self._play_again(sentences, generation))      # the request must not wait until the speech has ended
        return len(sentences)

    def _play_again(self, sentences, generation):
        """hands the sentences one by one to the voice route, after any playback that is still running (REQ-CHA-030, 031, 034); a stop since the
        request ends it (REQ-CHA-032); a route that fails is logged once and the rest is dropped: the chat goes on without voice (REQ-CHA-033)"""
        stopped = lambda: self._speak_generation != generation
        try:
            with self._speak_lock:
                for sentence in sentences:
                    if stopped():
                        return
                    try:
                        self._speak(sentence, stopped)
                    except Exception as exc:
                        logger.error("Speak again: the voice route failed: %s", exc)
                        return
        finally:
            with self._lock:
                self._speak_pending -= 1
                before = self._speak_before if self._speak_pending == 0 and not self._running else None
                if self._speak_pending == 0:
                    self._speak_before = None
            if before is not None:
                self.mood.set_activity(before[0])                  # as it was before; an answer that has started keeps its own (REQ-CHA-036)
            self.publish_status()

    def account(self, message_id):
        """the plain steps kept with the answer, in order; the domain events of the run log (kind "event") are no steps. Answers kept before D-138 have
        their steps only in `pipeline` (and only when a block was shown)"""
        record = self._answer(message_id)
        plain = [e["plain"] for e in record.get("steps") or record.get("pipeline", []) if e.get("kind") != "event" and e.get("plain")]
        return [{"seq": i, "plain": text} for i, text in enumerate(plain or ["No steps were kept for this answer."], 1)]

    def vote(self, account, subject, category, value):
        """a plus or a minus, kept with user, time, subject and category (REQ-CHA-015); the score event follows"""
        if category not in self._votes.categories():     # IF-102 names the categories (D-162); N-2 imports nothing of N-3's tables
            raise ChatError("invalid_vote", "category")
        if type(value) is not int or value not in (1, -1):      # a bool or a float equal to 1 is no vote value (D-161)
            raise ChatError("invalid_vote", "value")
        record = self._answer(subject) if category == "answer_quality" else None
        if category == "character_behaviour" and self._behaviours is not None and subject not in self._behaviours():
            raise ChatError("invalid_vote", "subject")
        created = datetime.datetime.fromtimestamp(self._wall_clock(), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        # one record per user, category and subject: a repeated click or a changed mind is a new version of it, not a second vote
        self._votes.put("votes", "%s|%s|%s" % (account, category, subject), {"user": account, "subject": subject, "category": category, "value": value, "created": created}, account)
        if record is not None and value == -1 and self.is_fact(record):
            self._open_case(record, account, created)
        if category == "character_behaviour" and self._behaviours is not None:
            self._keep_counter(subject, account)
        score = self.score()
        self._emit("score", score)
        self.mood.set_score(score["overall"])          # the feedback shifts the general mood (REQ-CHA-010)
        self.publish_status()
        if value == -1 and self._react is not None:
            try:
                self._react("shocked")                 # every minus hurts her a little (REQ-CHV-006, D-143); the vote is kept even if the character cannot react
            except Exception:
                pass
        return {"stored": True, "score": score}

    # --- tasks and memos read back from their records (REQ-CHA-019) ---------------------------------------------------
    def _item(self, kind, item_id):
        if kind not in RECITED:
            raise ChatError("not_found")
        try:
            return self._votes.get(kind, item_id)["doc"]
        except StorageError:
            raise ChatError("not_found")

    def recite(self, kind, item_id):
        """the text of a task or memo exactly as stored: code reads it, the model is never asked (FR-28)"""
        return {"id": item_id, "kind": kind, "text": self._item(kind, item_id)["text"]}

    def recite_all(self, kind):
        """every task or memo as a message of its own, oldest first; returns how many"""
        if kind not in RECITED:
            raise ChatError("not_found")
        ids = sorted(self._votes.ids(kind))
        for item_id in ids:
            self.post_assistant(self._item(kind, item_id)["text"])
        return len(ids)

    def recite_due(self):
        """says the text of every task that has fallen due (field `due`, ISO time) once and marks it `recited`; returns how many. Called by the time check."""
        now = datetime.datetime.fromtimestamp(self._wall_clock(), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        count = 0
        for item_id in sorted(self._votes.ids("tasks")):
            doc = self._item("tasks", item_id)
            if isinstance(doc.get("due"), str) and doc["due"] <= now and not doc.get("recited"):
                self.post_assistant(doc["text"], auto=True)
                self._votes.put("tasks", item_id, dict(doc, recited=now), "MIA")          # after the message: a crash in between says it twice, never not at all
                count += 1
        return count

    # --- a minus on a fact, adaptation, counters (REQ-CHA-016 to -018) ----------------------------------------------
    def note_sources(self, sources):
        """the sources behind the answer in progress, [{"url", "trust"}], reported by the lookup skill; kept with the answer"""
        with self._lock:
            if self._message_id is not None:
                self._sources = [dict(source) for source in sources]

    def is_fact(self, record):
        """an answer is factual when at least one of its sources is reputable; it can still be wrong, but it has a source"""
        return any(isinstance(s, dict) and s.get("trust", 0) >= self._reputable for s in record.get("sources") or [])

    def _open_case(self, record, account, created):
        """a proposed benchmark case, one per answer; the answer itself stays as it is. A person labels it later (the eval rules)."""
        asked = None
        for message in reversed(self.log.history(before=record["id"], limit=MAX_PAGE)[0]):
            if message["role"] == "user":
                asked = message["text"]
                break
        try:
            case = self._votes.get("cases", record["id"])["doc"]
        except StorageError:
            case = {"question": asked or "", "answer": record["text"], "sources": record.get("sources", []), "status": "proposed", "created": created, "voters": []}
        if account not in case["voters"]:
            case["voters"].append(account)
        self._votes.put("cases", record["id"], case, account)

    def _names(self):
        return list(self._behaviours()) if self._behaviours is not None else []

    def _state(self, name):
        """net, votes and chance of a behaviour, counted from the votes since its last reset (a vote of the same second as the reset counts as before it)"""
        try:
            reset_at = self._votes.get("behaviours", name)["doc"].get("reset_at")
        except StorageError:
            reset_at = None
        values = []
        for vote_id in self._votes.ids("votes"):
            vote = self._votes.get("votes", vote_id)["doc"]
            if vote["category"] == "character_behaviour" and vote["subject"] == name and (reset_at is None or vote["created"] > reset_at):
                values.append(vote["value"])
        return {"net": sum(values), "votes": len(values), "chance": show_chance(sum(values)), "reset_at": reset_at}

    def _keep_counter(self, name, author):
        state = self._state(name)
        self._votes.put("behaviours", name, {"name": name, "net": state["net"], "votes": state["votes"], "reset_at": state["reset_at"]}, author)

    def counters(self):
        """the adaptation counters of every behaviour of the list, for every user to see"""
        return {name: self._state(name) for name in self._names()}

    def reset_counter(self, account, name):
        """back to the default rate; the votes stay in the table, only those after the reset count"""
        if name not in self._names():
            raise ChatError("not_found")
        now = datetime.datetime.fromtimestamp(self._wall_clock(), datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self._votes.put("behaviours", name, {"name": name, "net": 0, "votes": 0, "reset_at": now}, account)
        self._emit("counters_changed", {"name": name, "author": account})
        return self._state(name)

    def show_behaviour(self, name, rng=random.random):
        """one opportunity to show a behaviour: True if it is shown. What is not on the list (a fact, a safety check) is always shown."""
        if name not in self._names():
            return True
        try:
            net = self._votes.get("behaviours", name)["doc"]["net"]            # the kept counter: an opportunity must not count all votes again
        except StorageError:
            net = 0
        return rng() < show_chance(net)

    def score(self):
        """sums per category and overall, and the same per ISO week of the vote (oldest first, only weeks with a vote)"""
        names = self._votes.categories()

        def sums(votes):
            categories = {c: sum(v["value"] for v in votes if v["category"] == c) for c in names}
            return {"overall": sum(categories.values()), "categories": categories}
        votes = [self._votes.get("votes", i)["doc"] for i in self._votes.ids("votes")]
        weeks = {}
        for vote in votes:
            year, week, _ = datetime.datetime.strptime(vote["created"], "%Y-%m-%dT%H:%M:%SZ").isocalendar()
            weeks.setdefault("%d-W%02d" % (year, week), []).append(vote)
        return dict(sums(votes), votes=len(votes), series=[dict(week=name, **sums(group)) for name, group in sorted(weeks.items())])

    # --- the steps of the pipeline behind an answer --------------------------------------------------------------
    def pipeline_event(self, event):
        """an event of the pipeline runner (pipeline.py); shown in the status block of the answer when the skill wants one, and kept in the log record"""
        if event.get("kind") == "event":
            return                              # domain events (events.py) belong to the run log; the block shows the steps
        with self._lock:
            message_id = self._message_id
            if message_id is None:
                return
            if event.get("kind") == "run_start":
                self._show_pipeline = bool((event.get("payload") or {}).get("show"))
            if event.get("plain"):
                self._steps.append({"kind": event.get("kind"), "plain": event["plain"]})
            if self._late:
                if self._monitor is not None and event.get("plain"):
                    self._monitor.update(phase=event["plain"])          # the progress of a task with a card is the card, not a message
                return
            if not self._show_pipeline:
                return
            self._pipeline.append(event)
        self._emit("chat_pipeline", {"id": message_id, "event": event})

    # --- messages that do not come from the page -----------------------------------------------------------
    def note(self, text, **fields):
        record = self.log.append("system", text, markdown=False, **fields)
        self._emit("chat_message", record)
        return record

    def skill_turn(self, account, run, kind, payload):
        """IF-201 v3 (A-142, A-156): one turn of a skill run as a message of MIA. `question` is the text of the skill as it is; `done`, `failed` and `stopped` are worded by the digest step in
        persona and repaired like every answer (REQ-CHA-043, 044, 047, 057, 060); the end messages end with the link to the run, added by code (REQ-CHA-056). Every message is a record with
        `skill_run` and `kind`, an event chat_message and goes to speech once (REQ-CHA-045). A `phase` is no chat message, it stays in the run status (REQ-CHA-041): returns {"id": None}.
        A-158 (IF-201 v4): `phase`, `start` and `answered` give the status line of the run (event chat_run_status, REQ-CHA-068), a question the line `waiting for your answer` (REQ-CHA-070), an end message clears it first (REQ-CHA-069)."""
        if kind not in SKILL_TURN_KINDS:
            raise ChatError("invalid_kind")
        if kind in ("phase", "start", "answered"):
            self._phase_line(run, kind, payload)
            return {"id": None}
        text, spoken = self._turn_text(run, kind, payload)
        if kind in ("done", "failed", "stopped"):
            self._clear_line(run)                                              # the line goes before the end message, which is then the last thing in the chat (REQ-CHA-069)
        record = self.post_assistant(text, skill_run=run, kind=kind)
        self._voice(record["id"], spoken)
        if kind == "question" and self._line_known(run):
            self._send_line(run, WAITING_LINE)      # REQ-CHA-070; a question after the end of the run leaves no line
        return {"id": record["id"]}

    def _line_known(self, run):
        """a run that shows a line or is the run of the service now; a late question of an ended run is not"""
        with self._line_lock:
            return run in self._lines or (self._observer is not None and self._observer.run == run)

    def _send_line(self, run, text):
        """the event of the status line; a failing emit is logged and never stops the run, its question or its end (the line is a convenience, A-158 F-05)"""
        try:
            self._emit("chat_run_status", {"run": run, "text": text})
        except Exception as exc:
            logger.warning("status line of run %s: %s", run, exc)

    def _clear_line(self, run):
        with self._line_lock:
            self._lines.pop(run, None)
        self._send_line(run, None)      # sent also when no line was shown: the page then has nothing to remove, and a lost line cannot stay

    def _phase_line(self, run, kind, payload):
        """the status line of a run (A-158, REQ-CHA-068, 071): an event, no record, no history, no speech. A declared phase that changed gives its name; `start` gives `working` for a run
        without declared phases; `answered` shows the phase line again."""
        try:
            phases = self._phases_of(run)
        except Exception as exc:                                       # the manifest lookup is a convenience here too (F-05)
            logger.warning("phases of run %s: %s", run, exc)
            return
        with self._line_lock:
            if kind == "phase":
                if payload not in phases or self._lines.get(run) == payload:
                    return
                self._lines[run] = payload
            elif kind == "start":
                if phases:
                    return
                self._lines[run] = GENERIC_LINE
            else:
                self._lines.setdefault(run, GENERIC_LINE)
            text = self._lines[run]
        self._send_line(run, text)

    def has_end_messages(self):
        """True where a skill run ends with a message of the Chat agent, so the skill must not speak its result itself (REQ-CHA-067)"""
        return self._recorder is not None and self._digest is not None

    def _phases_of(self, run):
        """the phases a run may tell: those of `declared_phases` where the service has it, else those of the entry of the running skill (REQ-WFM-039)"""
        return self._declared_phases(run) if self._declared_phases else self.run_phases(run)

    def run_phases(self, run):
        """the phases that the skill of a run declares (REQ-WFM-039); () for a run that is not known"""
        return self._run_phases.get(run, ())

    def _turn_text(self, run, kind, payload):
        """(text, spoken text) of one turn: the wording of the digest step, repaired and cleaned, with the link of the run added by code at the end messages. It never raises: a failing
        cleaning leaves a plain sentence, so that a run always ends in the chat (REQ-CHA-064, 066)"""
        if kind == "question":
            return payload, payload
        try:
            text = clean_model_text(self._repaired(self._worded(kind, payload)))      # a link in the model text is not the link, in no message of a run (REQ-CHA-066): cut off
        except Exception as exc:
            logger.error("The cleaning of a skill message failed: %s", exc)
            text = {"done": "The run is done.", "failed": "The run failed.", "stopped": "The run was stopped."}[kind]
        spoken = text
        if kind in ("done", "failed", "stopped"):
            text = FENCE_RUN.sub(lambda m: "".join("\\" + c for c in m.group(0)), text).rstrip()      # no code fence can open and swallow the link (REQ-CHA-056)
            separator = "\n\n" if RISKY_END.search(text) else " "                  # an indented code line or a table row would take the link into itself
            text += separator + "[Open in the Skill run view](#run=%s)" % quote(str(run), safe="")      # the real one, added by code (REQ-CHA-056)
        return text, spoken

    def _worded(self, kind, payload):
        """the wording of the digest step; a step that is missing or fails leaves a plain sentence that invents nothing, so that the user still hears how the run ended"""
        try:
            if self._digest is not None:
                if kind == "done":      # a stop during the summary ends it (REQ-CHA-075); the messages of a failed or stopped run are worded although the stop flag is set (REQ-CHA-044)
                    return self._digest.summary(payload, should_stop=self._stop.is_set)
                return {"failed": self._digest.failure, "stopped": self._digest.stopped}[kind](payload)
        except Exception as exc:
            if getattr(exc, "by_user", False):
                logger.info("The user stopped the run while its end message was made: the plain sentence stands")
            else:
                logger.error("The digest step failed for a %s message: %s", kind, exc)
        return {"done": "The run is done.", "failed": "The run failed: %s" % payload, "stopped": "The run was stopped (%s)." % payload}[kind]

    def _repaired(self, text):
        try:
            return self._repair(text) if self._repair is not None else text
        except Exception as exc:                                  # a repair that fails leaves the text as the step worded it: the run still ends in the chat
            logger.error("The repair of a skill message failed: %s", exc)
            return text

    def model_history(self):
        """the messages of skill runs that the next chat turn sends to the chat model, [{"role", "text"}] in the order of the chat (REQ-CHA-046, 059): per run its questions, the answers that
        follow them and the end message; never a status message and never the full result (it is not in the chat). The ordinary exchange is the memory of
        the Communicator and not part of this list. Unspecified: only the last three runs, so that the history stays small."""
        records = self.log.history(limit=MAX_PAGE)[0]
        runs = list(dict.fromkeys(r["skill_run"] for r in records if r.get("skill_run")))[-SKILL_RUNS_IN_HISTORY:]
        history, after_question = [], False
        for record in records:
            run = record.get("skill_run")
            if run is None:
                if record["role"] == "user" and after_question:      # the first user message after a question is its answer (the waiter takes it)
                    history.append({"role": "user", "text": record["text"]})
                after_question = False
                continue
            kind = record.get("kind")
            after_question = kind == "question" and run in runs
            if run in runs:
                history.append({"role": "assistant", "text": record["text"]})
        return history

    def post_assistant(self, text, emotion=None, auto=False, **fields):
        """a finished message of MIA that was not an answer to the page (the hourly time check, ...)"""
        record = self.log.append("assistant", text, emotion=emotion, auto=auto, model=self._model_info()[0], **fields)
        self._emit("chat_message", record)
        if emotion and self.mood.set_emotion(emotion):
            self.publish_status()
        return record

    def ask(self, text):
        """a question of a running review: posts it as a message of MIA and waits for the next message of the same account (send() hands it over); None when the run is stopped or
        nothing came in review_timeout seconds"""
        waiter = {"author": self._author, "replies": queue.Queue()}
        with self._lock:
            self._waiter = waiter
        try:
            if self._observer is not None:
                self.skill_turn(self._author or "page", self._observer.run, "question", text)       # a question of a run is a message of MIA with kind and speech (REQ-CHA-040, 045)
            else:
                self.post_assistant(text)
        except Exception:
            with self._lock:
                self._waiter = None                      # a question that was not shown has no answer to wait for: the next message is not swallowed
            raise
        self.set_activity("waiting")
        monitor = self._monitor
        if monitor is not None:
            monitor.begin_wait()                          # the time the user needs to answer is not work time of the task
        reply, end = None, self._clock() + self._review_timeout
        try:
            while reply is None and not self._stop.is_set() and self._clock() < end:
                try:
                    reply = waiter["replies"].get(timeout=0.1)
                except queue.Empty:
                    pass
        finally:
            with self._lock:
                self._waiter = None
            if monitor is not None:
                monitor.end_wait()
            self.set_activity("thinking")
        if self._observer is not None and not self._stop.is_set():
            self._phase_line(self._observer.run, "answered", reply)       # A-158: the phase line again after the answer or after the timeout (REQ-CHA-070, F-03)
        return reply

    # --- background work ------------------------------------------------------------------------------
    def _start_worker(self):
        if self._running:
            return
        self._running = True
        self._spawn(self._work)

    def _work(self):
        while True:
            with self._lock:
                if not self._queue:
                    self._running = False
                    self._current = None
                    break
                kind, text, _author, speaker, message_id, options = self._queue.popleft()
                self._current, self._author = kind, _author
                if not self._stop_next:
                    self._stop.clear()
                self._stop_next = False
            try:
                self._do_command(text) if kind == "command" else self._do_chat(text, kind, speaker, message_id, options)
            except Exception as exc:       # the worker must survive anything
                self.mood.enter("error")                   # reporting an error has its mood (REQ-CHA-009)
                self._emit("chat_error", {"message": "Something went wrong: %s" % exc})
        self.publish_status()

    def _do_command(self, text):
        command = text.strip().lower()
        if command in RECITED_BY_COMMAND:
            kind = RECITED_BY_COMMAND[command]
            if not self.recite_all(kind):
                self.note("No %s are stored." % kind, command=command)
            return
        if command in ("/dream!", "/goodnight!"):
            self.set_activity("dreaming")
        try:
            result = self._run_command(command) if self._run_command else None
        finally:
            self.set_activity(None)
        self.note(result or "Command %s done." % command, command=command)

    def _do_chat(self, text, task="chat", speaker=None, user_message_id=None, options=None):
        message_id = self.log.new_id()
        created = utc_now()
        entry = self._tasks.get(task) if task != "chat" else None
        turns = entry is not None and self._recorder is not None and self._digest is not None        # G-V3.CHAT T-06: the chat holds the questions, status messages and one summary of a run, never its result
        late = entry is not None and ("ask" in entry.needs or turns)            # REQ-WFM-036: the result of a task that asks questions is the newest message, its progress is the status card
        with self._lock:
            self._message_id, self._pipeline, self._sources, self._show_pipeline, self._late, self._task_files = message_id, [], [], False, late, []
            self._steps = []
        model = self._model_info()[0]
        if entry is not None:
            self.set_activity("thinking")
            if self._prepare_task is not None:
                try:
                    options = self._prepare_task(entry, dict(options or {}), self.ask)
                except Exception as exc:
                    self.note("Could not prepare /%s: %s" % (task, exc))
            self._run_phases[message_id] = entry.phases
            self._monitor = TaskMonitor(self._emit_status, message_id, task, mode="slice" if (options or {}).get("slice") else "run")
            if self._recorder is not None:
                self._observer = SkillRunObserver(self._recorder, message_id, task, entry.version, self._author or "page",
                                                 phases=self._phases_of(message_id), on_phase=lambda text, run=message_id: self._phase_line(run, "phase", text))
                self._observer.start()
                self._phase_line(message_id, "start", "")                 # A-158: `working` for a run without declared phases
                self._monitor.observer = self._observer
            self._monitor.update(phase="starting")
        starter = {"id": message_id, "role": "assistant", "created": created, **({"task": task} if task != "chat" else {}), **({"skill_run": message_id} if self._observer is not None else {})}

        def start():
            self._emit("chat_start", starter)
            self._emit("variant", {"name": None})          # no workflow picks a character variant yet (REQ-CHV-008): the chat's variant stays
        if not late:
            start()
        self.set_activity("thinking")
        state = {"text": "", "emotion": None, "emotions": [], "last": 0.0, "first": True, "shown": "", "sent": ""}
        repairing = self._repair is not None and task == "chat"      # the answers of /lookup carry quotes: they are never changed

        def on_delta(current):
            state["text"] = current
            if late:
                return                                  # the text comes once, at the end
            if state["first"] and current:
                state["first"] = False
                self.set_activity("speaking")
            now = self._clock()
            if now - state["last"] >= DELTA_INTERVAL:
                state["last"] = now
                if not repairing:
                    state["sent"] = current
                    self._emit("chat_delta", {"id": message_id, "text": current})
                    return
                # the stream is held back to the settled part, which is repaired before the page sees it (REQ-CHA-014); only a text that continues what was shown is released
                shown = self._repair(settled(current))
                if shown and shown != state["shown"] and shown.startswith(state["shown"]):
                    state["shown"] = shown
                    self._emit("chat_delta", {"id": message_id, "text": shown})

        def on_emotion(emotion):
            state["emotions"].append(emotion)
            state["emotion"] = emotion
            if self.mood.set_emotion(emotion):
                self.publish_status()

        status, failure = "done", None
        try:
            # the model knows who writes (accounts only); the log keeps the plain text. The argument of a task is data for a tool and stays as it is
            if self._stop.is_set():
                final = None                                  # stopped before it started: the model is not asked
            elif entry is None:
                final = self._run_exchange("[%s] %s" % (speaker, text) if speaker else text, on_delta, on_emotion, self._stop.is_set)
            else:
                handed = {"ask": self.ask, "options": options or {}, "monitor": self._monitor, "files": self._file_putter(task, message_id), "reports": self._report_saver(entry, message_id, model),
                          "run_report": lambda markdown: state.update(report=str(markdown))}      # REQ-WFM-139: the skill hands over its own report, the runtime stores it
                final = entry.run(text, on_delta, on_emotion, self._stopped, **{name: handed[name] for name in entry.needs})
            if final is not None:
                state["text"] = final
            if self._stop.is_set():
                status = "stopped"
        except Exception as exc:
            status, failure = "error", str(exc)
            self.set_activity("offline")
            # a model server that is down is said in its own plain sentence, nothing before it (AC-23, D-129)
            unreachable = ModelServerUnreachableError.default_text
            self._emit("chat_error", {"id": message_id, "message": unreachable if str(exc) == unreachable else "MIA could not answer: %s" % exc})
            if entry is not None and not state["text"]:
                state["text"] = ("The /%s run failed: %s" if self._observer is not None else "/%s could not finish: %s") % (task, exc)       # a task that fails leaves a result that says why, not an empty message and a toast that can be missed
        else:
            self.set_activity(None)
        result = state["text"]                                                   # the result of the run record is the text without the links of its files
        summary = None
        if turns and self._observer is not None:
            kind = {"done": "done", "stopped": "stopped"}.get(status, "failed")
            state["text"], summary = self._turn_text(message_id, kind, result if kind == "done" else failure or "stopped by the user")      # the link is in the text already
        elif self._observer is not None and state["text"]:                       # the result links to the run: the files are listed there, not in the text (IF-101 v16)
            state["text"] += " [Open in the Skill run view](#run=%s)" % message_id
        elif self._task_files:                                                 # without run records the files are links in the result (IF-101 v8)
            state["text"] = (state["text"] + "\n\n" if state["text"] else "") + "Files: " + ", ".join("[%s](/api/files/%s)" % (n, n) for n in self._task_files)
        if self._observer is not None:
            self._clear_line(message_id)                                         # A-158, REQ-CHA-069, A-160: when the text of the end message is ready and before the message, so that the line shows the run until then and the message is the last thing in the chat
        if not late and not repairing and state["text"] != state["sent"] and (status != "stopped" or self._task_files):
            self._emit("chat_delta", {"id": message_id, "text": state["text"]})        # the last delta equals the text of chat_done, also when the throttle held it back (IF-101 chat_done)
        if repairing and state["text"]:
            state["text"] = self._repair(state["text"])                 # the whole answer, silently; the last delta equals the text of chat_done
            if state["text"] != state["shown"]:
                self._emit("chat_delta", {"id": message_id, "text": state["text"]})
        if late:
            start()
            if state["text"]:
                self._emit("chat_delta", {"id": message_id, "text": state["text"]})
        sentences = [x for x in SENTENCE_END.split(speech_text(state["text"])) if x] if status == "done" and task == "chat" else []
        for index, sentence in enumerate(sentences):          # the text of the voice, one per sentence; the audio is the page's (IF-101 audio_chunk, REQ-VOI-001)
            self._emit("audio_chunk", {"id": message_id, "index": index, "sentence": sentence})
        extra = {"emotions": state["emotions"]} if len(state["emotions"]) > 1 else {}
        if task != "chat":
            extra["task"] = task
        if self._observer is not None:
            extra["skill_run"] = message_id                  # the link from the message to its run survives a reload (IF-101 v16)
            if turns:
                extra["kind"] = kind
        with self._lock:
            shown, kept, sources, self._message_id, self._late = self._pipeline, self._steps, self._sources, None, False
        if shown:
            extra["pipeline"] = shown
        if kept:
            extra["steps"] = kept                     # the account of the answer, also when no block was shown (D-138)
        if sources:
            extra["sources"] = sources
        record = self.log.append("assistant", state["text"], id=message_id, created=created, emotion=state["emotion"],
                                 status=status, model=model, **extra)
        self._emit("chat_done", {"id": message_id, "text": record["text"], "emotion": record["emotion"], "status": status, **({"files": list(self._task_files)} if self._task_files else {}), **({"skill_run": message_id} if self._observer is not None else {})})
        if summary is not None:
            self._voice(message_id, summary)
        if self._observer is not None:
            outcome = {"done": "done", "stopped": "stopped"}.get(status, "failed")
            reason = failure if status == "error" else "stopped by the user" if status == "stopped" else None
            report = self._keep_report(task, message_id, text, created, outcome, reason, result, state.get("report"))
            self._observer.end(outcome, reason=reason, result=result, report=report)
            self._observer = None
            self._run_phases.pop(message_id, None)               # the run is over: its phases need no memory (F-13)
        if self._monitor is not None:
            self._monitor.finish()                      # the card keeps the final figures
            self._monitor = None
        self._unpaused.set()
        if self._remember is not None and task == "chat" and status == "done" and user_message_id:
            try:
                self._remember(speaker or "page", user_message_id, text)       # after the answer is out: the page never waits for the memory; a failing memory costs nothing else
            except Exception:
                pass
