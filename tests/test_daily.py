"""The daily run, without the network"""
import importlib.util, subprocess, tempfile, unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("daily", Path(__file__).resolve().parent.parent / "daily/daily.py"); daily = importlib.util.module_from_spec(spec); spec.loader.exec_module(daily)


def project(name, stars=100, **other): return {"full_name": name, "stargazers_count": stars, "fork": False, "size": 1000, "language": "Python", "license": {"spdx_id": "MIT"}, **other}


class Choose(unittest.TestCase):
    def names(self, found, projects=()): return [f["full_name"] for f in daily.choose(found, projects)]

    def test_the_most_popular_first_and_each_once(self): self.assertEqual(self.names([project("a/small", 60), project("b/big", 900), project("a/small", 60), project("a/big", 900)]), ["a/big", "b/big", "a/small"])

    def test_what_may_not_be_used(self):
        self.assertEqual(self.names([project("a/fork", fork=True), project("a/none", license=None), project("a/gpl", license={"spdx_id": "GPL-3.0"}), project("a/huge", size=daily.LARGEST + 1), project("a/web", language="TypeScript"), project("Apache/Spark"), project("cluttazi/x"), project("a/ok")]), ["a/ok"])

    def test_what_was_done(self): self.assertEqual(self.names([project("A/Done"), project("a/skipped"), project("a/new")], [{"project": "a/done"}, {"project": "a/skipped", "id": None}]), ["a/new"])

    def test_only_owner_and_repo(self):
        for bad in ("x", "../x", "a/..", "a/b/c", "-a/b", "a/b c"): self.assertRaises(SystemExit, daily.clone, bad)


class License(unittest.TestCase):
    def repo(self, files):
        d = Path(tempfile.mkdtemp()); self.addCleanup(__import__("shutil").rmtree, d, True)
        for n, b in files.items(): (d / n).parent.mkdir(parents=True, exist_ok=True); (d / n).write_bytes(b)
        for a in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "x"]): subprocess.run(["git", "-C", str(d), "-c", "core.autocrlf=false", *a], check=True, capture_output=True)
        return d

    def test_the_notices_of_a_project_go_with_its_skeleton(self):
        d = self.repo({"LICENSE.txt": b"their license\r\n", "NOTICE": b"their notice", "licensed.py": b"x", "license/deep.txt": b"x", "src/LICENSE": b"x"}); files = daily.source(d, "a/b", "c0ffee", "MIT")
        self.assertEqual(sorted(files), ["LICENSE.txt", "NOTICE", "SOURCE.md"]); self.assertEqual(files["LICENSE.txt"], b"their license\r\n"); self.assertIn(b"https://github.com/a/b at commit c0ffee, which has the license MIT", files["SOURCE.md"]); self.assertIn(b"It was changed", files["SOURCE.md"])

    def test_no_license_no_skeleton(self): self.assertRaises(SystemExit, daily.source, self.repo({"a.py": b"x"}), "a/b", "c0ffee", "MIT")

    def test_our_own(self):
        self.assertIn("Apache License", (daily.ROOT / "LICENSE").read_text(encoding="utf-8"))
        for p in (daily.PROGRAM, daily.ROOT / "daily/daily.py"): self.assertIn("SPDX-License-Identifier: Apache-2.0", p.read_text(encoding="utf-8").splitlines()[1])


class Costs(unittest.TestCase):
    def test_no_github_actions(self): self.assertFalse((daily.ROOT / ".github" / "workflows").exists(), "GitHub Actions is not allowed here: it can cost money")


if __name__ == "__main__": unittest.main()
