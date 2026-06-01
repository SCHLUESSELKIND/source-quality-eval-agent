#!/usr/bin/env python3
"""
Eval harness for the Source-Quality agent.

Scores the active grader (reference | agent) against the labeled gold set,
prints a scorecard, and exits non-zero if quality drops below threshold.
Wire this into CI -> the agent cannot silently regress.

Usage:
    python3 run_evals.py                 # deterministic reference grader
    GRADER=agent AGENT_URL=... python3 run_evals.py   # live n8n agent
"""
import os
import sys
import json

from grader import get_grader

THRESHOLD_ACCURACY = 0.80      # regression gate
DATASET = os.path.join(os.path.dirname(__file__), "dataset.jsonl")


def load_cases():
    with open(DATASET) as f:
        return [json.loads(line) for line in f if line.strip()]


def main():
    grader = get_grader()
    mode = os.environ.get("GRADER", "reference")
    cases = load_cases()

    correct = 0
    confusion = {}                      # (gold, got) -> count
    tp = fp = fn = 0                    # for PASS class
    rule_hits = rule_total = 0          # failing-rule precision (on fail cases)
    rows = []

    for c in cases:
        gold = c["gold"]["verdict"]
        out = grader(c["input"])
        got = out.get("verdict", "error")
        ok = got == gold
        correct += ok
        confusion[(gold, got)] = confusion.get((gold, got), 0) + 1

        if gold == "pass" and got == "pass":
            tp += 1
        if got == "pass" and gold != "pass":
            fp += 1
        if gold == "pass" and got != "pass":
            fn += 1

        if gold == "fail" and got == "fail":
            rule_total += 1
            if set(c["gold"]["failing_rules"]) == set(out.get("failing_rules", [])):
                rule_hits += 1

        rows.append((c["id"], gold, got, "ok " if ok else "MISS"))

    n = len(cases)
    acc = correct / n
    prec = tp / (tp + fp) if (tp + fp) else 1.0
    rec = tp / (tp + fn) if (tp + fn) else 1.0
    rule_acc = rule_hits / rule_total if rule_total else 1.0

    print(f"\n  Source-Quality Eval — grader={mode}  ({n} cases)\n")
    print(f"  {'case':22} {'gold':8} {'got':8} result")
    print("  " + "-" * 48)
    for cid, gold, got, res in rows:
        print(f"  {cid:22} {gold:8} {got:8} {res}")

    print("\n  Metrics")
    print("  " + "-" * 48)
    print(f"  accuracy ............ {acc:.0%}")
    print(f"  PASS precision ...... {prec:.0%}   (don't publish junk)")
    print(f"  PASS recall ......... {rec:.0%}   (don't block good content)")
    print(f"  failing-rule match .. {rule_acc:.0%}   (right reason, not just right verdict)")

    gate = acc >= THRESHOLD_ACCURACY and prec >= 0.80
    print("\n  Gate: accuracy >= {:.0%} and PASS precision >= 80%  ->  {}".format(
        THRESHOLD_ACCURACY, "PASS ✅" if gate else "FAIL ❌"))
    print()
    sys.exit(0 if gate else 1)


if __name__ == "__main__":
    main()
