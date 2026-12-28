"""Check example report consistency and flag potential submission identifiers."""
import argparse
import json
import re
import sys
from pathlib import Path

from report import read_pairs, summarize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("sources", type=Path, nargs="*")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        # Legacy code pages such as GBK cannot print every character in a file name.
        sys.stdout.reconfigure(errors="backslashreplace")
    expected = summarize(read_pairs(args.csv))
    saved = json.loads((args.output / "summary.json").read_text(encoding="utf-8"))
    if expected != saved:
        parser.error("Summary does not match the paired input")
    table = (args.output / "table.tex").read_text(encoding="utf-8")
    low, high = expected["ci95_pp"]
    cells = {
        "Tasks": str(expected["tasks"]),
        r"Baseline (\%)": f"{expected['baseline']:.2f}",
        r"Method (\%)": f"{expected['method']:.2f}",
        "Difference (pp)": f"{expected['delta_pp']:+.2f}",
        r"95\% CI (pp)": f"[{low:.2f}, {high:.2f}]",
    }
    rows = [line for line in table.splitlines() if " & " in line]
    for label, value in cells.items():
        matches = [row for row in rows if row.startswith(label + " & ")]
        if matches != [f"{label} & {value} " + r"\\"]:
            parser.error(f"Check table row: {label}")
    pattern = re.compile(r"[A-Z]:[\\/]|/(?:Users|home)/|[\w.+-]+@[\w.-]+\.\w+|\\(?:author|thanks|affiliation)\s*\{", re.I)
    findings = 0
    for source in args.sources:
        for index, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
            if pattern.search(line):
                findings += 1
                print(f"{source.name}:{index}: review possible identifier")
    print(f"Report consistent. Source lines to review: {findings}")
    if findings:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
