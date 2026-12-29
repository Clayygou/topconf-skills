"""Offline end-to-end checks for the two-endpoint experiment runner."""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/topconf-auto-experiment"
SCRIPT = SKILL / "scripts/experiment.py"
DEMO = SKILL / "examples/demo.json"


class Experiments(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "study"
        self.env = os.environ.copy()

    def call(self, *args, status=0):
        proc = subprocess.run([sys.executable, "-X", "utf8", SCRIPT, *args], capture_output=True,
                              encoding="utf-8", env=self.env, timeout=30)
        self.assertEqual(proc.returncode, status, proc.stderr)
        return proc.stdout

    def report(self):
        return json.loads((self.root / "report.json").read_text())

    def test_loop_and_resume(self):
        self.call("init", self.root, DEMO)
        self.call("loop", self.root)
        report = self.report()
        self.assertEqual(report["completed"], 40)
        self.assertEqual(report["history"][1]["decision"], "KEEP")
        self.assertEqual(report["history"][3]["prompt"], report["history"][1]["prompt"])
        self.assertEqual(report["status"], "STOP")
        self.call("loop", self.root)
        self.assertEqual(report, self.report())
        self.assertTrue((self.root / "report.html").is_file())

    def test_separate_shards_and_reconciliation(self):
        self.call("init", self.root, DEMO)
        worker = self.root.parent / "worker"
        worker.mkdir()
        (worker / "plan.json").write_bytes((self.root / "plan.json").read_bytes())
        packet = json.loads((worker / "plan.json").read_text())
        self.assertNotIn("gold", packet["plan"]["tasks"][0])
        with ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(self.call, "work", worker, "gpu", "--shards", "2",
                                "--shard", i) for i in ("0", "1", "1")]
            for job in jobs:
                job.result()
        folder = packet["fingerprint"]
        self.call("collect", self.root, worker, "gpu")
        self.call("collect", self.root, worker, "gpu")
        record = worker / folder / "gpu/0-0.json"
        row = json.loads(record.read_text())
        row["tokens"] = 100
        record.write_text(json.dumps(row))
        self.call("collect", self.root, worker, "gpu", status=1)
        self.call("merge", self.root, status=2)
        self.assertEqual(len(self.report()["missing"]), 12)
        self.call("work", self.root, "api")
        self.call("merge", self.root)
        self.assertEqual(self.report()["status"], "GO")
        self.assertEqual(self.report()["completed"], 24)

    def test_budget_and_drift(self):
        config = json.loads(DEMO.read_text())
        config["max_calls"] = 39
        altered = self.root.parent / "altered.json"
        altered.write_text(json.dumps(config))
        self.call("init", self.root, altered, status=1)
        self.assertFalse(self.root.exists())
        self.call("init", self.root, DEMO)
        path = self.root / "plan.json"
        path.write_text(path.read_text().replace("good", "changed"))
        self.call("work", self.root, "api", status=1)

    def test_http_and_failure(self):
        calls = []

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                calls.append((body, self.headers.get("Authorization")))
                answer = "invalid" if body["model"] == "remote-model" else "yes"
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"choices": [{"message": {"content": answer}}],
                                             "usage": {"total_tokens": 9}}).encode())

        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for side in ("GPU", "API"):
                    self.env[f"TOPCONF_{side}_URL"] = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
                    self.env[f"TOPCONF_{side}_KEY"] = "mock-secret"
                self.call("init", self.root, DEMO, "--live")
                self.call("loop", self.root, status=1)
                self.assertEqual(len(calls), 0)
                self.call("loop", self.root, "--live", status=2)
                self.call("loop", self.root, "--live", status=2)
                self.assertEqual(len(calls), 24)
                self.assertEqual(len(self.report()["failures"]), 12)
                self.assertEqual(self.report()["history"][0]["tokens"], 72)
                self.assertTrue(all(auth == "Bearer mock-secret" for _, auth in calls))
                for path in self.root.rglob("*.json"):
                    self.assertNotIn("mock-secret", path.read_text())
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
