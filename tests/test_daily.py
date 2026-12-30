"""The daily run, without the network"""
import importlib.util, unittest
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


class Costs(unittest.TestCase):
    def test_no_github_actions(self): self.assertFalse((daily.ROOT / ".github" / "workflows").exists(), "GitHub Actions is not allowed here: it can cost money")


if __name__ == "__main__": unittest.main()
