"""
The configuration of MIA. `setup_cfg.json` is the real configuration of this machine (addresses, paths, models, tokens): it is NOT in version control, so that a deployment on another machine does not
fight with the one in git. `setup_cfg.example.json` is tracked: it lists every option with its default (or, for the options of the development machine, with the values it uses) and is the template.

  ensure(folder)        the path of setup_cfg.json; if the file is missing it is copied from the example (the first start on a new machine), and the caller is told
  default_path(folder)  for tools that only read: setup_cfg.json if it exists, else the example
  missing(folder)       the options of the example that this machine's file (with its local file) does not have (after an update that brought new options): {name: value in the example}
  warning(folder)       the same as a text for the start of MIA and the command below, or None

At every start MIA prints that warning; from a shell:  python config.py [folder]   lists them (it changes nothing; your file keeps its own formatting and values).

Every option is documented in README.md ("Configuration"); a test keeps the example complete (every option that the code reads is in it).
"""
import json
import os
import shutil
import sys

# only config_constants, never constants: this file must load without the core (deploy/up.sh runs it on the host)
try:
    from .config_constants import CHAR_LIMIT_CTX_NAME_KEY, GRAPH_ID_LIMIT_MAX, GRAPH_ID_MAX_CHARS_KEY, GRAPH_LIMIT_MIN, READER_DOCLING_SECONDS_KEY, READER_DOCLING_SECONDS_MIN
except ImportError:
    from config_constants import CHAR_LIMIT_CTX_NAME_KEY, GRAPH_ID_LIMIT_MAX, GRAPH_ID_MAX_CHARS_KEY, GRAPH_LIMIT_MIN, READER_DOCLING_SECONDS_KEY, READER_DOCLING_SECONDS_MIN

NAME = "setup_cfg.json"
EXAMPLE = "setup_cfg.example.json"
LOCAL = "setup_cfg.local.json"        # settings of ONE machine next to a tracked configuration (the compose stack); not in git; wins key by key


def paths(folder):
    return os.path.join(folder, NAME), os.path.join(folder, EXAMPLE)


def ensure(folder):
    """(path of setup_cfg.json, created): copies the example if the real file does not exist yet; raises FileNotFoundError when neither exists"""
    real, example = paths(folder)
    if os.path.exists(real):
        return real, False
    if not os.path.exists(example):
        raise FileNotFoundError("neither %s nor %s exists in %s" % (NAME, EXAMPLE, folder))
    shutil.copyfile(example, real)
    return real, True


def local_path(path):
    """the local overlay that belongs to the configuration file `path`"""
    return os.path.join(os.path.dirname(os.path.abspath(path)), LOCAL)


def load(path):
    """the configuration of `path` with setup_cfg.local.json next to it laid over it key by key (shallow: an object in the local file replaces the whole object). A local file that
    is not a json object is an error that names it: a typo in an override must not be ignored silently."""
    with open(path, encoding="utf-8") as fp:
        doc = json.load(fp)
    local = local_path(path)
    if os.path.exists(local):
        try:
            with open(local, encoding="utf-8") as fp:
                extra = json.load(fp)
        except ValueError as exc:
            raise ValueError("%s is not valid json: %s" % (LOCAL, exc))
        if not isinstance(extra, dict):
            raise ValueError("%s must be a json object" % LOCAL)
        doc.update(extra)
    _check_reader_seconds(doc)
    _check_graph_limits(doc)
    return doc


def _check_reader_seconds(doc):
    """REQ-CTQ-056: a bad Docling time limit stops the start, not a long paper later; an absent option is fine (the default applies)"""
    if READER_DOCLING_SECONDS_KEY not in doc:
        return
    value = doc[READER_DOCLING_SECONDS_KEY]
    if isinstance(value, bool) or not isinstance(value, int) or value < READER_DOCLING_SECONDS_MIN:
        raise ValueError("%s must be a whole number of at least %d, not %r" % (READER_DOCLING_SECONDS_KEY, READER_DOCLING_SECONDS_MIN, value))


def _check_graph_limits(doc):
    """REQ-API-111: a bad graph limit stops the start; an absent option is fine (the default applies)"""
    for key in (CHAR_LIMIT_CTX_NAME_KEY, GRAPH_ID_MAX_CHARS_KEY):
        if key not in doc:
            continue
        value = doc[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < GRAPH_LIMIT_MIN:
            raise ValueError("%s must be a whole number of at least %d, not %r" % (key, GRAPH_LIMIT_MIN, value))
        if key == GRAPH_ID_MAX_CHARS_KEY and value > GRAPH_ID_LIMIT_MAX:
            raise ValueError("%s must be a whole number from %d to %d, not %r" % (key, GRAPH_LIMIT_MIN, GRAPH_ID_LIMIT_MAX, value))


def set_local(path, key, value):
    """puts one setting into the local file of `path` (made when it is missing) and keeps the others"""
    local = local_path(path)
    try:
        with open(local, encoding="utf-8") as fp:
            extra = json.load(fp)
    except FileNotFoundError:
        extra = {}
    extra[key] = value
    with open(local, "w", encoding="utf-8") as fp:
        json.dump(extra, fp, indent=2)
        fp.write("\n")


def default_path(folder):
    real, example = paths(folder)
    return real if os.path.exists(real) else example


def missing(folder):
    real, example = paths(folder)
    with open(example, encoding="utf-8") as fp:
        template = json.load(fp)
    if not os.path.exists(real):
        return dict(template)
    mine = load(real)        # an option set only in the local file of this machine is present too (Verify F2, D-144)
    return {key: value for key, value in template.items() if key not in mine}


def warning(folder):
    """REQ-OPR-003: the text MIA prints at start (and `python config.py` prints) when this machine's file lacks options of the example; None when nothing is missing"""
    found = missing(folder)
    if not found:
        return None
    lines = ["Warning: %s lacks %d option(s) of %s (the defaults apply until you add them; README.md describes them):" % (NAME, len(found), EXAMPLE)]
    lines += ['  "%s": %s,' % (key, json.dumps(value)) for key, value in found.items()]
    return "\n".join(lines)


if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    print(warning(folder) or "%s has every option of %s." % (NAME, EXAMPLE))
