"""record.py OUT (discover | SCRIPT): run unittest as usual, append 'outcome<TAB>test id' per test to OUT."""
import os, runpy, sys, unittest

OUT, what = os.path.abspath(sys.argv[1]), sys.argv[2]

def hook(name, outcome):
    old = getattr(unittest.TextTestResult, name)
    def new(self, test, *args):
        with open(OUT, "a") as f:
            f.write("%s\t%s%s\n" % (outcome, "" if what == "discover" else what + "::", test.id().replace("\n", " ")))
        old(self, test, *args)
    setattr(unittest.TextTestResult, name, new)

for n, o in (("addSuccess", "pass"), ("addError", "error"), ("addFailure", "fail"), ("addSkip", "skip"),
             ("addExpectedFailure", "xfail"), ("addUnexpectedSuccess", "xpass")):
    hook(n, o)
sub = unittest.TextTestResult.addSubTest
def add_sub(self, test, subtest, err):
    if err is not None:
        with open(OUT, "a") as f:
            f.write("fail\t%s%s\n" % ("" if what == "discover" else what + "::", subtest.id().replace("\n", " ")))
    sub(self, test, subtest, err)
unittest.TextTestResult.addSubTest = add_sub

if what == "discover":
    sys.path[0] = os.getcwd()
    sys.argv = ["python -m unittest", "discover", "-s", "tests"]
    unittest.main(module=None)
else:
    sys.path[0] = os.path.dirname(os.path.abspath(what))
    sys.argv = [what]
    runpy.run_path(what, run_name="__main__")
