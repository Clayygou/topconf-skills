"""Offline checks for skill structure, links and scripts."""
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
NAMES = sorted(path.parent.name for path in SKILLS.glob("*/SKILL.md"))
SCRIPTS = {name: SKILLS / path for name, path in {
    "arxiv": "topconf-literature/scripts/arxiv_search.py",
    "voice": "topconf-author-voice/scripts/check_revision.py",
    "blind": "topconf-blind-ranking/scripts/blind_review.py",
    "pptx": "topconf-figure-pptx/scripts/build_pptx.py",
}.items()}


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*args, **environment):
    return subprocess.run([sys.executable, "-B", *map(str, args)], cwd=ROOT, text=True,
                          encoding="utf-8", capture_output=True,
                          env={**os.environ, "PYTHONUTF8": "1", **environment})


arxiv = load(SCRIPTS["arxiv"])
installer = load(ROOT / "tools" / "install.py")


class Structure(unittest.TestCase):
    def test_frontmatter(self):
        self.assertTrue(NAMES)
        for name in NAMES:
            with self.subTest(name):
                text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertRegex(text, rf"\A---\nname: {name}\ndescription: \S.*\n---\n")

    def test_links(self):
        for path in [*ROOT.glob("*.md"), *SKILLS.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
                target = link.split("#")[0]
                if not target or re.match(r"[a-z]+:", target):
                    continue
                with self.subTest(file=path.name, link=link):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(resolved.exists())
                    if SKILLS in path.parents:
                        self.assertIn(SKILLS, resolved.parents, "breaks once installed")

    def test_script_references(self):
        for path in SKILLS.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\btools/\w+\.py", path)
            folder = SKILLS / path.relative_to(SKILLS).parts[0]
            for owner, script in re.findall(r"(topconf-[\w-]+/)?(scripts/\w+\.py)", text):
                with self.subTest(file=str(path), script=script):
                    self.assertTrue(((SKILLS / owner if owner else folder) / script).is_file())

    def test_readmes_list_every_skill(self):
        for filename in ("README.md", "README.en.md"):
            text = (ROOT / filename).read_text(encoding="utf-8")
            self.assertIn(f"**{len(NAMES)} ", text)
            for name in NAMES:
                self.assertIn(f"skills/{name}/SKILL.md", text)
            for script in re.findall(r"python ((?:skills|tools)/\S+\.py)", text):
                self.assertTrue((ROOT / script).is_file(), script)


ENTRY = """<entry><id>http://arxiv.org/abs/{id}</id><title>A
  title</title><published>2026-10-02T10:50:06Z</published><updated>2026-10-03T00:00:00Z</updated>
<summary> Some  text </summary><x:primary_category term="cs.IR"/></entry>"""


def feed(*ids, total=None):
    return ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:x="http://arxiv.org/schemas/atom" '
            'xmlns:o="http://a9.com/-/spec/opensearch/1.1/">'
            f"<o:totalResults>{len(ids) if total is None else total}</o:totalResults>"
            + "".join(ENTRY.format(id=item) for item in ids) + "</feed>").encode()


PAGE = """<nav><h2>Contents</h2><p>gadget menu</p></nav>
<h1 class="ltx_title ltx_title_document">Paper</h1><p>Intro template.</p>
<h2 class="ltx_title ltx_title_section">1 Method</h2><p>Plain gadget
<math alttext="x&gt;1"><mi>zz</mi><annotation>junk</annotation></math> late.</p>
<h2 class="ltx_title ltx_title_bibliography">References</h2><li>Cited gadget</li>
<h2 class="ltx_title ltx_title_appendix"><span>Appendix A </span>Controls</h2>
<h3 class="ltx_title ltx_title_subsection">A.1 Simple rule</h3>
<table><tr><td>gadget</td><td>0.97</td></tr></table>
<h2>Instructions for reporting errors</h2><p>site gadget</p>"""


