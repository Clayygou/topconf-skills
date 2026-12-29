"""Expand one-factor ablations and exact code alternatives without a model."""
import argparse
from experiment import read, require, write
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("grid", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    require(not args.output.exists() and args.output.resolve().parent == args.config.resolve().parent,
            "Choose a fresh file next to the input config")
    cfg, grid = read(args.config), read(args.grid)
    require(not cfg["variants"] and set(grid) == {"disable", "parameters", "code"},
            "Start from an empty variants list and specify all axes")
    variants = cfg["variants"]

    def add(params, edits, label):
        variants.append({"name": f"{label}_{len(variants)+1}", "params": params, "edits": edits})

    for key in grid["disable"]:
        require(cfg["params"][key] is True, "Disable only enabled flags")
        add({key: False}, [], "without_" + key)
    for key, values in grid["parameters"].items():
        require(key in cfg["params"] and isinstance(values, list), "Parameter axis")
        for value in values:
            require(value != cfg["params"][key], "Exclude baseline values")
            add({key: value}, [], key)
    for axis in grid["code"]:
        require(axis["file"] in cfg["files"] and isinstance(axis["alternatives"], list),
                "Code axis")
        for replacement in axis["alternatives"]:
            add({}, [{"file": axis["file"], "old": axis["old"], "new": replacement}], "edit")
    jobs = (1 + len(variants)) * len(cfg["seeds"])
    require(variants and jobs <= cfg["max_jobs"], "Empty grid or over job cap")
    write(args.output, cfg)
    print(jobs, "jobs. Review edits and run with autopilot or study init.")


if __name__ == "__main__":
    main()
