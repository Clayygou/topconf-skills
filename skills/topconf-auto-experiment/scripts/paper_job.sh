#!/usr/bin/env bash
#SBATCH --gres=gpu:1
#SBATCH --ntasks=1
#SBATCH --time=02:00:00
set -euo pipefail
umask 077
python skills/topconf-auto-experiment/scripts/paper.py run "${1:?planned directory}" --execute --device cuda
