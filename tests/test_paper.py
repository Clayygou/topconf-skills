"""Check the claim -> jobs -> evidence -> outline round trip offline."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[1] / "skills/topconf-auto-experiment"
EX = BASE / "examples"
SCRIPT = BASE / "scripts/paper.py"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Paper(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "study"

    def call(self, cmd, *args, status=0):
        proc = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, cmd, self.root, *args],
                              encoding="utf-8", capture_output=True, timeout=60)
        self.assertEqual(proc.returncode, status, proc.stderr)

    def test_round_trip(self):
        self.call("plan", EX / "base.json", EX / "claims.json")
        evidence = self.root / "evidence.json"
        self.assertEqual(read(evidence)["status"], "PLANNED")
        self.call("run", status=2)
        self.call("finish", status=2)
        self.assertEqual(read(evidence)["status"], "HOLD")
        self.call("run", "--execute")
        result = read(evidence)
        tests = result["claims"][0]["tests"]
        self.assertEqual([x["state"] for x in tests], ["MET", "MET"])
        self.assertAlmostEqual(tests[0]["gain"], tests[0]["variant"] - tests[0]["full"])
        self.call("audit", EX / "draft.md")
        self.assertIn("C1_T1 · MET", (self.root / "reverse.md").read_text(encoding="utf-8"))
        (self.root / "run/report.json").write_text("{}")
        self.call("finish")
        self.assertEqual(read(evidence), result)
        path = self.root / "run/jobs/3/result.json"
        row = read(path)
        row["output"]["metrics"]["mse"] = 0
        path.write_text(json.dumps(row))
        self.call("finish")
        self.assertEqual(read(evidence)["claims"][0]["tests"][0]["state"], "MIXED")
        path.unlink()
        self.call("finish", status=2)
        self.assertNotIn("gain", read(evidence)["claims"][0]["tests"][0])

    def test_negative_and_small(self):
        data = read(EX / "claims.json")
        tests = data["claims"][0]["tests"]
        tests[0]["expect"] = "variant"
        tests[1]["minimum"] = 1
        spec = self.root.parent / "custom.json"
        spec.write_text(json.dumps(data))
        self.call("plan", EX / "base.json", spec)
        self.call("run", "--execute")
        claim = read(self.root / "evidence.json")["claims"][0]
        self.assertEqual([x["state"] for x in claim["tests"]], ["OPPOSITE", "BELOW"])
        self.assertEqual(len(claim["unresolved"]), 2)

    def test_frozen_claims(self):
        self.call("plan", EX / "neural-base.json", EX / "neural-claims.json")
        path = self.root / "claims.json"
        data = read(path)
        data["link"]["paper"]["claims"][0]["tests"][0]["minimum"] = 0
        path.write_text(json.dumps(data))
        self.call("finish", status=1)
