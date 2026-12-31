"""Offline adapters for paired development experiments."""
import csv
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def tokens(text):
    return re.findall(r"[\u3400-\u9fff]|[^\W_\u3400-\u9fff]+", text.casefold())


def dataset(name):
    path = Path(os.environ["TC_DATA_DIR"]) / name
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SNAPSHOT[name]:
        raise ValueError("Data changed")
    return raw.decode("utf-8-sig")


def classification(params):
    def load(name):
        import io
        rows = list(csv.DictReader(io.StringIO(dataset(name))))
        pairs = [(tuple(tokens(r["text"])), r["label"].strip()) for r in rows]
        if not pairs or any(not x or not y for x, y in pairs):
            raise ValueError("Missing inputs")
        return pairs

    train, dev = load("train.csv"), load("dev.csv")
    if set(x for x, _ in train) & set(x for x, _ in dev):
        raise ValueError("Train/dev text overlap")
    counts = Counter(y for _, y in train)
    if len(counts) < 2 or any(y not in counts for _, y in dev):
        raise ValueError("Check label coverage")

    def features(x):
        if params["mode"] != "pairs":
            yield from x
        if params["mode"] != "single":
            yield from zip(x, x[1:])

    freq = defaultdict(Counter)
    for x, y in train:
        freq[y].update(features(x))
    vocab = set().union(*(set(f) for f in freq.values()))
    if not vocab:
        raise ValueError("Empty vocabulary")
    total = {y: sum(freq[y].values()) + len(vocab) for y in counts}
    hits = []
    for x, gold in dev:
        def score(y):
            return math.log(counts[y]) + sum(math.log((freq[y][f]+1)/total[y])
                                             for f in features(x) if f in vocab)
        hits.append(int(max(sorted(counts), key=score) == gold))
    return hits


def retrieval(params):
    values = []
    seen = set()
    for line in dataset("retrieval.jsonl").splitlines():
        task = json.loads(line)
        query = tuple(tokens(task["query"]))
        docs = [Counter(tokens(s)) for s in task["documents"]]
        gold = task["relevant"]
        if (not query or query in seen or len(docs) < 2 or not all(docs) or not gold
                or not all(type(i) is int and 0 <= i < len(docs) for i in gold)):
            raise ValueError("Invalid retrieval record")
        seen.add(query)
        lengths = [sum(d.values()) for d in docs]
        avg = sum(lengths) / len(docs)
        df = Counter(t for d in docs for t in d)
        def score(i):
            norm = 1 - params["b"] + params["b"] * lengths[i] / avg
            return sum(math.log((len(docs)+1)/(df[t]+0.5)) * docs[i][t] * 2.2 /
                       (docs[i][t] + 1.2 * norm) for t in set(query))
        scores = [score(i) for i in range(len(docs))]
        best = max(scores[i] for i in gold)
        above = sum(s > best for s in scores)
        ties = scores.count(best)
        valid = sum(scores[i] == best for i in set(gold))
        prob = 1.0
        rr = 0.0
        for offset in range(ties - valid + 1):
            p = valid / (ties - offset)
            rr += prob * p / (above + offset + 1)
            prob *= 1 - p
        values.append(rr)
    if not values:
        raise ValueError("No queries")
    return values


def paired(params):
    import io
    rows = list(csv.DictReader(io.StringIO(dataset("paired.csv"))))
    ids = {x["id"].strip() for x in rows}
    if not rows or "" in ids or len(ids) != len(rows):
        raise ValueError("Need distinct paired IDs")
    return [float(x[params["column"]]) for x in rows]


def run(fn, metric):
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if cfg["device"] != "cpu":
        raise ValueError("Use CPU for the deterministic adapters")
    values = fn(cfg["params"])
    out = {"metrics": {metric: sum(values)/len(values), "items": len(values)}, "scores": values}
    Path(sys.argv[2]).write_text(json.dumps(out), encoding="utf-8")
