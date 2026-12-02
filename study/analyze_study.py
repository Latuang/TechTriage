"""Analyze the timed user study.

Run: python study/analyze_study.py logs/study_log.csv [study/grades.csv]

grades.csv (optional) has columns participant,task_id,grade where grade is
correct / partly / wrong, graded against key_answer in study/tasks.csv.
"""
import csv
import statistics
import sys
from collections import defaultdict


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    log = read(sys.argv[1])
    grades = {}
    if len(sys.argv) > 2:
        grades = {(g["participant"], g["task_id"]): g["grade"] for g in read(sys.argv[2])}

    times = defaultdict(list)                  # condition -> seconds
    per_person = defaultdict(lambda: defaultdict(list))
    correct = defaultdict(lambda: [0, 0])     # condition -> [correct, graded]
    for row in log:
        cond, secs = row["condition"], float(row["seconds"])
        times[cond].append(secs)
        per_person[row["participant"]][cond].append(secs)
        g = grades.get((row["participant"], row["task_id"]))
        if g:
            correct[cond][1] += 1
            correct[cond][0] += g == "correct"

    print("=== Time to fix (seconds) ===")
    for cond, ts in times.items():
        sd = statistics.stdev(ts) if len(ts) > 1 else 0
        print(f"{cond:12s} n={len(ts):3d}  mean={statistics.mean(ts):6.1f}  "
              f"median={statistics.median(ts):6.1f}  sd={sd:5.1f}")

    usual, tt = "Usual way", "TechTriage"
    if usual in times and tt in times:
        drop = 1 - statistics.mean(times[tt]) / statistics.mean(times[usual])
        print(f"\nMean time reduction with TechTriage: {drop:.1%} (target: >= 30%)")

        # paired by participant: each person's own mean, usual minus TechTriage
        diffs = [statistics.mean(c[usual]) - statistics.mean(c[tt])
                 for c in per_person.values() if usual in c and tt in c]
        faster = sum(d > 0 for d in diffs)
        print(f"Participants faster with TechTriage: {faster} of {len(diffs)}")
        if len(diffs) > 1:
            try:
                from scipy.stats import wilcoxon
                print(f"Wilcoxon signed-rank (paired) p = {wilcoxon(diffs).pvalue:.3f}")
            except ImportError:
                pass

    if grades:
        print("\n=== Correctness ===")
        for cond, (c, n) in correct.items():
            print(f"{cond:12s} {c}/{n} correct ({c / n:.0%})")


if __name__ == "__main__":
    main()
