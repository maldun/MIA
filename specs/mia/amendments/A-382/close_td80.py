import datetime, sys
path = sys.argv[1]
text = open(path, encoding="utf-8").read()
start = text.index("\n## TD-80 ")
end = text.find("\n## TD-", start + 1)
end = len(text) if end < 0 else end
block = text[start:end]
assert block.count("\n- Status: open") == 1
closed = ("\n- Status: done\n- Closed: %s, at G-V4.DEPS's Commit (A-382): the 6 alerts open on 2026-12-23 (25 on 2026-11-12) are each fixed by a "
          "version change on `goal/v4.deps`, confirmed against the owner's list on 2026-12-24; the tests of the new versions are green; "
          "verified by the Verify of G-V4.DEPS (`goals/G-V4.DEPS/verification-report.md`). GitHub closes the alerts only when the default "
          "branch holds the new versions." % datetime.date.today().isoformat())
open(path, "w", encoding="utf-8").write(text[:start] + block.replace("\n- Status: open", closed) + text[end:])
