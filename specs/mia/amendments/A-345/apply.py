"""A-345 (G-V4.CTXQUALITY): TC-KOK-017, the two review_keywords scenarios of the KOKORO references recorded again after REQ-CTQ-054.
Dry run by default; `--do --approved-by "<name>"` writes. Only these two entries and a note in the header change; the script refuses when
anything else would (the entries are not those of A-351, or the file would not be written back byte for byte)."""
import argparse
import datetime
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
REFERENCES = ROOT / "tests/helpers/kokoro_refs/references.json"
RECORDED_AT_THE_CUT = "90ff4562ab770fef4e3d54343976400d8d41a73fcdb8395982bf542ea5032312"       # sha256 of either entry of A-351 (both are the same)
NAMES = ("skill/converted/review_keywords", "skill/old/review_keywords")


def text(value):
    """the form tools/record_kokoro_references.py writes"""
    return json.dumps(value, indent=1, sort_keys=True) + "\n"


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--do", action="store_true")
    a.add_argument("--approved-by")
    args = a.parse_args()
    if args.do and not args.approved_by:
        sys.exit("--do needs --approved-by")
    before = REFERENCES.read_text(encoding="utf-8")
    refs, new = json.loads(before), json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))
    if text(refs) != before:
        sys.exit("PROBLEM references.json is not in the recorder's form")
    if sorted(new) != sorted(NAMES):
        sys.exit("PROBLEM scenarios.json holds other scenarios: %s" % sorted(new))
    for name in NAMES:
        if digest(refs["corpus"].get(name)) != RECORDED_AT_THE_CUT:
            sys.exit("PROBLEM %s is not the entry of A-351 (installed already?)" % name)
        refs["corpus"][name] = new[name]
        print("ok  %s" % name)
    refs["header"]["recorded_again"] = {"A-345": {"scenarios": list(NAMES), "commit": "8fb8f9fe195489c05793f89293cd8423233b349b", "recorded": "2026-12-27", "why": "REQ-CTQ-054: review_keywords gives the core term"}}
    if not args.do:
        print("dry run: nothing written. Install: --do --approved-by \"<name>\"")
        return
    REFERENCES.write_text(text(refs), encoding="utf-8")
    (HERE / "installed.txt").write_text("A-345 installed %s, approved by %s\n" % (datetime.date.today().isoformat(), args.approved_by), encoding="utf-8")
    print("written; commit with: git add tests/helpers/kokoro_refs/references.json specs/mia/amendments/A-345/installed.txt && "
          "git commit -m \"plan: amend A-345, review_keywords scenarios of TC-KOK-017 recorded again\"")


if __name__ == "__main__":
    main()
