"""Prepare shared questions and variable instructions for remote generation."""
import json
import sys
from pathlib import Path

cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
instruction = cfg["params"]["instruction"]
samples = [{"id": str(i), "prompt": f"What is 1 + 2 times the square of {x}?",
            "instruction": instruction} for i, x in enumerate([-0.85, 0.65])]
out = {"metrics": {"prompt_chars": len(instruction)}, "samples": samples}
Path(sys.argv[2]).write_text(json.dumps(out), encoding="utf-8")
