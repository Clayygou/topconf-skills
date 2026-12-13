"""Check a paired experiment and produce a reproducible report."""
import argparse
import csv
import json
import math
import random
from pathlib import Path
from statistics import mean, quantiles


def read_pairs(path):
    pairs = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["task", "baseline", "method"]:
            raise ValueError("Expected task,baseline,method")
        for row in reader:
            task = row["task"].strip()
            if not task or task in pairs or None in row:
                raise ValueError(f"Invalid or duplicate task: {task}")
            values = [float(row[key]) for key in ("baseline", "method")]
            if not all(math.isfinite(x) and 0 <= x <= 1 for x in values):
                raise ValueError(f"Invalid score for {task}")
            pairs[task] = values
    if len(pairs) < 2:
        raise ValueError("Need at least two independent tasks")
    return pairs


def summarize(pairs):
    baseline, method = zip(*(pairs[key] for key in sorted(pairs)))
    delta = [100 * (y - x) for x, y in zip(baseline, method)]
    rng = random.Random(42)
    draws = [mean(rng.choices(delta, k=len(delta))) for _ in range(5000)]
    cuts = quantiles(draws, n=1000, method="inclusive")
    return dict(tasks=len(delta), baseline=100 * mean(baseline),
                method=100 * mean(method), delta_pp=mean(delta),
                ci95_pp=[cuts[24], cuts[974]])


def plot(result, path):
    import matplotlib.pyplot as plt

    fig, axis = plt.subplots(figsize=(4.5, 1.6), layout="constrained")
    axis.axvline(0, color="0.55", linestyle="--")
    axis.plot(result["ci95_pp"], [0, 0], color="#116A85", linewidth=2)
    axis.scatter(result["delta_pp"], 0, color="#116A85", zorder=3)
    axis.set(yticks=[], xlabel="Method minus baseline (percentage points)",
             title=f"Paired difference and 95% CI (n = {result['tasks']})")
    fig.savefig(path)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--expected", type=int, required=True)
    parser.add_argument("--plot", action="store_true")
    args = parser.parse_args()
    pairs = read_pairs(args.csv)
    if len(pairs) != args.expected:
        parser.error(f"Expected {args.expected} tasks, found {len(pairs)}")
    result = summarize(pairs)
    args.output.mkdir(parents=True, exist_ok=True)
    low, high = result["ci95_pp"]
    table = [
        r"\begin{tabular}{lr}",
        r"\hline",
        r"Metric & Estimate \\",
        r"\hline",
        f"Tasks & {len(pairs)} " + r"\\",
        f"Baseline (\\%) & {result['baseline']:.2f} " + r"\\",
        f"Method (\\%) & {result['method']:.2f} " + r"\\",
        f"Difference (pp) & {result['delta_pp']:+.2f} " + r"\\",
        f"95\\% CI (pp) & [{low:.2f}, {high:.2f}] " + r"\\",
        r"\hline",
        r"\end{tabular}",
    ]
    if args.plot:
        plot(result, args.output / "effect.pdf")
    (args.output / "table.tex").write_text("\n".join(table), encoding="utf-8")
    (args.output / "summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
