import argparse
import csv
import json
import sys
from collections import defaultdict

from .agreement import cohen_kappa, interpret, percent_agreement
from .checks import run_case


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def cmd_check(args):
    cases = load_jsonl(args.file)
    per_model = defaultdict(lambda: [0, 0])
    failed_any = False

    for case in cases:
        results = run_case(case)
        model = case.get("model", "-")
        passed = sum(r.passed for r in results)
        per_model[model][0] += passed
        per_model[model][1] += len(results)
        fails = [r for r in results if not r.passed]
        status = "PASS" if not fails else "FAIL"
        failed_any |= bool(fails)
        print(f"[{status}] {case['id']:<10} {model:<14} {passed}/{len(results)}")
        if args.verbose or fails:
            for r in fails:
                print(f"         - {r.name}: {r.detail}")

    print("\nscore by model")
    for model, (p, t) in sorted(per_model.items(), key=lambda kv: -kv[1][0] / kv[1][1]):
        print(f"  {model:<14} {p}/{t}  ({100 * p / t:.0f}%)")
    return 1 if (failed_any and args.strict) else 0


def cmd_agree(args):
    with open(args.file, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    a = [r[args.a] for r in rows]
    b = [r[args.b] for r in rows]
    k = cohen_kappa(a, b)
    print(f"items:             {len(rows)}")
    print(f"percent agreement: {percent_agreement(a, b):.2f}")
    print(f"cohen's kappa:     {k:.2f} ({interpret(k)})")
    disagreements = [r for r in rows if r[args.a] != r[args.b]]
    if disagreements:
        print("\nitems to discuss:")
        for r in disagreements:
            print(f"  {r.get('id', '?')}: {args.a}={r[args.a]} {args.b}={r[args.b]}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="arabic-eval")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="run rule checks on model replies (jsonl)")
    c.add_argument("file")
    c.add_argument("-v", "--verbose", action="store_true")
    c.add_argument("--strict", action="store_true", help="exit 1 if any case fails")
    c.set_defaults(func=cmd_check)

    g = sub.add_parser("agree", help="inter-rater agreement from a csv")
    g.add_argument("file")
    g.add_argument("--a", default="rater_a")
    g.add_argument("--b", default="rater_b")
    g.set_defaults(func=cmd_agree)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
