"""Mock of IF-409 v1, the model access of the core (protected, A-321). Complexity 3: a scripted model with usage counts, profiles and the turn queue (a chat call
before a background call, the oldest first). Fidelity: no server, no tokens, replies come from a list; the real model's quality is decided by evals."""
import collections
import threading

KINDS = ("chat", "background")
UNREACHABLE = "I can't reach my brain right now."


class ModelServerUnreachable(Exception):
    def __init__(self):
        super().__init__(UNREACHABLE)


class Profiles:
    def __init__(self, table=None, current="light"):
        self._table = dict(table or {"light": ("light-model", {"temperature": 0}), "full": ("full-model", {"temperature": 0}),
                                     "tiny": ("tiny-model", {})})
        self._current = current

    def lookup(self, profile):
        return self._table.get(profile)

    def current(self):
        return self._table[self._current]

    def switch(self, profile):
        if profile not in self._table:
            raise ValueError("unknown profile: %s" % (profile,))
        self._current = profile


class Turns:
    def __init__(self):
        self._cond = threading.Condition()
        self._queues = {kind: collections.deque() for kind in KINDS}
        self._tickets, self._holder, self._depth, self._count = None, None, 0, 0

    def waiting(self):
        with self._cond:
            return {kind: len(queue) for kind, queue in self._queues.items()}

    def _next(self):
        return next((queue[0] for queue in (self._queues[k] for k in KINDS) if queue), None)

    def acquire(self, kind):
        me = threading.get_ident()
        with self._cond:
            if self._holder == me:
                self._depth += 1
                return
            self._count += 1
            ticket = self._count
            self._queues[kind].append(ticket)
            while self._holder is not None or self._next() != ticket:
                self._cond.wait()
            self._queues[kind].popleft()
            self._holder, self._depth = me, 1

    def release(self):
        with self._cond:
            self._depth -= 1
            if self._depth == 0:
                self._holder = None
                self._cond.notify_all()


class ModelAccessMock:
    def __init__(self, replies=None, unreachable=False):
        self.replies, self.unreachable, self.calls = list(replies or ["scripted reply"]), unreachable, []
        self.profiles, self.turns = Profiles(), Turns()

    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        return self.chat_with_usage(messages, schema, model, profile, options)[0]

    def chat_with_usage(self, messages, schema=None, model=None, profile=None, options=None):
        if self.unreachable:
            raise ModelServerUnreachable()
        name, base = self.profiles.current()
        if model:
            name = model
        elif profile and profile != "current" and self.profiles.lookup(profile):
            name, base = self.profiles.lookup(profile)
        merged = {**(base or {}), **(options or {})}
        self.calls.append({"model": name, "options": merged, "messages": messages, "schema": schema})
        text = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        return text, {"tokens_in": sum(len(str(m)) // 4 + 1 for m in messages), "tokens_out": len(text) // 4 + 1}
