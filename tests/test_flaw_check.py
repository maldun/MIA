"""
Unit tests of tools/flaw_check.py (G-V4.DEPS T-04): what the protected TC-DEPS-007 to 010 do not reach. No network: the service is a function.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_flaw_check.py
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(REPO, "tools"), os.path.join(HERE, "helpers")]

import flaw_check                 # noqa: E402
from markers import mark          # noqa: E402


def vuln(ident, *fixed, name="pkg", aliases=(), **more):
    """a record of the service with one range per fixed version"""
    ranges = [{"type": "ECOSYSTEM", "events": [{"introduced": "0"}, {"fixed": f}]} for f in fixed]
    return {"id": ident, "aliases": list(aliases), "affected": [{"package": {"ecosystem": "PyPI", "name": name}, "ranges": ranges}], **more}


def checked(send, *versions):
    return flaw_check.check([flaw_check.Part("PyPI", "pkg", v) for v in versions or ("1.2.0",)], send)


class Fixes(unittest.TestCase):
    @mark.req("REQ-DEPS-017")
    def test_the_nearest_fix_above_the_version_is_named(self):
        """REQ-DEPS-017: of several fixed lines the lowest one above the part's version counts, compared as numbers.
        Example: 3.3.0 with fixes 3.3.6 and 4.2.7 -> 3.3.6; 1.9.0 with fix 1.10.0 -> 1.10.0; 2.0.0rc1 with fix 2.0.0 -> 2.0.0."""
        for version, fixes, expected in (("3.3.0", ("4.2.7", "3.3.6"), "3.3.6"), ("4.2.4", ("3.3.6", "4.2.7"), "4.2.7"),
                                         ("1.9.0", ("1.10.0",), "1.10.0"), ("2.0.0rc1", ("2.0.0",), "2.0.0"), ("2.0", ("1.0",), None)):
            with self.subTest(version=version):
                # Given a record with these fixes, when the part is checked
                [part] = checked(lambda query: {"vulns": [vuln("X-1", *fixes)]}, version)
                # Then
                self.assertEqual(part.flaws[0]["fixed"], expected)

    @mark.req("REQ-DEPS-017")
    def test_a_withdrawn_record_is_no_flaw(self):
        """REQ-DEPS-017: a record the service withdrew is not a known flaw.
        Example: one withdrawn record -> clean."""
        # Given / When
        [part] = checked(lambda query: {"vulns": [vuln("X-1", "2.0", withdrawn="2026-01-01T00:00:00Z")]})
        # Then
        self.assertEqual((part.status, part.flaws), ("clean", []))

    @mark.req("REQ-DEPS-018")
    def test_records_joined_by_a_third_are_one_flaw(self):
        """REQ-DEPS-018: A and B share no id, C names both: one entry with all three.
        Example: ids == ["A-1", "B-1", "C-1"]."""
        # Given / When
        [part] = checked(lambda query: {"vulns": [vuln("A-1"), vuln("B-1"), vuln("C-1", aliases=("A-1", "B-1"))]})
        # Then
        self.assertEqual([f["ids"] for f in part.flaws], [["A-1", "B-1", "C-1"]])


class Replies(unittest.TestCase):
    @mark.req("REQ-DEPS-019")
    def test_every_page_of_a_reply_is_read(self):
        """REQ-DEPS-019: a reply with next_page_token is not complete; the next page is asked for with it.
        Example: the flaw on page two makes the part flawed."""
        # Given a service with two pages
        def send(query):
            return {"vulns": [vuln("X-2", "2.0")]} if query.get("page_token") == "t" else {"next_page_token": "t"}
        # When / Then
        [part] = checked(send)
        self.assertEqual(part.status, "flawed")

    @mark.req("REQ-DEPS-019")
    def test_a_reply_that_cannot_be_trusted_is_not_clean(self):
        """REQ-DEPS-019: an id or a fixed version with control characters, a wrong type, and pages without end are unreadable answers.
        Example: id "X\\x1b[2J" -> not_checked."""
        for reply in ({"vulns": [vuln("X\x1b[2J")]}, {"vulns": [vuln("X-1", "2.0\n")]}, {"vulns": "none"}, [], {"vulns": [{"aliases": []}]},
                      {"next_page_token": "again"}):
            with self.subTest(reply=reply):
                # Given / When
                [part] = checked(lambda query: reply)
                # Then
                self.assertEqual(part.status, "not_checked")
                self.assertTrue(part.reason)

    @mark.req("REQ-DEPS-019")
    def test_a_silent_service_is_not_asked_for_every_part(self):
        """REQ-DEPS-019: after three failures in a row the rest is not asked and is not checked; a time-out per part would take half an hour.
        Example: 10 parts, 3 requests."""
        # Given a service that never answers
        asked = []

        def send(query):
            asked.append(query)
            raise TimeoutError("timed out")
        # When
        parts = checked(send, *[str(i) for i in range(10)])
        # Then
        self.assertEqual(len(asked), 3)
        self.assertEqual({p.status for p in parts}, {"not_checked"})

    @mark.req("REQ-DEPS-016")
    def test_only_a_web_address_is_a_service(self):
        """REQ-DEPS-016: a service address with another scheme is refused before anything is opened.
        Example: file:///etc -> ValueError."""
        with self.assertRaises(ValueError):
            flaw_check.sender("file:///etc")