class ArxivSearch(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(arxiv.time, "sleep")
        self.sleep = patcher.start()
        self.addCleanup(patcher.stop)

    def call(self, *args, **patches):
        out, err = io.StringIO(), io.StringIO()
        patches.setdefault("fetch", mock.Mock(side_effect=AssertionError("network call")))
        with mock.patch.multiple(arxiv, **patches), redirect_stdout(out), redirect_stderr(err):
            code = arxiv.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_dates(self):
        self.assertEqual(arxiv.months_before(date(2026, 8, 31), 6), date(2026, 2, 28))
        self.assertEqual(arxiv.months_before(date(2027, 1, 15), 6), date(2026, 7, 15))
        self.assertEqual(arxiv.months_before(date(2026, 12, 1), 12), date(2025, 12, 1))

    def test_query(self):
        window = (date(2026, 1, 2), date(2026, 3, 4))
        self.assertEqual(arxiv.build_query('"tool use" retry', *window, ["cs.CL", "cs.LG"]),
                         '(all:"tool use" AND all:retry) AND (cat:cs.CL OR cat:cs.LG) '
                         "AND submittedDate:[202601020000 TO 202603042359]")
        self.assertTrue(arxiv.build_query("ti:a OR abs:b", *window).startswith("(ti:a OR abs:b) AND"))
        with self.assertRaises(ValueError):
            arxiv.build_query("  ", *window)

    def test_feed_and_merge(self):
        total, papers = arxiv.parse_feed(feed("2610.00001v2", "cs/0112017v1", total=9))
        self.assertEqual((total, papers[0]["id"], papers[0]["version"], papers[1]["id"]),
                         (9, "2610.00001", "v2", "cs/0112017"))
        self.assertEqual((papers[0]["title"], papers[0]["abstract"]), ("A title", "Some text"))
        merged = arxiv.merge([(1, papers), (2, papers[1:])])
        self.assertEqual([(item["id"], item["queries"]) for item in merged],
                         [("cs/0112017", [1, 2]), ("2610.00001", [1])])

    def test_failed_query_is_not_zero_matches(self):
        def fetch(url, **_):
            if "broken" in url:
                raise arxiv.FetchError("HTTP 503")
            return feed("2610.00001v1", total=80) if "good" in url else feed()
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "new" / "recent.md"
            code, _, err = self.call("search", "good", "broken", "empty", "--out", str(out), fetch=fetch)
            report = json.loads(out.with_suffix(".json").read_text(encoding="utf-8"))
            self.assertIn("2610.00001", out.read_text(encoding="utf-8"))
        self.assertEqual(code, 1)
        self.assertIn("1 of 3 queries failed", err)
        good, broken, empty = report["queries"]
        self.assertEqual((good["status"], good["total"]), ("truncated", 80))
        self.assertIsNone(broken["total"])
        self.assertEqual(empty["total"], 0)
        self.assertIn("no match", empty["status"])

    def test_empty_page_with_nonzero_total_fails(self):
        with mock.patch.object(arxiv, "fetch", return_value=feed(total=5)):
            with self.assertRaises(arxiv.FetchError):
                arxiv.run_query("all:x", 10)

    def test_fetch_retries_only_temporary_errors(self):
        def failing(code):
            return mock.Mock(side_effect=urllib.error.HTTPError("u", code, "m", {}, None))
        for code, calls in ((429, 4), (503, 4), (404, 1)):
            opener = failing(code)
            with self.subTest(code), mock.patch.object(arxiv.urllib.request, "urlopen", opener):
                with self.assertRaises(arxiv.FetchError):
                    arxiv.fetch("https://example.invalid")
                self.assertEqual(opener.call_count, calls)

    def test_paper_sections(self):
        paper = arxiv.parse_paper(PAGE)
        self.assertEqual([block for block in paper.blocks if "gadget" in block[2]], [
            ("1 Method", False, "Plain gadget x>1 late."),
            ("References", False, "Cited gadget"),
            ("A.1 Simple rule", True, "gadget | 0.97")])
        self.assertNotIn("junk", str(paper.blocks))

    def test_read_lists_appendix_first_and_matches_words(self):
        page = {"fetch": lambda url, **_: PAGE.encode()}
        code, out, _ = self.call("read", "https://arxiv.org/abs/2610.00001v2", "--find", "gadget", "late", **page)
        self.assertEqual(code, 0)
        self.assertIn("gadget: 3 passages, 1 in appendices\n- [appendix] A.1 Simple rule", out)
        self.assertIn("late: 1 passages", out)
        _, out, _ = self.call("read", "2610.00001", "--find", "late", "--regex", **page)
        self.assertIn("late: 2 passages", out)

    def test_read_without_html_is_an_error(self):
        def fetch(url, **_):
            raise arxiv.FetchError("HTTP 404", 404)
        code, _, err = self.call("read", "2610.00001", "--find", "x", fetch=fetch)
        self.assertEqual(code, 2)
        self.assertIn("arxiv.org/pdf/2610.00001", err)
        self.assertEqual(self.call("read", "../etc")[0], 2)


class Install(unittest.TestCase):
    def test_install_update_and_backup(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "skills"
            other = target / "unrelated" / "SKILL.md"
            other.parent.mkdir(parents=True)
            other.write_text("mine")
            args = ["--target", str(target)]
            with redirect_stdout(io.StringIO()):
                self.assertEqual(installer.main([*args, "--check"]), 1)
                self.assertEqual(sorted(p.name for p in target.iterdir()), ["unrelated"])
                self.assertEqual(installer.main(args), 0)
                self.assertEqual(installer.main([*args, "--check"]), 0)
                self.assertFalse((Path(folder) / "skills_backup").exists())
                edited = target / NAMES[0] / "SKILL.md"
                crlf = target / NAMES[1] / "SKILL.md"
                crlf.write_bytes(crlf.read_bytes().replace(b"\n", b"\r\n"))
                edited.write_text("local edit")
                self.assertEqual(installer.main(args), 0)
                self.assertEqual(installer.main([*args, "--check"]), 0)
            backups = list((Path(folder) / "skills_backup").glob("*/*"))
            self.assertEqual([path.name for path in backups], [NAMES[0]])
            self.assertEqual((backups[0] / "SKILL.md").read_text(), "local edit")
            self.assertEqual(other.read_text(), "mine")

    def test_failed_copy_restores_the_old_version(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "skills"
            old = target / NAMES[0] / "SKILL.md"
            old.parent.mkdir(parents=True)
            old.write_text("old")
            with mock.patch.object(installer.shutil, "copytree", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    installer.install(SKILLS, target, Path(folder) / "backups")
            self.assertEqual(old.read_text(), "old")


class Scripts(unittest.TestCase):
    def test_report_and_audit(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run("tools/report.py", "examples/paired.csv", folder, "--expected", 8)
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads((Path(folder) / "summary.json").read_text())
            self.assertAlmostEqual(summary["delta_pp"], 7.5)
            table = Path(folder) / "table.tex"
            result = run("tools/audit.py", "examples/paired.csv", folder, table)
            self.assertEqual(result.returncode, 0, result.stderr)
            table.write_text(table.read_text().replace("57.50", "58.50"))
            self.assertNotEqual(run("tools/audit.py", "examples/paired.csv", folder).returncode, 0)

    def test_revision_check(self):
        with tempfile.TemporaryDirectory() as folder:
            before, after = Path(folder) / "a.tex", Path(folder) / "b.tex"
            before.write_text("We gain 5.0% \\cite{x}. We may improve.", encoding="utf-8")
            after.write_text("We gain 6.0% \\cite{x}. We may improve.", encoding="utf-8")
            self.assertEqual(run(SCRIPTS["voice"], before, before).returncode, 0)
            result = run(SCRIPTS["voice"], before, after)
            self.assertEqual(result.returncode, 1)
            self.assertIn("6.0%", result.stdout)
            after.write_text("We gain \u22126.0% \\cite{x}. We may improve.", encoding="utf-8")
            result = run(SCRIPTS["voice"], before, after, PYTHONIOENCODING="gbk")
            self.assertNotIn("UnicodeEncodeError", result.stderr)
            self.assertIn("Token changes for review: 2", result.stdout)

    def test_blind_review(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder / "peers").mkdir()
            (folder / "draft.txt").write_text("draft")
            for index in range(2):
                (folder / "peers" / f"{index}.txt").write_text(f"peer {index}")
            output = folder / "review"
            result = run(SCRIPTS["blind"], "prepare", folder / "draft.txt", folder / "peers", output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotEqual(run(SCRIPTS["blind"], "summarize", output).returncode, 0)
            key = json.loads((output / "private-key.json").read_text())
            ballot = {name: {aspect: sorted(slots, key=lambda slot: slots[slot] != key["candidate"])
                             for aspect in load(SCRIPTS["blind"]).ASPECTS}
                      for name, slots in key["rounds"].items()}
            (output / "ballot.json").write_text(json.dumps(ballot))
            summary = json.loads(run(SCRIPTS["blind"], "summarize", output).stdout)
            self.assertEqual(summary["aspects"]["overall"]["ranks"], [1, 1, 1])

    @unittest.skipUnless(importlib.util.find_spec("pptx"), "python-pptx is not installed")
    def test_pptx(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run(SCRIPTS["pptx"], Path(folder) / "d.pptx", "Input", "Retrieval", "Decision")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreater((Path(folder) / "d.pptx").stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
