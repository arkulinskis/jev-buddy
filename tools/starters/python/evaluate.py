"""How good is it on YOUR data? Reads labelled.csv (columns: text,team), prints accuracy per threshold and writes
calibration.csv for Jev Buddy > Tools > Threshold simulator > My data.

    python evaluate.py labelled.csv
    python evaluate.py labelled.csv typesafe/jev-1.13 typesafe/jev-1.16     (compare two versions before you switch)
"""
import csv
import sys

from jev import ask
from main import QUESTIONS

QUESTION = {"team": QUESTIONS["team"]}


def run(rows, model=None):
    out = []
    for r in rows:
        a = ask(r["text"], QUESTION, model=model)[0]["team"]
        if a is None:
            out.append((None, 0.0, 0.0, False))
        else:
            top = (a.get("probabilities") or {}).get(a["choice"], a.get("confidence") or 0)
            out.append((a["choice"], a.get("confidence") or 0, top, a["choice"] == r["team"]))
    return out


def report(name, res):
    print(f"\n{name}: {sum(ok for *_, ok in res)} of {len(res)} right")
    for t in (0.5, 0.6, 0.7, 0.8, 0.9):
        auto = [ok for _, c, _, ok in res if c >= t]
        if auto:
            print(f"  act above {t:.1f}: automates {len(auto) / len(res):.0%}, right on {sum(auto) / len(auto):.1%} of those")


if __name__ == "__main__":
    with open(sys.argv[1] if len(sys.argv) > 1 else "labelled.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    models = sys.argv[2:] or [None]
    results = [run(rows, m) for m in models]
    for m, res in zip(models, results):
        report(m or "your default model", res)
    if len(results) == 2:
        moved = [i for i, (a, b) in enumerate(zip(*results)) if a[0] != b[0]]
        print(f"\nDifferent answers: {len(moved)} of {len(rows)}. Read these rows first: {[i + 2 for i in moved[:20]]}")
    with open("calibration.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("confidence", "correct")] + [(p, int(ok)) for _, _, p, ok in results[-1]])
    print("\nWrote calibration.csv")
