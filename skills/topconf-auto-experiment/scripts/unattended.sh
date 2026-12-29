#!/usr/bin/env bash
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --time=02:00:00
set -euo pipefail
umask 077
base=skills/topconf-auto-experiment
python "$base/scripts/autopilot.py" "${1:?private study directory}" \
  "${2:-$base/examples/neural.json}" --device cuda --execute
