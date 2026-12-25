"""TC-DEPS-001 to 005: the pins, the vendored web libraries, the lock and what installs from it (G-V4.DEPS, A-380).
Every check reads files of the checkout; only TC-DEPS-003 and 004 also read the installed packages of the running interpreter.
Protected after the Plan gate. Run with: python tests/acceptance/deps/test_deps_files.py"""
import hashlib
import importlib.metadata as md
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def checkout():
    """the folder that holds requirements.txt, from the installed place and from the amendment's draft place alike"""
    folder = HERE
    while not os.path.exists(os.path.join(folder, "requirements.txt")):
        folder = os.path.dirname(folder)
    return folder


REPO = checkout()
sys.path.insert(0, os.path.join(REPO, "tests", "helpers"))

from markers import mark                              # noqa: E402

VENDOR = os.path.join("templates", "static", "vendor")
NEW = {"flask": "3.1.3", "flask-socketio": "5.6.1", "requests": "2.34.2", "lxml": "6.1.1", "markdown": "3.11.4"}
PIN_FILES = ("requirements.txt", "requirements-core.txt", "requirements-dev.txt")
# MIA's own core is named by the source archive of one commit, not by a version (D-1032, D-1037; A-375)
CORE = "mia-kokoro"
CORE_ENTRY = re.compile(r"^mia-kokoro @ (https://github\.com/maldun/MIA-Kokoro/archive/[0-9a-f]{40}\.tar\.gz)$")


def read(*path):
    with open(os.path.join(REPO, *path), encoding="utf-8") as f:
        return f.read()


def norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def requirement_lines(path):
    """[(name, extras, specifier text)] of a requirements file; comments, hashes and options left out"""
    found = []
    for line in read(path).splitlines():
        line = line.split("#")[0].split("--hash")[0].strip().rstrip("\\").strip()
        m = re.match(r"^([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[([^\]]*)\])?\s*(.*)$", line)
        if m:
            found.append((norm(m.group(1)), [e.strip() for e in (m.group(2) or "").split(",") if e.strip()], m.group(3).strip()))
    return found


def lock():
    """{name: (version, number of sha256 hashes)}; every entry has to be `name==version`, the core's the archive of one commit (its address as version)"""
    if not os.path.exists(os.path.join(REPO, "requirements.lock")):
        raise AssertionError("requirements.lock does not exist")
    entries = {}
    for block in re.split(r"\n(?=[A-Za-z0-9])", read("requirements.lock")):
        head = block.split("\n")[0].split("#")[0].rstrip("\\ ").strip()
        if not head:
            continue
        core = CORE_ENTRY.match(head)
        m = core or re.match(r"^([A-Za-z0-9._-]+)(?:\[[^\]]*\])?==([^\s;]+)", head)
        if not m:
            raise AssertionError(f"not an exact entry: {head!r}")
        name, version = (CORE, core.group(1)) if core else (norm(m.group(1)), m.group(2))
        entries[name] = (version, len(re.findall(r"--hash=sha256:[0-9a-f]{64}", block)))
    return entries


def table_rows(text, first_column):
    """rows of the Markdown table whose header starts with `first_column`, as dicts"""
    rows, header = [], None
    for line in text.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells if cells[0] == first_column else False
        elif header and not set(cells[0]) <= set("-: "):
            rows.append(dict(zip(header, cells)))
    return rows


class Pins(unittest.TestCase):
    @mark.req("REQ-DEPS-001")
    def test_the_new_versions_are_pinned(self):
        """TC-DEPS-001 (REQ-DEPS-001): every line of the three pin files that names one of the five packages pins the new version.
        Example: `Flask==3.1.3` passes, `Flask==3.1.0` or `Flask>=3.1.3` is a finding."""
        # Given: the three pin files
        # When: every line that names one of the five packages is read
        wrong = [f"{path}: {name}{spec}" for path in PIN_FILES for name, _, spec in requirement_lines(path)
                 if name in NEW and spec.rstrip("\\ ").strip() != "==" + NEW[name]]
        named = {name for name, _, _ in requirement_lines("requirements.txt")}
        # Then: each carries the new version, and requirements.txt names all five
        self.assertEqual(wrong, [])
        self.assertEqual(set(NEW) - named, set())


