#!/usr/bin/env bash
#SBATCH --ntasks=1
#SBATCH --time=02:00:00
set -euo pipefail
umask 077
python skills/topconf-auto-experiment/scripts/draft.py --execute "$@"
