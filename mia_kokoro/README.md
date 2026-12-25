# mia_kokoro

The core of an agent: skills and pipelines, a runner with a run log, graphs with versions and rules, context graphs built from documents, a harness for
evaluations, a toolbox of transforms with trust, a store (files or PostgreSQL) and, optionally, the HTTP routes of the graph pages. It runs in your
process. It has no user accounts, no web server, no pages and no persona: those are the agent's.

Every `python` block below is an example. The blocks run in order in one interpreter (names carry over), in an empty folder, with a scripted model and no
network. The `output` block after each one is what it prints.

## Set-up

You need Python 3.12 and the packages of `requirements-core.txt` (Flask only for the web routes, `ollama` only if you hand in no model, `psycopg` only for
the database store).

Install it from a copy of its folder (`pip install <folder>`) or from the source archive of one commit; `mia_kokoro.core_commit()` then names that
commit (None for a folder that is not installed). Inside a checkout you can also put the folder that holds `mia_kokoro` on the import path.

One call builds everything:

    services = kokoro_setup.build(settings, model=..., tables=[...], parts=[...], access=...)

All arguments are optional. What you hand in:

| Argument | What it is |
|---|---|
| `settings` | a dict, see "Settings" |
| `model` | any object with `chat(messages, schema=None, model=None, profile=None, options=None)` that returns the answer text. Without it an Ollama model is built from the settings. |
| `tables` | your own `storage.TableSet`s |
| `parts` | your own `agent_registry.AgentParts`: functions for pipelines, targets for the harness |
| `access` | your access check: an object with `account_of(request)` and `is_owner(account)`. Without it nobody is logged in and nobody is owner. |

What you get back has these attributes: `settings`, `backend`, `store`, `model`, `profiles`, `graphs`, `library`, `workflows`, `registry`, `access`,
`trusted_code`, `toolbox`, `core`, `harness`, `reader`, `writer`, `builder_runs`, `build_context`, `read_context`.

The model below answers by the shape of the schema it is asked for. A real model does the same from the schema.

```python
import json
import os
import time

from mia_kokoro import agent_registry, harness, kokoro_setup, pipeline_graph
from mia_kokoro.graph_edit import Refused
from mia_kokoro.storage import TableSet


class ScriptedModel:
    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        if "verdict" in (schema or {}).get("properties", {}):
            return json.dumps(
                {
                    "verdict": "supported",
                    "reason": "the scripted checker agrees",
                    "confidence": 0.9,
                }
            )
        return json.dumps({})


notes = TableSet(
    "hello",
    {"notes": {"versioned": True, "deletable": True}},
    lambda table, doc: None if "text" in doc else {"rule": "schema", "detail": "text"},
)
here = os.getcwd()
services = kokoro_setup.build(
    {"root": here},
    model=ScriptedModel(),
    tables=[notes],
    parts=[agent_registry.AgentParts("hello")],
)
print(sorted(os.listdir(here)))
```

```output
['data']
```

## A first skill: look something up

