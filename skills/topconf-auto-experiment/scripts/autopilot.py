"""Run trusted local experiments end to end. No external API backend."""
import argparse
import os
import shutil
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

from study import evaluate, init, load, packet, read, report, require, results, save, work, digest


def local_eval(root, model_path, folder, data):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    url = "http://127.0.0.1:" + port
    os.environ["TOPCONF_GPU_URL"] = url + "/v1/chat/completions"
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
    with (root / "server.log").open("ab") as log:
        proc = subprocess.Popen(["vllm", "serve", str(model_path), "--host", "127.0.0.1",
                                 "--port", port, "--served-model-name", model_path.name],
                                stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(120):
                require(proc.poll() is None, "Local model failed, inspect server.log")
                try:
                    with urllib.request.urlopen(url + "/health", timeout=2):
                        break
                except OSError:
                    time.sleep(5)
            else:
                raise TimeoutError("Local model startup")
            evaluate(folder, data, True)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("config", type=Path)
    p.add_argument("--execute", action="store_true", required=True)
    p.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    args = p.parse_args()
    args.shard, args.shards = 0, 1
    root = args.root.resolve()
    for key in list(os.environ):
        if key.upper().startswith(("TOPCONF_API_", "TOPCONF_GPU_", "OPENAI_", "ANTHROPIC_")):
            del os.environ[key]
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", WANDB_MODE="offline",
                      HF_HUB_DISABLE_TELEMETRY="1", VLLM_NO_USAGE_STATS="1")
    cfg = read(args.config)
    ev = cfg["evaluation"]
    if ev:
        require(ev["judge"] == "gpu" and ev["generator"] in (None, "gpu"),
                "Autopilot only accepts local GPU evaluation")
        model_path = Path(os.environ["TOPCONF_MODEL_PATH"]).resolve(strict=True)
        require(model_path.is_dir() and shutil.which("vllm") and args.device == "cuda",
                "Need local weights, vLLM and CUDA")
        os.environ["TOPCONF_GPU_MODEL"] = model_path.name
    if not root.exists():
        init(root, args.config)
    plan = load(root)
    if ev:
        ev["models"] = {"gpu": model_path.name}
    require(plan["config"] == cfg, "Config changed. Use a fresh directory")
    folder = root / "evaluation"
    try:
        work(root, plan, args)
        rows, gaps = results(root, plan)
        if ev and not gaps:
            data = packet(plan, rows)
            save(folder / "packet.json", {"data": data, "id": digest(data)})
            scores, _ = evaluate(folder, data, False)
            if None in scores:
                local_eval(root, model_path, folder, data)
    finally:
        rows, gaps = results(root, plan)
        report(root, plan, rows, gaps, folder)


if __name__ == "__main__":
    main()
