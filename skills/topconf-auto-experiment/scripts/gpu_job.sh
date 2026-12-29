#!/usr/bin/env bash
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --time=01:00:00
set -euo pipefail

# Submit from the repository root on a node with vLLM and cached weights.
root=${1:?pass the worker directory}
: "${TOPCONF_MODEL_PATH:?set the local model directory}"
script=skills/topconf-auto-experiment/scripts/experiment.py
model=$(python -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8"))["plan"]["models"]["gpu"])' "$root/plan.json")
port=$(( ${TOPCONF_PORT:-8000} + ${SLURM_ARRAY_TASK_ID:-0} ))
export TOPCONF_GPU_URL="http://127.0.0.1:$port/v1/chat/completions"
unset TOPCONF_API_KEY TOPCONF_GPU_KEY
python -c 'import socket,sys; socket.create_server(("127.0.0.1",int(sys.argv[1]))).close()' "$port"
vllm serve "$TOPCONF_MODEL_PATH" --host 127.0.0.1 --port "$port" --served-model-name "$model" &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
for attempt in {1..120}; do
    kill -0 "$server"
    if curl --silent --fail --max-time 2 "http://127.0.0.1:$port/health" >/dev/null; then
        python "$script" work "$root" gpu --live --shard "${SLURM_ARRAY_TASK_ID:-0}" --shards "${SLURM_ARRAY_TASK_COUNT:-1}"
        exit 0
    fi
    sleep 5
done
echo "vLLM startup timed out" >&2
exit 1