A lookup answers a question from a source and shows the sentence it rests on. This one reads its source from a text file; a search on the web would need
tools and a search service of your own. It asks a real model: an [Ollama](https://ollama.com) server on `localhost:11434` that holds
`gemma4:12b-it-qat` (`ollama pull gemma4:12b-it-qat`). Install the packages:

    pip install jsonschema referencing networkx requests PyYAML ollama

Make a folder `lookup` with the five files below.

`skills/lookup.md`:

```markdown
---
name: lookup
version: 1
model: {profile: light}
pipeline: lookup.file@1
---
```

`library/nodes/lookup.answer/1.json`:

```json
{"id": "lookup.answer", "version": 1, "title": "Answer from a source", "kind": "model", "status": "tested",
 "body": {"system": "Answer from the source only. Copy the sentence that holds the answer word for word as quote.",
          "template": "Question: {{question}}\nSource:\n{{source}}",
          "schema": {"type": "object", "required": ["answer", "quote"],
                     "properties": {"answer": {"type": "string"}, "quote": {"type": "string"}}}}}
```

`library/pipelines/lookup.file/1.json`:

```json
{"id": "lookup.file", "version": 1, "title": "Look up in a file", "status": "tested", "result": "found",
 "nodes": [{"id": "ask", "use": "lookup.answer@1", "wire": {"question": "$input.question", "source": "$input.source"}, "output": "found"}]}
```

`source.txt`:

```text
The town library of Graz-Nord opened in 1921. It moved into the old post office in 1987.
```

`lookup.py`:

```py
"""Answer a question from a text file: python lookup.py "question" source.txt"""

import os
import sys

from mia_kokoro import checks, kokoro_setup

question, source = sys.argv[1], sys.argv[2]
with open(source, encoding="utf-8") as handle:
    text = handle.read()
services = kokoro_setup.build(
    {
        "root": os.path.dirname(os.path.abspath(__file__)),
        "version_light": "gemma4:12b-it-qat",
        "llm_options_light": {"num_ctx": 8192, "temperature": 0},
    }
)
result = services.core.run(
    "lookup", {"question": question, "source": text}, started_by="command"
)
if result.status != "done":
    sys.exit("%s: %s" % (result.status, result.error))
quote = result.answer["quote"]
print(result.answer["answer"])
print("quote: %s" % quote)
print("quote in the source: %s" % checks.quote_in_source(quote, text)["status"])
```

Run it in the folder `lookup`; `PYTHONPATH` names the folder that holds `mia_kokoro`:

```bash
PYTHONPATH=/path/to/folder python lookup.py "When did the library open?" source.txt
```

Sample output (the words of the answer depend on the model):

```text
The town library of Graz-Nord opened in 1921.
quote: The town library of Graz-Nord opened in 1921.
quote in the source: pass
```

The run is written to the run log in `data/runs`. `status` other than `done` means no answer: the script prints why, for example that the model server
cannot be reached. A check `pass` says that the quote stands in the source, not that the answer is right.

## Tables of your own

A `TableSet(name, definitions, validate=None, categories=(), namespace=None)` names your tables. `definitions` is `{table: {"versioned": bool,
"deletable": bool}}`. `validate(table, doc)` returns None to accept a document or `{"rule": ..., "detail": ...}` to refuse it. In the store your table is
kept as `<namespace>.<table>` (the namespace defaults to `name`); you address it by the plain name. A table name that the core or another set already
defines is a `ValueError`.

`services.store` has `put(table, id, doc, author, expected_version=None)`, `get(table, id, version=None)`, `history(table, id)`, `ids(table)`,
`delete(table, id, author)` and `subscribe(table, callback)`. Every `put` is a new version, counted from 1. A refusal raises
`storage.StorageError` with `.code` (`invalid`, `not_found`, `conflict`, `immutable`, `unknown_table`).

```python
print(services.store.put("notes", "n1", {"text": "the agent's own table"}, "hello"))
print(services.store.get("notes", "n1")["doc"]["text"])
```

```output
{'version': 1}
the agent's own table
```

## A skill, its pipeline and its nodes

Three kinds of files make a task. The core does not ship them: you write yours (or use the `library/` and `skills/` folders next to `mia_kokoro`).

- `library/nodes/<id>/<version>.json`: one step. `id`, `version`, `title`, `kind` (`model`, `tool`, `code`, `script`, `ask_user`), `body`, `status`
  (`draft`, `tested`, `trusted`, `retired`). A `model` node needs `body.template` and may have `body.system` and `body.schema`; variables are `{{name}}`. A
  `code` node needs `body.function`, the name of a function.
- `library/pipelines/<id>/<version>.json`: a graph of nodes. `id`, `version`, `title`, `result` (the name that holds the answer), `nodes`. A node is
  `{"id", "use": "node.id@1", "wire": {parameter: "$input.field" or "$name"}, "output": name}`.
- `skills/<name>.md`: a front matter with `name` and `pipeline` ("id@version"), and optionally `version`, `model` (`{profile: light}`), `budget`
  (`{steps, seconds}`, default 50 and 600), `tools`, `max_safety`. Prompts and schemas of its own go into `## prompts` and `## schemas` sections.

`services.core.check()` lists the problems of every skill with its pipeline; an empty dict means all is well.

```python
def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def node(node_id, kind, body):
    entry = {
        "id": node_id,
        "version": 1,
        "title": node_id,
        "kind": kind,
        "status": "tested",
        "body": body,
    }
    write("library/nodes/%s/1.json" % node_id, json.dumps(entry))


node(
    "view.verdict",
    "model",
    {
        "system": "You check claims.",
        "template": "Claim: {{claim}}",
        "schema": {
            "type": "object",
            "required": ["verdict", "reason"],
            "properties": {"verdict": {"type": "string"}, "reason": {"type": "string"}},
        },
    },
)
node("code.tally", "code", {"function": "tally"})
write(
    "library/pipelines/verify.single/1.json",
    json.dumps(
        {
            "id": "verify.single",
            "version": 1,
            "title": "One voice judges",
            "status": "tested",
            "result": "verdict",
            "inputs": {
                "schema": {
                    "type": "object",
                    "required": ["claim"],
                    "properties": {"claim": {"type": "string"}},
                }
            },
            "nodes": [
                {
                    "id": "judge",
                    "use": "view.verdict@1",
                    "wire": {"claim": "$input.claim"},
                    "output": "one",
                },
                {
                    "id": "count",
                    "use": "code.tally@1",
                    "wire": {"verdicts": "$one"},
                    "output": "verdict",
                },
            ],
        }
    ),
)
write(
    "skills/verify_claim.md",
    "---\nname: verify_claim\npipeline: verify.single@1\nmodel: {profile: light}\n---\n",
)
services.library.reload()
print(services.core.check())
```

```output
{}
```

`tally` is one of the core's functions. It counts the verdicts and gives `status` `pass`, `fail` or `inconclusive`.

## Running a workflow

`services.core.run(skill_name, inputs, started_by="command")` returns a result with `run_id`, `status` (`done`, `stopped`, `budget`, `error`,
`refused`), `answer`, `error`, `seconds`, `events`. `started_by` defaults to `"message"` (a run started by a chat message), which refuses every skill
that reaches the internet; say `"command"` when your code or a person starts it. Every run is written to the run log, `services.core.run_log.read()`.

```python
result = services.core.run(
    "verify_claim", {"claim": "The core runs skills."}, started_by="command"
)
print(result.status, result.answer["verdict"], result.answer["status"])
```

```output
done supported pass
```

A function of your own is handed in with your parts and named by a `code` node:

```python
node("code.shout", "code", {"function": "shout"})
write(
    "library/pipelines/hello.shout/1.json",
    json.dumps(
        {
            "id": "hello.shout",
            "version": 1,
            "title": "Shout",
            "status": "tested",
            "result": "loud",
            "nodes": [
                {
                    "id": "loud",
                    "use": "code.shout@1",
                    "wire": {"text": "$input.text"},
                    "output": "loud",
                }
            ],
        }
    ),
)
write("skills/shout.md", "---\nname: shout\npipeline: hello.shout@1\n---\n")
mine = kokoro_setup.build(
    {"root": here, "data_dir": "shout"},
    model=ScriptedModel(),
    parts=[
        agent_registry.AgentParts(
            "hello", functions={"shout": lambda text: text.upper()}
        )
    ],
)
print(mine.core.run("shout", {"text": "hi"}, started_by="command").answer)
```

```output
HI
```

Your functions work the same when the skill's pipeline is stored as a graph (next section). Each set-up sees only its own.

## Stored graphs and changing them

A pipeline can be stored as a graph with the ID `<pipeline id>@<version>`. From then on `run` uses the newest stored version instead of the file, and
the run log names it (`graph`, `graph_version`). Convert, bind to the skill and save:

```python
def store_graph(services, skill_name):
    skill = services.core.skills.get(skill_name)
    pipeline = services.library.resolve(skill["pipeline"], "pipeline")
    nodes = {
        name: services.library.resolve(name, "node", allow_draft=True)
        for name, _version in services.library.nodes
    }
    found = pipeline_graph.convert(
        {k: v for k, v in pipeline.items() if not k.startswith("_")},
        nodes,
        skill["budget"]["seconds"],
    )
    graph = pipeline_graph.bind_skill(found["graph"], nodes, skill)
    return graph["id"], services.graphs.save_graph(graph)


graph_id, saved = store_graph(services, "verify_claim")
print(graph_id, saved.saved, saved.version)
result = services.core.run(
    "verify_claim", {"claim": "The core runs stored graphs."}, started_by="command"
)
record = [r for r in services.core.run_log.read() if r["id"] == result.run_id][0]
print(result.status, record["graph"], record["graph_version"])
```

```output
verify.single@1 True 1
done verify.single@1 1
```

If `convert` cannot place a pipeline, `found["graph"]` is None and `found["refused"]` says why.

`services.reader` reads: `list_graphs()`, `read_graph(id, version=None)` (with `graph`, `version`, `current`, `author`, `time`, `problems`, `steps`),
`versions(id)`, `changes(id)`. `services.writer` checks and changes:

- `save(id, {"graph": graph, "expected_version": n}, author)` returns `{"version", "changed", "logged", "entries"}`. The same content makes no new
  version.
- `restore(id, {"version": n}, author)` makes the content of version n the newest version.
- `check(id, {"graph": graph})` returns the rule report and stores nothing.

A refusal raises `graph_edit.RefusedError` with `.status`, `.code` (`rules_broken`, `conflict`, `invalid`, ...) and `.fields`; an unknown graph raises
`graph_edit.NotFoundError`. A refused change writes nothing.

```python
stored = services.reader.read_graph(graph_id)
changed = dict(stored["graph"], description="changed by hello")
print(
    services.writer.save(
        graph_id, {"graph": changed, "expected_version": stored["current"]}, "hello"
    )["version"]
)
broken = dict(
    changed,
    edges=changed["edges"]
    + [{"id": "bad", "from": "nowhere", "to": changed["nodes"][0]["id"], "data": {}}],
)
try:
    services.writer.save(graph_id, {"graph": broken, "expected_version": 2}, "hello")
except Refused as err:
    print(err.code, [rule["rule"] for rule in err.fields["rules"]])
print(
    len(services.reader.versions(graph_id)),
    [change["kind"] for change in services.reader.changes(graph_id)],
)
```

```output
2
rules_broken ['connection_endpoints']
2 ['before_the_record', 'derived']
```

The `steps` of `read_graph` mark every step `untrusted` ("it is not in the toolbox") until the toolbox holds it. `services.toolbox.seed_shipped(folder)`
adds the library nodes of `folder` (`library/nodes`) as trusted entries.

```python
print(services.reader.read_graph(graph_id)["steps"]["step.judge"]["trust"])
services.toolbox.seed_shipped("library/nodes")
print(services.reader.read_graph(graph_id)["steps"]["step.judge"]["trust"])
```

```output
untrusted
trusted
```

## Context graphs

A context graph holds what an agent knows: items with their source. It has `kind` `context`, its `categories` (`{"id", "name", "fields"}`), and nodes
whose `data` has `type` (a category), `name` and `source` (a note of where it comes from). `services.graphs.save_graph` returns a result with `saved`
and, when refused, `rules`.

An item that carries `proposed` is a proposal and is never read. `services.read_context({"graph": id}, question)` returns `text`, `items` and
`event`: the confirmed items, best word overlap with the question first. A `budget` (tokens, characters / 4) in the descriptor or the graph header
limits them.

```python
context = {
    "id": "ctx.hello",
    "kind": "context",
    "context_graph_id": "",
    "testbench_id": "",
    "description": "what hello knows",
    "categories": [{"id": "fact", "name": "Fact", "fields": []}],
    "relations": [],
    "edges": [],
    "nodes": [
        {
            "id": "a",
            "data": {
                "type": "fact",
                "name": "The core stores graphs",
                "source": "notes.txt",
            },
        },
        {
            "id": "b",
            "data": {
                "type": "fact",
                "name": "Not yet confirmed",
                "source": "notes.txt",
                "proposed": {},
            },
        },
    ],
}
print(services.graphs.save_graph(context).saved)
print(services.read_context({"graph": "ctx.hello"}, "what stores graphs?")["text"])
```

```output
True
[1] The core stores graphs
```

To confirm a proposal, remove its `proposed` field and save the graph with `services.writer.save`.

### Building a context graph from a document

Building asks the model for proposals and checks each against the document. It runs the skill `context_build` (`full` model: `context_build_full`) with
the pipeline `context.build` and its nodes. These files are **not** part of the package: use `skills/` and `library/` of the folder that holds
`mia_kokoro`, or copy them. The model is asked for `{"entities": [{"name", "quote"}], "relations": []}` and for `{"definitions": [], "facts": []}`.

`services.builder_runs.start(file_name, data_bytes, graph_id, "light", author)` accepts `.txt`, `.md` and `.pdf`, needs a stored context graph and
returns a run ID; `result(run)` has `state` `running`, `done` or `failed`. A refused document or graph raises `graph_service.BuilderRefused` with
`.code` (`unknown_format`, `no_text`, `unknown_graph`, ...). `services.build_context(name, data, graph_items, model)` returns the proposals without
saving. The block below is run by the repository's tests with its `library/` and `skills/`, not by this description's check.

```python-repository
import json, os, tempfile, time
from mia_kokoro import kokoro_setup


class Reader:
    def chat(self, messages, schema=None, model=None, profile=None, options=None):
        if "entities" in (schema or {}).get("properties", {}):
            return json.dumps(
                {
                    "entities": [
                        {"name": "Hello Agent", "quote": "Hello Agent stores notes."}
                    ],
                    "relations": [],
                }
            )
        return json.dumps({"definitions": [], "facts": []})


services = kokoro_setup.build(
    {"root": os.getcwd(), "data_dir": tempfile.mkdtemp()}, model=Reader()
)
services.graphs.save_graph(
    {
        "id": "ctx.doc",
        "kind": "context",
        "context_graph_id": "",
        "testbench_id": "",
        "description": "from a document",
        "categories": [],
        "relations": [],
        "nodes": [],
        "edges": [],
    }
)
run = services.builder_runs.start(
    "hello.txt", b"Hello Agent stores notes.", "ctx.doc", "light", "hello"
)
while services.builder_runs.result(run)["state"] == "running":
    time.sleep(0.05)
items = [
    n
    for n in services.reader.read_graph("ctx.doc")["graph"]["nodes"]
    if n["data"]["type"] == "item"
]
print(
    services.builder_runs.result(run)["state"],
    [n["data"]["name"] for n in items],
    all("proposed" in n["data"] for n in items),
)
```

```output
done ['Hello Agent'] True
```

## Evaluating

`harness.Suite(name, description, target, cases)`; `target` is `{"kind": "pipeline", "skill": name}` (other kinds: `checks`, `extraction`, `research`,
`plan`, and those of your parts). A case is `{"id", "tags", "input", "expect"}`; `expect` is `pass`, `fail`, `open` or `not_applicable`. For a pipeline
the answer must have `status` (or name the field as `status_field` in the target). `harness.load_suite(folder)` reads a folder with `suite.json`
(`name`, `target`) and `cases.jsonl`.

```python
cases = [
    {
        "id": "c%d" % i,
        "tags": [],
        "input": {"claim": "Claim number %d." % i},
        "expect": "pass",
    }
    for i in (1, 2, 3)
]
suite = harness.Suite(
    "hello_dev", "three claims", {"kind": "pipeline", "skill": "verify_claim"}, cases
)
run = services.harness.run(suite, repeats=1)
print([record["status"] for record in run.records])
```

```output
['pass', 'pass', 'pass']
```

## Opening the store

`services.store` uses the backend of the settings: files under `data_dir/db`, or PostgreSQL with `"store": "database"` and `"database_url"`. Another
`build` with the same settings opens the same records. The graphs, versions, edit records and trust marks are shared by all agents on a store; your
tables are kept apart by their namespace.

```python
again = kokoro_setup.build({"root": here}, model=ScriptedModel(), tables=[notes])
print(again.store.get("notes", "n1")["doc"]["text"], again.store.ids("graphs"))
```

```output
the agent's own table ['ctx.hello', 'verify.single@1']
```

## The graph web part

`mia_kokoro.web` is the only part that imports Flask. It adds routes to your Flask app. It serves JSON only, no pages. Your `access` object decides:
`account_of(request)` gives the account or None, `is_owner(account)` whether it may change. No account: 401 `not_logged_in`. A change by a non-owner:
403 `not_owner`. A check that raises: 500 `check_failed`.

- `web.graph_api.create_graph_blueprint(services.workflows, access)`: `/api/<kind>...` (`skills`, `workflows`, `context_graphs`, `transforms`).
- `web.graph_api_v2.create_graph_v2_blueprint(services.backend, "files", access, allowed_origins)`: `/api/v2/...` (graphs, versions, save, restore,
  check, arrangement, `me`, `store`, `kinds`, `toolbox`). `allowed_origins()` returns the origins of your pages; a change with another Origin header is
  403 `bad_origin`.
- `web.graph_api_v2.create_builder_blueprint(services.backend, access, allowed_origins, service=services.builder_runs)`: `/api/builder/runs`; only
  owners, also for reading.

```python
import flask

from mia_kokoro.web.graph_api_v2 import create_graph_v2_blueprint


class Access:
    def account_of(self, request):
        return request.headers.get("X-User")

    def is_owner(self, account):
        return account == "ann"


app = flask.Flask("hello")
app.register_blueprint(
    create_graph_v2_blueprint(
        services.backend, "files", Access(), lambda: ["http://localhost"]
    )
)
client = app.test_client()
print(client.get("/api/v2/graphs").status_code)
print(client.get("/api/v2/me", headers={"X-User": "bob"}).get_json())
answer = client.put(
    "/api/v2/graphs/verify.single@1",
    headers={"X-User": "bob", "Origin": "http://localhost"},
    json={},
)
print(answer.status_code, answer.get_json()["error"])
```

```output
401
{'owner': False, 'user': 'bob'}
403 not_owner
```

## Trust

**A transform the owner marks trusted runs with the agent's own rights.** A transform is Python code kept in the store. When it runs, its text is
compiled and executed in your process with all of Python's built-ins: it can read and write your files, open connections and use whatever your process
can. There is no sandbox around it. Mark a transform trusted only after you have read it.

- A transform that was imported is `untrusted` and does not run (`services.toolbox.import_transform(text, author)`; the text is JSON with `id`,
  `version`, `inputs`, `outputs`, `code`). Importing never runs or compiles the code.
- Only an owner (`access.is_owner`) can mark it trusted; anyone may take the trust back.
- A newer version of a trusted transform keeps the trust. Each such replacement adds a line of kind `transform_replaced` (`id`, `old_version`,
  `new_version`, `author`, `created`) to the files of your run log in `runs_dir`; `run_log.read()` lists runs only, so read the files. Pass your own
  object with `record(event)` as `events` in `toolbox_options` of `make_services` to take these events yourself.
- The setting `trusted_code: False` refuses every trusted transform (`trusted_code_off`): in `services.toolbox` and in the run of a stored graph
  (`core.run` and the graph path of the harness), which builds its own toolbox from the library nodes in `library_dir`. Such a run ends with status
  `error` and names the step that failed, not the reason. With the default, treat the files of `library_dir` as code you trust.
- `core.run` of a stored graph does not use the transforms of `services.toolbox`. Run your own transform with `services.toolbox.run(id, args)`.
- Script nodes run in a sandbox, not in your process. `build` sets none up, so scripts do not run unless you pass `sandbox` in `core_options` of
  `make_services`.
- Text from outside (documents, web pages, model answers) is data. It never adds tools or rights.

```python
from mia_kokoro.toolbox import ToolboxError

owned = kokoro_setup.build(
    {"root": here, "data_dir": "trust"}, model=ScriptedModel(), access=Access()
)
code = json.dumps(
    {
        "id": "hello.double",
        "version": 1,
        "inputs": {},
        "outputs": {},
        "code": "def run(args):\n    return 2 * args['n']\n",
    }
)
owned.toolbox.import_transform(code, "bob")
for account in (None, "bob", "ann"):
    try:
        if account:
            owned.toolbox.set_trust("hello.double", "trusted", account)
        print(owned.toolbox.run("hello.double", {"n": 2}))
    except ToolboxError as error:
        print(error.code)
```

```output
untrusted
owner_only
4
```

## Settings

All are optional. Relative paths are relative to `root`.

| Setting | Default | Meaning |
|---|---|---|
| `root` | the working folder | base of relative paths |
| `data_dir` | `data` | files store (`db/`) and run log |
| `skills_dir` | `skills` | skill files |
| `library_dir` | `library` | nodes and pipelines |
| `runs_dir` | `<data_dir>/runs` | run log and library index |
| `store` | `files` | `files` or `database` |
| `database_url` | none | needed with `database` |
| `store_name` | `store.json` | file that marks the files store's format |
| `version`, `llm_options` | `llama3.2`, none | the `full` Ollama model |
| `version_light`, `llm_options_light`, `version_tiny`, `llm_options_tiny` | none | the `light` and `tiny` models |
| `default_profile` | the first one | the current profile |
| `ollama_host`, or `address` and `port` | `localhost`, 11434 | where Ollama listens |
| `keep_alive` | none | handed to Ollama |
| `author` | `agent` | author of the graphs saved by `services.graphs` |
| `default_user` | `agent` | user of a run that names none |
| `trusted_code` | True | see "Trust" |
| `shipped_author`, `shipped_evidence` | `agent`, `shipped with the core` | recorded on shipped transforms |
| `reason_imported` | `It came from outside and was not reviewed.` | why an imported transform is untrusted |
| `unreachable_text` | `The model server cannot be reached right now.` | error when Ollama cannot be reached |

For your own wiring `kokoro_setup.make_services` takes the objects (backend, store, model, profiles, library, registry, access, `runs_dir`,
`skills_dir`, and `core_options`, `workflow_options`, `toolbox_options`); `build` is one use of it.

## Limits

- A stored graph run records the run and its start and end, not the events of single nodes; a skill that asks the user, and a pipeline that cannot be
  converted, run on the plain pipeline runner.
- A stored graph run does not use the transforms of `services.toolbox` (see "Trust").
- The package ships no skills, no library entries, no pages and no accounts.
- Builder runs live in memory: a restart forgets them.
