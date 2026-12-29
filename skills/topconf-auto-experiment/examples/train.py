"""Small least-squares model fitted by full-batch gradient descent."""
import json
import random
import sys
from pathlib import Path

cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if cfg["device"] != "cpu":
    raise ValueError("Use neural.json for CUDA")
params = cfg["params"]
rng = random.Random(cfg["seed"])
weights = [rng.uniform(-0.2, 0.2) for _ in range(3)]
train = [i / 10 for i in range(-10, 11)]
dev = [-0.85, 0.65]


def features(x):
    return [1, x, x * x if params["quadratic"] else 0]


def predict(x):
    return sum(a * b for a, b in zip(weights, features(x)))


def error(x):
    return predict(x) - (1 + 2 * x**2)


for _ in range(params["steps"]):
    grad = [sum(error(x) * features(x)[i] for x in train) / len(train) for i in range(3)]
    weights = [w - 0.25 * g for w, g in zip(weights, grad)]

Path("weights.json").write_text(json.dumps(weights), encoding="utf-8")
samples = [{"id": str(i), "prompt": f"Forecast 1 + 2 times the square of {x} and explain.",
            "answer": f"My estimate is {predict(x):.4f}, using a regression fitted to 21 observations."}
           for i, x in enumerate(dev)]
metrics = {"mse": sum(error(x)**2 for x in dev) / len(dev), "mae": sum(abs(error(x)) for x in dev) / len(dev)}
Path(sys.argv[2]).write_text(json.dumps({"metrics": metrics, "samples": samples}), encoding="utf-8")