class Vendored(unittest.TestCase):
    def rows(self):
        return {r["File here"]: r for r in table_rows(read(VENDOR, "VENDOR.md"), "Library")}

    def digest(self, name):
        with open(os.path.join(REPO, VENDOR, name), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    @mark.req("REQ-DEPS-002", "REQ-DEPS-003")
    def test_the_two_libraries_are_the_new_ones(self):
        """TC-DEPS-002 (REQ-DEPS-002, REQ-DEPS-003): the header of each file and its row name the new version.
        Example: `purify.es.js` says `DOMPurify 3.5.1`, `socket.io.esm.min.js` says `Socket.IO v4.8.4`."""
        # Given: the vendored files and their record
        rows = self.rows()
        for name, header, version in (("purify.es.js", "DOMPurify 3.5.1", "3.5.1"), ("socket.io.esm.min.js", "Socket.IO v4.8.4", "4.8.4")):
            # When: the head of the file is read
            head = read(VENDOR, name)[:600]
            # Then: it names the new version, and so does its row
            self.assertIn(header, head, name)
            self.assertEqual(rows[name]["Version"], version, name)

    @mark.req("REQ-DEPS-004")
    def test_every_file_has_a_row_with_its_hashes(self):
        """TC-DEPS-002 (REQ-DEPS-004): one row per `.js` file, the file's SHA-256 as recorded, a package SHA-256 of 64 digits.
        Example: a replaced file with the old hash in the record is a finding."""
        # Given: the folder and the record
        rows = self.rows()
        files = sorted(f for f in os.listdir(os.path.join(REPO, VENDOR)) if f.endswith(".js"))
        # When: files and rows are compared
        # Then: they match one to one, hashes included
        self.assertEqual(sorted(rows), files)
        for name in files:
            self.assertEqual(rows[name]["SHA-256 of the file"], self.digest(name), name)
            self.assertRegex(rows[name]["SHA-256 of the package"], r"^[0-9a-f]{64}$", name)

    @mark.req("REQ-DEPS-005")
    def test_built_in_libraries_are_named(self):
        """TC-DEPS-002 (REQ-DEPS-005): the table `| File | Library | Version | Evidence |` names what each file has built in, or `none`.
        Example: `| socket.io.esm.min.js | socket.io-parser | 4.2.7 | ... |` and `| marked.esm.js | none | – | ... |`."""
        # Given: the second table of the record
        built = table_rows(read(VENDOR, "VENDOR.md"), "File")
        of = lambda name: [r for r in built if r["File"] == name]
        # When: the rows of each file are read
        # Then: every file has a row, every row its evidence
        for name in self.rows():
            self.assertTrue(of(name), name)
            self.assertTrue(all(r["Evidence"] for r in of(name)), name)
        for name in ("purify.es.js", "marked.esm.js"):
            self.assertEqual([r["Library"] for r in of(name)], ["none"], name)
        parser = [r for r in of("socket.io.esm.min.js") if r["Library"] == "socket.io-parser"]
        self.assertEqual(len(parser), 1)
        self.assertGreaterEqual(tuple(int(x) for x in parser[0]["Version"].split(".")), (4, 2, 7))


class Lock(unittest.TestCase):
    def needed(self):
        """every package requirements.txt and requirements-db.txt need on this Python, from the installed packages' metadata"""
        from packaging.requirements import Requirement
        todo = [(n, tuple(e)) for path in ("requirements.txt", "requirements-db.txt") for n, e, _ in requirement_lines(path)]
        seen, names = set(), set()
        while todo:
            name, extras = todo.pop()
            if (name, extras) in seen:
                continue
            seen.add((name, extras))
            names.add(name)
            for text in md.requires(name) or []:
                r = Requirement(text)
                if r.marker is None or any(r.marker.evaluate({"extra": e}) for e in extras or ("",)):
                    todo.append((norm(r.name), tuple(sorted(r.extras))))
        return names

    @mark.req("REQ-DEPS-006")
    def test_the_lock_is_complete_and_hashed(self):
        """TC-DEPS-003 (REQ-DEPS-006): every entry is exact and hashed, and every needed package is an entry.
        Example: `werkzeug==3.1.3` with a sha256 line; Werkzeug missing from the lock is a finding."""
        # Given: the lock and the two files of the app
        entries = lock()
        # When: the requirements of each direct package are followed
        missing = self.needed() - set(entries)
        # Then: nothing is missing and every entry has a hash
        self.assertEqual(sorted(missing), [])
        self.assertEqual([n for n, (_, hashes) in entries.items() if not hashes], [])

    @mark.req("REQ-DEPS-008")
    def test_the_lock_agrees_with_the_pin_files(self):
        """TC-DEPS-003 (REQ-DEPS-008): for every package a pin file and the lock both name, the lock's version is one the file allows.
        Example: `requests==2.34.2` in requirements-dev.txt and `requests==2.32.3` in the lock is a finding."""
        from packaging.specifiers import SpecifierSet
        # Given: the lock and the four pin files
        entries = lock()
        # When: each shared package is compared
        wrong = [f"{path}: {name}{spec} against {entries[name][0]}" for path in PIN_FILES + ("requirements-db.txt",)
                 for name, _, spec in requirement_lines(path)
                 if name in entries and name != CORE and entries[name][0] not in SpecifierSet(spec.rstrip("\\ ").strip())]
        # the core is named by an address: the file and the lock name the same one
        wrong += [f"{path}: {name} {spec} against {entries[name][0]}" for path in PIN_FILES
                  for name, _, spec in requirement_lines(path) if name == CORE and spec.rstrip("\\ ").strip() != "@ " + entries[CORE][0]]
        # Then: no difference
        self.assertEqual(wrong, [])


@unittest.skipIf(sys.version_info[:2] != (3, 12), "the test venv is Python 3.12 (TR-DEPS-004)")
class Versions(unittest.TestCase):
    @mark.req("REQ-DEPS-007")
    def test_the_lock_holds_the_tested_versions(self):
        """TC-DEPS-004 (REQ-DEPS-007): the lock differs from the venv of 2026-12-24 only in the five packages of TC-DEPS-001.
        Example: `onnxruntime==1.31.0` (as recorded) passes, 1.32.0 is a finding."""
        # Given: the recorded list of 2026-12-24
        with open(os.path.join(HERE, "data", "venv_2026-12-24.txt"), encoding="utf-8") as f:
            recorded = {norm(a): b for a, b in (line.strip().split("==") for line in f if "==" in line)}
        # When: the lock is compared with it
        wrong = {n: (v, NEW.get(n, recorded.get(n))) for n, (v, _) in lock().items() if n != CORE and v != NEW.get(n, recorded.get(n))}
        # Then: no other difference
        self.assertEqual(wrong, {})

    @mark.req("REQ-DEPS-011")
    def test_this_interpreter_holds_the_lock(self):
        """TC-DEPS-004 (REQ-DEPS-011): every lock package is installed at the lock's version.
        Example: in mia312 `md.version("flask")` is 3.1.3."""
        # Given: the running interpreter, named for the log (TR-DEPS-004)
        print("interpreter:", sys.executable)
        installed = {norm(d.metadata["Name"]): d.version for d in md.distributions()}
        # When: it is compared with the lock
        wrong = {n: (v, installed.get(n)) for n, (v, _) in lock().items() if n != CORE and installed.get(n) != v}
        import mia_kokoro
        commit = mia_kokoro.core_commit()
        if not commit or not lock()[CORE][0].endswith(f"/{commit}.tar.gz"):
            wrong[CORE] = (lock()[CORE][0], commit)
        # Then: nothing missing or differing
        self.assertEqual(wrong, {})


class Installs(unittest.TestCase):
    @mark.req("REQ-DEPS-009")
    def test_the_image_installs_the_lock_with_hashes(self):
        """TC-DEPS-005 (REQ-DEPS-009): the Containerfile installs `-r MIA/requirements.lock` with `--require-hashes`.
        Example: a second `-r MIA/requirements.txt` is a finding."""
        # Given: the Containerfile without comments
        lines = [line for line in read("deploy", "Containerfile").splitlines() if not line.startswith("#")]
        # When: its install commands are read
        files = [f for line in lines for f in re.findall(r"-r\s+(\S+)", line)]
        # Then: only the lock, with hash checking
        self.assertEqual(files, ["MIA/requirements.lock"])
        self.assertTrue(any("--require-hashes" in line and "requirements.lock" in line for line in lines))

    @mark.req("REQ-DEPS-010")
    def test_the_test_set_up_installs_the_lock(self):
        """TC-DEPS-005 (REQ-DEPS-010): the merge gate, README.md and CLAUDE.md install the lock.
        Example: `pip install -r requirements.txt` in any of them is a finding."""
        # Given: the three places
        for path in (("tools", "run_merge_gate.sh"), ("README.md",), ("CLAUDE.md",)):
            # When: their install commands are read
            text = read(*path)
            old = [line for line in text.splitlines() if re.search(r"pip\S*\s+install\b.*-r\s+\S*requirements(-db)?\.txt", line)]
            # Then: none installs the app from the old files, each names the lock
            self.assertEqual(old, [], path)
            self.assertIn("requirements.lock", text, path)


if __name__ == "__main__":
    unittest.main()
