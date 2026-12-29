"""Bounded paired prompt experiments. Python 3.10+, standard library only."""
import argparse
import hashlib
import json
import os
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

from dashboard import render

SIDES = ("gpu", "api")


def digest(value):
    canonical = json.dumps(value, sort_keys=True, allow_nan=False).encode()
    return hashlib.sha256(canonical).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
    os.replace(f.name, path)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def initialize(config, root, live):
    cfg = read(config)
    require(set(cfg) == {"models", "tasks", "baseline", "rounds", "labels", "min_gain",
                         "max_calls", "max_tokens", "timeout"}, "Unexpected configuration fields")
    require(set(cfg["models"]) == set(SIDES), "Specify gpu and api models")
    for value in [cfg["baseline"], *cfg["models"].values(), *cfg["labels"]]:
        require(isinstance(value, str) and value.strip() == value and value, "Invalid string")
    require(isinstance(cfg["labels"], list) and len(set(cfg["labels"])) >= 2, "Need labels")
    for key in ("max_calls", "max_tokens", "timeout"):
        require(type(cfg[key]) is int and cfg[key] > 0, key)
    require(0 < cfg["min_gain"] <= 1, "min_gain must be in (0,1]")
    require(cfg["tasks"] and cfg["rounds"], "Empty plan")
    identifiers = set()
    for task in cfg["tasks"]:
        require(set(task) == {"id", "input", "gold"} and task["gold"] in cfg["labels"],
                "Invalid task or label")
        require(isinstance(task["input"], str) and task["input"].strip(), "Empty input")
        require(isinstance(task["id"], str) and task["id"] and task["id"] not in identifiers,
                "Invalid or duplicate task id")
        identifiers.add(task["id"])
    total = 0
    for changes in cfg["rounds"]:
        require(isinstance(changes, list) and changes, "Empty round")
        require(len({c["append"] for c in changes}) == len(changes), "Duplicate change")
        for change in changes:
            require(set(change) == {"append", "hypothesis", "strategy"}
                    and all(isinstance(s, str) and s.strip() for s in change.values()), "Invalid change")
        total += 2 * len(identifiers) * (1 + len(changes))
    require(total <= cfg["max_calls"], f"Plan needs {total} calls, above cap")
    root.mkdir(parents=True, exist_ok=False)
    state = {"config": cfg, "live": live, "planned": total,
             "runner": digest(Path(__file__).read_text(encoding="utf-8"))}
    write(root / "state.json", state)
    publish(root, plan_for(state, 0, cfg["baseline"]))
    print(f"Development only. {total} planned calls. Live: {live}")


def publish(root, plan):
    fingerprint = digest(plan)
    write(root / "plan.json", {"fingerprint": fingerprint, "plan": plan})
    print("Round fingerprint:", fingerprint)


def load_plan(root):
    packet = read(root / "plan.json")
    require(digest(packet["plan"]) == packet["fingerprint"], "Plan checksum mismatch")
    return packet["plan"]


def plan_for(state, index, parent):
    cfg = state["config"]
    candidates = [{"prompt": parent, "strategy": "baseline", "hypothesis": "Frozen parent"}]
    for change in cfg["rounds"][index]:
        candidates.append({"prompt": parent + "\n" + change["append"],
                           "strategy": change["strategy"], "hypothesis": change["hypothesis"]})
    return {"study": digest(state), "round": index, "live": state["live"],
            "models": cfg["models"], "timeout": cfg["timeout"], "runner": state["runner"],
            "max_tokens": cfg["max_tokens"], "labels": cfg["labels"], "candidates": candidates,
            "tasks": [{"id": t["id"], "input": t["input"]} for t in cfg["tasks"]]}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def connection(side):
    prefix = "TOPCONF_" + side.upper()
    url = os.environ[prefix + "_URL"]
    parsed = urlsplit(url)
    local = parsed.hostname in {"localhost", "127.0.0.1", "::1"}
    require(parsed.hostname and not parsed.username and not parsed.password and not parsed.query
            and not parsed.fragment and (parsed.scheme == "https" or (local and parsed.scheme == "http")),
            "Use HTTPS or loopback HTTP without embedded credentials")
    headers = {"Content-Type": "application/json"}
    token = os.environ.get(prefix + "_KEY")
    if token:
        headers["Authorization"] = "Bearer " + token
    return url, headers


