"""Offline round trips from raw inputs to LaTeX."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "skills/topconf-auto-experiment"
SCRIPT = BASE / "scripts/draft.py"
EX = BASE / "examples"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Draft(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name)
        self.root = self.data / "result"

    def call(self, *args, status=0):
        proc = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, "--out", self.root, *args],
                              capture_output=True, encoding="utf-8", timeout=60, cwd=self.data)
        self.assertEqual(proc.returncode, status, proc.stderr)

    def test_tex_round_trip(self):
        src = EX / "intake/paper.tex"
        original = src.read_bytes()
        self.call(src, "--execute")
        self.assertEqual(original, src.read_bytes())
        filled = (self.root / "filled.tex").read_text(encoding="utf-8")
        self.assertIn(r"\begin{figure}", filled)
        self.assertIn(r"\begin{table}", filled)
        self.assertNotIn("TOPCONF_RESULTS", filled)
        self.assertNotIn("(-0)", filled)
        self.assertIn("interval includes zero", filled)
        ET.parse(self.root / "gain.svg")
        self.assertEqual(read(self.root / "trace.json")["comparisons"][0]["full_gain"], 0.5)
        (self.root / "run/report.json").write_text("{}")
        self.call("--fill")
        self.assertEqual((self.root / "filled.tex").read_text(encoding="utf-8"), filled)
        (self.root / "run/jobs/1/result.json").unlink()
        self.call("--fill", status=2)
        self.assertFalse((self.root / "filled.tex").exists())
        self.assertEqual(read(self.root / "trace.json")["status"], "HOLD")

    def test_chinese_idea_and_missing_inputs(self):
        self.call("--idea", "提升跨域泛化能力。", status=2)
        self.assertIn("boundary", read(self.root / "intake.json")["plan"]["claims"][0]["not_found"])
        self.assertFalse((self.root / "filled.tex").exists())

    def test_existing_scores_and_escaping(self):
        (self.data / "paired.csv").write_text("id,baseline,proposed\na,3,1\nb,4,2\n")
        self.call("--idea", r"Reduce loss by 10% & \input{bad}", "--direction", "min", "--execute")
        self.assertEqual(read(self.root / "trace.json")["comparisons"][0]["full_gain"], 2)
        output = (self.root / "filled.tex").read_text()
        self.assertNotIn(r"\input{bad}", output)
        self.assertIn(r"10\%", output)

    def test_retrieval_ties(self):
        task = {"query": "z", "documents": ["a", "b"], "relevant": [0]}
        (self.data / "retrieval.jsonl").write_text(json.dumps(task))
        self.call("--idea", "BM25 length normalization improves retrieval.", "--execute")
        self.assertEqual(read(self.root / "run/report.json")["summary"][0]["mean"], 0.75)

    def test_source_includes_and_data_drift(self):
        shutil.copytree(EX / "intake", self.data, dirs_exist_ok=True)
        (self.data / "main.tex").write_text(r"\begin{document}\input{intro}\end{document}")
        (self.data / "intro.tex").write_text("We improve classification using bigrams.")
        self.call("main.tex")
        (self.data / "dev.csv").write_text("changed")
        self.call("--execute", status=2)
        self.assertFalse((self.root / "filled.tex").exists())

    def test_component_markers(self):
        tex = self.data / "paper.tex"
        src = (EX / "intake/paper.tex").read_text()
        tex.write_text(src.replace("% TOPCONF_RESULTS",
                       "% TOPCONF_FIGURE\n% TOPCONF_ANALYSIS\n% TOPCONF_TABLE"))
        self.call(tex, "--data", EX / "intake", "--execute")
        filled = (self.root / "filled.tex").read_text()
        self.assertLess(filled.index(r"\begin{figure}"), filled.index(r"\begin{table}"))
        self.assertIn((self.root / "analysis.tex").read_text(), filled)

    def test_project(self):
        self.call("--idea", "A quadratic feature improves fit.", "--project", EX / "study.json", "--execute")
        self.assertEqual(len(read(self.root / "trace.json")["comparisons"]), 2)
        self.assertIn("paired seeds", (self.root / "results.tex").read_text())
