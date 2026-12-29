"""Offline integration tests for general research jobs and independent judges."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "skills/topconf-auto-experiment"
STUDY = BASE / "scripts/study.py"
AUTO = BASE / "scripts/autopilot.py"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Study(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root = base / "run"
        self.packet = base / "packet"
        self.ex = base / "examples"
        shutil.copytree(BASE / "examples", self.ex)
        self.env = dict(os.environ, TOPCONF_GPU_MODEL="generator", TOPCONF_API_MODEL="judge")

    def cli(self, *args, status=0, script=STUDY):
        proc = subprocess.run([sys.executable, "-X", "utf8", script, *args],
                              env=self.env, encoding="utf-8", capture_output=True, timeout=40)
        self.assertEqual(proc.returncode, status, proc.stderr)

    def test_autopilot_training_and_resume(self):
        before = (self.ex / "train.py").read_bytes()
        args = (self.root, self.ex / "study.json", "--execute")
        self.cli(*args, script=AUTO)
        result = read(self.root / "report.json")
        self.assertEqual(result["completed_jobs"], 9)
        self.assertEqual(result["development_best"], "full")
        self.assertLess(result["summary"][1]["paired_gain"], 0)
        self.assertEqual(result["calls_returned"], 0)
        self.assertIn("abs(x)", (self.root / "changes.diff").read_text())
        self.assertEqual(before, (self.ex / "train.py").read_bytes())
        self.assertEqual(len(list(self.root.rglob("weights.json"))), 9)
        self.assertTrue((self.root / "summary.csv").exists())
        self.assertTrue((self.root / "report.html").exists())
        self.cli(*args, script=AUTO)
        self.assertEqual(read(self.root / "report.json"), result)

    def test_grid(self):
        cfg = self.ex / "expanded.json"
        self.cli(self.ex / "base.json", self.ex / "grid.json", cfg, script=AUTO.with_name("expand.py"))
        self.cli("init", self.root, cfg)
        jobs = read(self.root / "study.json")["plan"]["jobs"]
        self.assertEqual(len(jobs), 15)
        self.assertIn("x ** 3", jobs[-1]["files"]["train.py"])

    def test_bad_edits_and_budget(self):
        cfg = self.ex / "study.json"
        for old in ("missing_text", "x", "x * x"):
            c = read(BASE / "examples/study.json")
            edit = c["variants"][1]["edits"][0]
            edit.update(old=old, new="(")
            cfg.write_text(json.dumps(c))
            self.cli("init", self.root, cfg, status=1)
        c = read(BASE / "examples/study.json")
        c["max_jobs"] = 8
        cfg.write_text(json.dumps(c))
        self.cli("init", self.root, cfg, status=1)
        self.assertFalse(self.root.exists())
        self.cli(self.root, self.ex / "judge.json", "--execute", script=AUTO, status=1)

    def test_one_failed_job_keeps_evidence(self):
        with (self.ex / "train.py").open("a") as out:
            out.write("\nif cfg['seed'] == 7: raise RuntimeError()\n")
        self.cli(self.root, self.ex / "study.json", "--execute", script=AUTO, status=2)
        r = read(self.root / "report.json")
        self.assertEqual((r["status"], len(r["gaps"]), len(r["trials"])), ("HOLD", 3, 6))
        self.assertEqual(r["summary"], [])

    def test_shards_and_wrong_result(self):
        self.cli("init", self.root, self.ex / "study.json")
        self.cli("work", self.root, "--execute", "--shards", "2")
        self.cli("merge", self.root, status=2)
        self.assertEqual(len(read(self.root / "report.json")["gaps"]), 4)
        self.cli("work", self.root, "--execute", "--shards", "2", "--shard", "1")
        self.cli("merge", self.root)
        shutil.copyfile(self.root / "jobs/0/result.json", self.root / "jobs/1/result.json")
        self.cli("merge", self.root, status=1)

    def test_generate_and_judge(self):
        calls = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                calls.append(body["model"])
                answer = '{"score":0.75}' if body["model"] == "judge" else "An open response."
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"choices": [{"message": {"content": answer}}],
                                             "usage": {"total_tokens": 10}}).encode())

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for side in ("GPU", "API"):
                    self.env[f"TOPCONF_{side}_URL"] = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
                for example, expected in (("generate", 8), ("judge", 18)):
                    calls.clear()
                    root = self.root / example
                    packet = self.packet / example
                    self.cli("init", root, self.ex / (example + ".json"))
                    self.cli("work", root, "--execute")
                    self.cli("export", root, packet)
                    self.assertNotIn("files", read(packet / "packet.json")["data"])
                    self.cli("merge", root, "--packet", packet, status=2)
                    self.cli("evaluate", packet, status=2)
                    self.assertEqual(calls, [])
                    self.cli("evaluate", packet, "--live")
                    self.cli("evaluate", packet, "--live")
                    self.cli("merge", root, "--packet", packet)
                    report = read(root / "report.json")
                    self.assertEqual(len(calls), expected)
                    self.assertEqual(report["known_tokens"], expected * 10)
                    self.assertEqual(report["summary"][0]["judge_mean"], 0.75)
                    path = packet / "0-judge.json"
                    row = read(path)
                    row["answer"] = 2
                    path.write_text(json.dumps(row))
                    self.cli("merge", root, "--packet", packet, status=1)
            finally:
                server.shutdown()
                thread.join()