def predict(plan, side, prompt, task, endpoint):
    if not plan["live"]:
        # Synthetic fixture, deliberately independent of the gold labels.
        positive = "good" in task["input"].lower()
        if "negation" in prompt.lower() and "not " in task["input"].lower():
            positive = not positive
        return ("yes" if positive else "no"), 0
    url, headers = endpoint
    payload = {"model": plan["models"][side], "temperature": 0, "max_tokens": plan["max_tokens"],
               "messages": [{"role": "system", "content": prompt},
                            {"role": "user", "content": task["input"]}]}
    request = urllib.request.Request(url, json.dumps(payload).encode(), headers)
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=plan["timeout"]) as response:
        data = json.load(response)
    answer = data["choices"][0]["message"]["content"].strip()
    return answer, (data.get("usage") or {}).get("total_tokens")


def work(root, side, shard, shards, allow_live):
    plan = load_plan(root)
    require(plan["live"] == allow_live, "Live plans require explicit --live on workers")
    require(plan["runner"] == digest(Path(__file__).read_text(encoding="utf-8")), "Runner changed")
    require(0 <= shard < shards, "Invalid shard")
    endpoint = connection(side) if allow_live else None
    run = digest(plan)
    folder = root / run / side
    folder.mkdir(parents=True, exist_ok=True)
    for i, candidate in enumerate(plan["candidates"]):
        for j, task in enumerate(plan["tasks"]):
            if j % shards != shard:
                continue
            path = folder / f"{i}-{j}.json"
            if path.exists():
                continue
            # Reserve before dispatch. Interrupted requests require reconciliation.
            try:
                path.with_suffix(".claim").touch(exist_ok=False)
            except FileExistsError:
                continue
            row = {"run": run, "side": side, "candidate": i, "task": task["id"],
                   "answer": None, "tokens": None, "error": None}
            start = time.monotonic()
            try:
                answer, tokens = predict(plan, side, candidate["prompt"], task, endpoint)
                if type(tokens) is int and tokens >= 0:
                    row["tokens"] = tokens
                if answer in plan["labels"]:
                    row["answer"] = answer
                else:
                    row["error"] = "invalid_label"
            except Exception as exc:
                row["error"] = type(exc).__name__
            row["seconds"] = round(time.monotonic() - start, 4)
            write(path, row)
    print(f"{side} shard {shard}/{shards}: {run}")


def collect(root, source, side):
    """Import one side without overwriting conflicting attempts."""
    plan = load_plan(root)
    run = digest(plan)
    origin = source / run / side
    require(origin.is_dir(), "Wrong round or side")
    target = root / run / side
    target.mkdir(parents=True, exist_ok=True)
    for i in range(len(plan["candidates"])):
        for j, task in enumerate(plan["tasks"]):
            name = f"{i}-{j}.json"
            remote = origin / name
            local = target / name
            if remote.with_suffix(".claim").exists():
                local.with_suffix(".claim").touch(exist_ok=True)
            if not remote.is_file():
                continue
            row = read(remote)
            require((row["run"], row["side"], row["candidate"], row["task"]) ==
                    (run, side, i, task["id"]), "Record identity mismatch")
            if local.exists():
                require(read(local) == row, f"Conflicting return: {side}/{name}")
            else:
                write(local, row)


def score(root, state, plan):
    cfg = state["config"]
    run = digest(plan)
    missing = []
    failures = []
    rows = []
    for i, candidate in enumerate(plan["candidates"]):
        result = {"round": plan["round"], "candidate": i, **candidate,
                  "parent": digest(plan["candidates"][0]["prompt"]),
                  "calls": 0, "seconds": 0, "tokens": 0, "unknown_usage": 0}
        for side in SIDES:
            folder = root / run / side
            hits = []
            usage = {"seconds": 0, "tokens": 0, "unknown_usage": 0, "calls": 0}
            for j, task in enumerate(cfg["tasks"]):
                path = folder / f"{i}-{j}.json"
                if not path.exists():
                    kind = "reserved" if path.with_suffix(".claim").exists() else "missing"
                    missing.append([side, i, task["id"], kind])
                    continue
                row = read(path)
                require((row["run"], row["side"], row["candidate"], row["task"]) ==
                        (run, side, i, task["id"]), "Conflicting record")
                usage["calls"] += 1
                usage["seconds"] += row["seconds"]
                usage["tokens"] += row["tokens"] or 0
                usage["unknown_usage"] += int(row["tokens"] is None)
                if row["error"] or row["answer"] not in cfg["labels"]:
                    failures.append([side, i, task["id"], row["error"]])
                    continue
                hits.append(int(row["answer"] == task["gold"]))
            result[side] = sum(hits) / len(hits) if len(hits) == len(cfg["tasks"]) else None
            result[side + "_hits"] = hits
            result[side + "_usage"] = usage
            for key, value in usage.items():
                result[key] += value
        rows.append(result)
    return rows, missing, failures