class Status(unittest.TestCase):
    @mark.req("REQ-DEPS-021")
    def test_a_flaw_counts_more_than_an_unanswered_part(self):
        """REQ-DEPS-021 (verification finding F-3): a found flaw gives 1 although another part was not checked.
        Example: flawed + not_checked -> 1; clean + not_checked -> 2; clean -> 0."""
        # Given parts in these states, when the status is taken, then
        for statuses, expected in ((("flawed", "not_checked"), 1), (("not_checked", "flawed"), 1), (("clean", "not_checked"), 2), (("clean",), 0)):
            with self.subTest(statuses=statuses):
                parts = [flaw_check.Part("PyPI", "pkg", "1.0", status) for status in statuses]
                self.assertEqual(flaw_check.exit_status(parts), expected)


class NeverChecked(unittest.TestCase):
    @mark.req("REQ-DEPS-015")
    def test_delivered_code_outside_the_lists_is_named(self):
        """REQ-DEPS-015 (verification finding F-2): the game engine of the character page and the native libraries inside Python packages are
        delivered and in no list, so every report names them as not checked.
        Example: names hold "Godot", "OpenSSL", "libxml2" and "espeak-ng"."""
        # Given / When: a report with no part at all
        unchecked = flaw_check.report([])["not_checked"]
        # Then
        names = " ".join(entry["name"] for entry in unchecked)
        for word in ("Godot", "native libraries", "OpenSSL", "libpq", "libxml2", "libxslt", "espeak-ng", "libsndfile", "OpenBLAS"):
            self.assertIn(word, names)
        self.assertTrue(all(entry["reason"] for entry in unchecked))


class Lists(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="flaw-unit-")
        self.addCleanup(shutil.rmtree, self.root)
        for path in (flaw_check.LOCK, flaw_check.CONTAINERFILE, flaw_check.CHAT_RECORD, flaw_check.GRAPH_RECORD):
            os.makedirs(os.path.dirname(os.path.join(self.root, path)) or self.root, exist_ok=True)
            shutil.copy(os.path.join(REPO, path), os.path.join(self.root, path))

    @mark.req("REQ-DEPS-020")
    def test_a_vendored_file_without_a_row_of_built_in_parts_stops_the_check(self):
        """REQ-DEPS-020: a row "built into" that is gone would shrink the check; the record is named.
        Example: VENDOR.md without the line of purify.es.js -> ListError naming VENDOR.md and purify.es.js."""
        # Given the real lists with one row removed
        record = os.path.join(self.root, flaw_check.CHAT_RECORD)
        with open(record, encoding="utf-8") as f:
            lines = [line for line in f if not line.startswith("| `purify.es.js` | none")]
        with open(record, "w", encoding="utf-8") as f:
            f.writelines(lines)
        # When / Then
        with self.assertRaisesRegex(flaw_check.ListError, "VENDOR.md.*purify.es.js"):
            flaw_check.delivered(self.root)

    @mark.req("REQ-DEPS-020")
    def test_a_lock_line_that_pins_no_version_stops_the_check(self):
        """REQ-DEPS-020: a lock entry without == would be left out; the lock is named.
        Example: a line "requests>=2" -> ListError."""
        # Given
        with open(os.path.join(self.root, flaw_check.LOCK), "a", encoding="utf-8") as f:
            f.write("extra>=2\n")
        # When / Then
        with self.assertRaisesRegex(flaw_check.ListError, "requirements.lock"):
            flaw_check.delivered(self.root)

    @mark.req("REQ-DEPS-020", "REQ-KOK-050")
    def test_the_core_named_by_its_commit_is_no_third_party_part(self):
        """REQ-KOK-050: MIA's own core is in no advisory database; its packages are lock entries of their own. Any other address still stops the check.
        Example: "mia-kokoro @ .../MIA-Kokoro/archive/<40 hex>.tar.gz" adds no part; the same from a branch name -> ListError."""
        before = flaw_check.delivered(self.root)
        lock = os.path.join(self.root, flaw_check.LOCK)
        with open(lock, "a", encoding="utf-8") as f:
            f.write("mia-kokoro @ https://github.com/maldun/MIA-Kokoro/archive/%s.tar.gz \\\n    --hash=sha256:%s\n" % ("a" * 40, "0" * 64))
        self.assertEqual(flaw_check.delivered(self.root), before)
        with open(lock, "a", encoding="utf-8") as f:
            f.write("mia-kokoro @ https://github.com/maldun/MIA-Kokoro/archive/main.tar.gz\n")
        with self.assertRaisesRegex(flaw_check.ListError, "requirements.lock"):
            flaw_check.delivered(self.root)


if __name__ == "__main__":
    unittest.main()
