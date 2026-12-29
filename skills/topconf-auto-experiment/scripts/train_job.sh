#!/usr/bin/env bash
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --time=01:00:00
set -euo pipefail
unset TOPCONF_API_KEY TOPCONF_GPU_KEY
python skills/topconf-auto-experiment/scripts/study.py work "${1:?study directory}" \
  --execute --device cuda --shard "${SLURM_ARRAY_TASK_ID:-0}" --shards "${SLURM_ARRAY_TASK_COUNT:-1}"