def decide(rows, minimum):
    base = rows[0]
    base["decision"] = "BASE"
    eligible = []
    for row in rows[1:]:
        gains = [row[side] - base[side] for side in SIDES]
        gain = sum(gains) / len(gains)
        row["gain"] = gain
        if min(gains) < 0 < max(gains):
            row["decision"] = "BRANCH"
        elif gain <= 0:
            row["decision"] = "NEGATIVE"
        elif gain + 1e-12 < minimum:
            row["decision"] = "RETEST"
        else:
            row["decision"] = "ALTERNATIVE"
            eligible.append(row)
    if not eligible:
        return base
    winner = max(eligible, key=lambda row: row["gain"])
    winner["decision"] = "KEEP"
    return winner


def merge(root):
    state = read(root / "state.json")
    cfg = state["config"]
    require(state["runner"] == digest(Path(__file__).read_text(encoding="utf-8")), "Runner changed")
    current = load_plan(root)
    require(current["study"] == digest(state), "Study changed")
    history = []
    parent = cfg["baseline"]
    for index in range(current["round"] + 1):
        plan = plan_for(state, index, parent)
        if index == current["round"]:
            require(plan == current, "Plan or inputs changed")
        rows, missing, failures = score(root, state, plan)
        history.extend(rows)
        if missing or failures:
            require(index == current["round"], "Prior round incomplete")
            for row in rows:
                row["decision"] = "INVALID" if None in (row["gpu"], row["api"]) else "PENDING"
            status = "HOLD"
            break
        parent = decide(rows, cfg["min_gain"])["prompt"]
        for row in rows[1:]:
            row["regressions"] = {
                side: [task["id"] for task, base, candidate in zip(
                    cfg["tasks"], rows[0][side + "_hits"], row[side + "_hits"])
                       if base and not candidate] for side in SIDES
            }
    else:
        status = "GO" if index + 1 < len(cfg["rounds"]) else "STOP"
    report = {"status": status, "study": digest(state), "live": state["live"], "round": index,
              "history": history, "missing": missing, "failures": failures,
              "planned": state["planned"], "cap": cfg["max_calls"],
              "completed": sum(r["calls"] for r in history), "selected_prompt": parent}
    write(root / "report.json", report)
    render(root, report)
    print(status, "completed", report["completed"], "missing", len(missing), "failed", len(failures))
    if status == "GO":
        publish(root, plan_for(state, index + 1, parent))
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "work", "merge", "loop", "collect"):
        command = commands.add_parser(action)
        command.add_argument("root", type=Path)
        if action == "collect":
            command.add_argument("source", type=Path)
            command.add_argument("side", choices=SIDES)
        if action in ("init", "work", "loop"):
            command.add_argument("--live", action="store_true")
        if action == "init":
            command.add_argument("config", type=Path)
        if action == "work":
            command.add_argument("side", choices=SIDES)
            command.add_argument("--shard", type=int, default=0)
            command.add_argument("--shards", type=int, default=1)
    args = parser.parse_args()
    if args.action == "init":
        initialize(args.config, args.root, args.live)
    elif args.action == "collect":
        collect(args.root, args.source, args.side)
    elif args.action == "work":
        work(args.root, args.side, args.shard, args.shards, args.live)
    elif args.action == "merge":
        if merge(args.root) == "HOLD":
            raise SystemExit(2)
    else:
        while True:
            with ThreadPoolExecutor(max_workers=2) as pool:
                jobs = [pool.submit(work, args.root, side, 0, 1, args.live) for side in SIDES]
                for job in jobs:
                    job.result()
            status = merge(args.root)
            if status == "HOLD":
                raise SystemExit(2)
            if status == "STOP":
                break


if __name__ == "__main__":
    main()
