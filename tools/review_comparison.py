"""
The review comparison on the command line (G-V4.CTXQUALITY S1, REQ-CTQ-028 to 032). Run from the MIA folder:

  python tools/review_comparison.py run --corpus C.json --gold gold.txt --questions q.json --graph ctx.devops --out DIR    start a comparison (needs the live adapters, T-S1-08)
  python tools/review_comparison.py sample --record DIR/cmp.json --seed 5                  draw the owner's 20 verdicts, stored next to the record
  python tools/review_comparison.py rate --record DIR/cmp.json --id ID --owner covered|not covered|first|second|tie     store a rating (a second rating of an id is a correction)
  python tools/review_comparison.py report --record DIR/cmp.json                           write the report again from record, sample and ratings

DIR lies below ~/.local/state/mia-live/ (the reports hold copyrighted quotes). The questions file is JSON {id: text}; the gold file has one finding per line.
"""
import argparse
import datetime
import importlib
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# this file has the name of the module it uses: the repository must come before the tools folder
sys.path[:] = [REPO] + [p for p in sys.path if os.path.abspath(p or ".") != os.path.dirname(os.path.abspath(__file__))]
import review_comparison as rc  # noqa: E402


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


def _side(record_path, kind):
    return os.path.splitext(record_path)[0] + "." + kind + ".json"


def _write(args, record_path):
    record = _load(record_path)
    sample = _load(_side(record_path, "sample")) if os.path.exists(_side(record_path, "sample")) else None
    ratings = _load(_side(record_path, "ratings")) if os.path.exists(_side(record_path, "ratings")) else []
    agreement = rc.agreement_for(record, sample, ratings) if sample else None
    folder, name = os.path.dirname(os.path.abspath(record_path)), os.path.splitext(os.path.basename(record_path))[0]
    return rc.write_report(record, folder, name, agreement=agreement, sample=sample, state_root=args.state_root)


def cmd_run(args):
    try:
        live = importlib.import_module("review_comparison_live")
    except ImportError:
        print("live adapters missing (T-S1-08)")
        return 2
    corpus, questions = rc.load_corpus(args.corpus), _load(args.questions)
    gold = {"findings": rc.read_gold(args.gold)}
    comparison = live.build_comparison(name=args.name, corpus=corpus, gold=gold, questions=questions, graph=args.graph)

    def notice(kind, name, link):
        print("comparison %s %s, report: %s" % (name, kind, link))
    job = rc.start_job(comparison, notice, progress=lambda done, total: print("review run %d of %d" % (done, total), flush=True),
                       folder=args.out, state_root=args.state_root)
    try:
        job.join()
    except KeyboardInterrupt:
        job.stop()          # the finished runs are kept and the report written
        job.join()
    return 0 if job.state == "ended" else 1


def cmd_sample(args):
    record = _load(args.record)
    sample = rc.draw_sample(rc.sample_rows(record), args.seed)
    _save(_side(args.record, "sample"), sample)
    print("sample of %d verdicts stored at %s" % (len(sample["ids"]), _side(args.record, "sample")))
    return 0


def cmd_rate(args):
    sample_path, ratings_path = _side(args.record, "sample"), _side(args.record, "ratings")
    if not os.path.exists(sample_path):
        print("no sample yet: run `sample` first")
        return 1
    if args.id not in _load(sample_path)["ids"]:
        print("%s is not in the owner's sample" % args.id)
        return 1
    # a coverage verdict is rated covered / not covered, a pair verdict first / second / tie (owner, 2027-01-01)
    allowed = ("first", "second", "tie") if "|pair|" in args.id else ("covered", "not covered")
    if args.owner not in allowed:
        print("%s takes one of: %s" % (args.id, ", ".join(allowed)))
        return 1
    ratings = _load(ratings_path) if os.path.exists(ratings_path) else []
    ratings.append({"id": args.id, "owner": args.owner, "date": args.date or datetime.date.today().isoformat()})
    _save(ratings_path, ratings)
    print("rated %s: %s" % (args.id, args.owner))
    return 0


def cmd_report(args):
    print(_write(args, args.record))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="review comparison")
    parser.add_argument("--state-root", default=None, help=argparse.SUPPRESS)       # tests only
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run")
    p.add_argument("--corpus", required=True)
    p.add_argument("--gold", required=True)
    p.add_argument("--questions", required=True)
    p.add_argument("--graph", default="ctx.devops")
    p.add_argument("--out", required=True)
    p.add_argument("--name", default="comparison")
    p.set_defaults(func=cmd_run)
    p = sub.add_parser("sample")
    p.add_argument("--record", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.set_defaults(func=cmd_sample)
    p = sub.add_parser("rate")
    p.add_argument("--record", required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--owner", required=True, choices=["covered", "not covered", "first", "second", "tie"])
    p.add_argument("--date")
    p.set_defaults(func=cmd_rate)
    p = sub.add_parser("report")
    p.add_argument("--record", required=True)
    p.set_defaults(func=cmd_report)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except rc.Refused as err:
        print("refused: %s" % err)
        return 1


if __name__ == "__main__":
    sys.exit(main())
