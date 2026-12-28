"""Prepare anonymous text rounds and summarize complete reviewer rankings."""
import argparse
import hashlib
import json
import random
import shutil
from pathlib import Path
from statistics import median

ASPECTS = ("novelty", "methodology", "experiments", "clarity", "veto_resistance", "overall")


def prepare(candidate, peers, output, rounds):
    files = [candidate, *sorted(peers.glob("*.txt"))]
    if len(files) < 3 or rounds < 1:
        raise ValueError("Provide at least two peers and one round")
    texts = [path.read_text(encoding="utf-8-sig").strip() for path in files]
    hashes = [hashlib.sha256(" ".join(t.split()).encode()).hexdigest() for t in texts]
    if not all(texts) or len(set(hashes)) != len(files):
        raise ValueError("Empty or duplicate document")
    rng = random.SystemRandom()
    slots = [f"Paper_{i:02}" for i in range(1, len(files) + 1)]
    mapping = {}
    ballot = {}
    output.mkdir(parents=True, exist_ok=False)
    try:
        for index in range(rounds):
            name = f"round_{index + 1:02}"
            folder = output / name
            folder.mkdir()
            order = list(range(len(files)))
            rng.shuffle(order)
            mapping[name] = {}
            for slot, position in zip(slots, order):
                (folder / f"{slot}.txt").write_text(texts[position], encoding="utf-8")
                mapping[name][slot] = hashes[position]
            ballot[name] = {aspect: [] for aspect in ASPECTS}
        key = {"candidate": hashes[0], "rounds": mapping}
        for filename, data in (("private-key.json", key), ("ballot.json", ballot)):
            (output / filename).write_text(json.dumps(data, indent=2), encoding="utf-8")
    except Exception:
        shutil.rmtree(output)
        raise


def summarize(key, ballot):
    rounds = key["rounds"]
    if not rounds or set(rounds) != set(ballot):
        raise ValueError("Missing or unexpected round")
    ranks = {aspect: [] for aspect in ASPECTS}
    cohort = set(next(iter(rounds.values())).values())
    for name, mapping in rounds.items():
        if set(mapping.values()) != cohort or len(mapping) != len(cohort):
            raise ValueError("Inconsistent cohort")
        candidate = next(slot for slot, digest in mapping.items() if digest == key["candidate"])
        if set(ballot[name]) != set(ASPECTS):
            raise ValueError(f"Missing or unexpected aspect in {name}")
        for aspect in ASPECTS:
            order = ballot[name][aspect]
            if not isinstance(order, list) or sorted(order) != sorted(mapping):
                raise ValueError(f"Expected every paper exactly once in {name}/{aspect}")
            ranks[aspect].append(order.index(candidate) + 1)
    return {
        "peers": len(cohort) - 1,
        "rounds": len(rounds),
        "mode": "text-only, descriptive ranks",
        "aspects": {aspect: {"ranks": values, "median": median(values),
                             "range": [min(values), max(values)]}
                    for aspect, values in ranks.items()},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    setup = commands.add_parser("prepare")
    setup.add_argument("candidate", type=Path)
    setup.add_argument("peers", type=Path)
    setup.add_argument("output", type=Path)
    setup.add_argument("--rounds", default=3, type=int)
    review = commands.add_parser("summarize")
    review.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.candidate, args.peers, args.output, args.rounds)
        print("Share only individual round copies. Keep private-key.json private.")
    else:
        key = json.loads((args.folder / "private-key.json").read_text(encoding="utf-8"))
        ballot = json.loads((args.folder / "ballot.json").read_text(encoding="utf-8"))
        print(json.dumps(summarize(key, ballot), indent=2))


if __name__ == "__main__":
    main()
