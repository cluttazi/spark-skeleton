"""The same commit must give the same skeleton everywhere, and nothing of its owner may be in it.

    python3 -m unittest discover tests
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "spark_skeleton.py"
# If one of these changes, skeletons made before can no longer be compared with new ones: raise FORMAT in the program, then change it here
EXPECTED_ID = "6d71a54564"

FILES = {
    "jobs/load.py": '''from pyspark.sql import SparkSession, functions as F
from acmelib import acmehelper
spark = SparkSession.builder.appName("acmeapp").config("spark.sql.shuffle.partitions", 4711).getOrCreate()
# acmecomment
orders = spark.read.parquet("s3://acmebucket/orders")
big = orders.withColumn("acmeprice", F.col("acmeamount") * 4712).filter("acmeregion = 'acmeemea' AND acmeamount > 4713")
big.groupBy("acmeregion").agg(F.sum("acmeprice").alias("acmetotal")).write.mode("overwrite").saveAsTable("acmegold.acmetotals")
acmehelper("acmeunrelated")
''',
    "jobs/bom.py": '\ufeffdf = spark.table("acmebom").dropDuplicates(["acmekey"])\n',
    "jobs/lines.py": 'df = spark.sql("""SELECT acmea,\n  count(*) FROM acmet\nGROUP BY acmea""").withColumn("acmenote", lit("""acmeone\nacmetwo"""))\n',
    "jobs/ünïcode.sql": "SELECT acmea, `acme b` FROM acmeschema.acmetable -- acmecomment\nWHERE acmed = 'acmetext' AND acmee > 4714;\nSELECT 1;\n",
    "src/Main.scala": 'import org.apache.spark.sql.functions._\nobject AcmeMain {\n  // acmecomment\n  val acmedf = spark.table("acmescala.acmet")\n    .groupBy("acmek").count()\n  spark.sql(s"""select * from acmex\n    where acmey = $acmez""")\n}\n',
    "note.ipynb": json.dumps({"cells": [{"cell_type": "code", "source": ["%sql\n", "SELECT acmenb FROM acmenbtable"]}, {"cell_type": "code", "source": "df = spark.table('acmenb2').repartition(4715)"}, {"cell_type": "markdown", "source": "acmemarkdown spark"}]}),
    "broken.txt": "spark acmetxt\n",
    "requirements.txt": "pyspark==3.5.1\npandas==2.2.0\n",
}
# Names and values of the owner that are words of Spark too, and queries in every place where they are found
BUSINESS = {
    "a.py": '''from pyspark.sql import functions as F
q = """SELECT cost, location AS source, user.role, sum(position) percent FROM product JOIN target USING (user) WHERE cost > 4711 AND status = 'complete' AND kind IN ('product', 'user') ORDER BY name"""
cond = "cost > 4712 AND location = 'host'"
df = spark.sql(q).filter(cond).groupBy("product", "user").agg(F.sum("cost"), F.max("position").alias("rank")).filter(F.col("status") == "complete")
df.withColumn("cost", F.lit("error")).join(df, "rate").select(df.product, df.user, "location").write.format("parquet").mode("overwrite").option("header", "true").saveAsTable("product")
x = Row(user=1, product="host", cost="console")
def get(): return "MERGE INTO product USING source ON product.position = source.position WHEN MATCHED THEN DELETE"
run("INSERT INTO product SELECT * FROM source")
log.info("Drop table product")
''',
    "b.py": '''class Repo:
    """Select the cost from the product"""
    base = "SELECT cost FROM product"
    def run(self, spark, day):
        table = "sales.orders"; when = datetime.now()
        q = f"SELECT user FROM {table} WHERE day = '{day}'"
        q += " AND status = 'complete' ORDER BY cost"
        parts = ["SELECT cost", "FROM location"]
        return spark.sql(q), spark.sql(" ".join(parts)), spark.sql(self.base)
''',
    "only_queries.py": 'QUERIES = {"cost": "SELECT cost FROM product WHERE user = 4713"}\n',
    "nothing.py": 'print("select the user")\n',
    "q.txt": "-- the cost of a product\nSELECT cost FROM product\n",
    "letter.txt": "Select the best user and call the host.\n",
    "ddl.sql": "CREATE TABLE cost (user STRING COMMENT 'the user', location INT) USING DELTA PARTITIONED BY (location);\nDESCRIBE HISTORY cost;\nSHOW PARTITIONS user;\nSET spark.sql.shuffle.partitions = 4714;\n",
    "Q.scala": 'object Jobs {\n  val q = s"""SELECT cost FROM product WHERE status = \'complete\' AND x = $y"""\n  val df = spark.sql(q).groupBy("product").agg(Map("user" -> "max")).join(o, Seq("rate"), "left").select(d.user)\n}\n',
    "R.java": 'class Reports {\n  static final String Q = "SELECT cost "\n      + "FROM product WHERE status = \'complete\'";\n  Dataset<Row> x = spark.sql(Q).select("cost");\n}\n',
}
NEWER = 'df = spark.table(f"acme_{acmecfg["acmename"]}")\n'  # only Python 3.12 and newer can read it


def git(at, *a, **k):
    return subprocess.run(["git", "-C", str(at), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *a], check=True, capture_output=True, **k).stdout


class Skeleton(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, self.tmp, True); self.runs = 0
        self.repo = self.make(FILES)

    def make(self, files, name="acmerepo"):
        repo = self.tmp / name; repo.mkdir(); git(repo, "init", "-q"); git(repo, "config", "core.autocrlf", "false")
        for path, text in files.items(): p = repo / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode("utf-8"))
        git(repo, "add", "."); git(repo, "commit", "-qm", "acmemessage"); return repo

    def run_it(self, repo=None, python=sys.executable, env=None, more=()):
        """(process, OUT, PRIVATE)"""
        self.runs += 1; out, private = (self.tmp / f"{x}{self.runs}" for x in ("out", "private"))
        r = subprocess.run([python, str(PROGRAM), str(repo or self.repo), str(out), str(private), *more], capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, **(env or {})}); return r, out, private

    def id(self, *a, **k):
        r, out, _ = self.run_it(*a, **k); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); found = re.search(r"^SKELETON (\w+):", r.stdout, re.M)[1]
        self.assertEqual(found, hashlib.sha256(b"".join(p.name.encode() + b"\0" + p.read_bytes() for p in sorted(out.iterdir(), key=lambda p: p.name))).hexdigest()[:10]); return found

    def test_known_result(self): self.assertEqual(self.id(), EXPECTED_ID)

    def test_order_of_sets(self): self.assertEqual({self.id(env={"PYTHONHASHSEED": s}) for s in ("0", "1", "2")}, {EXPECTED_ID})

    def test_language_of_the_system(self): self.assertEqual(self.id(env={"LC_ALL": "POSIX", "LANG": "", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}), EXPECTED_ID)

    def test_warnings_as_errors(self): self.assertEqual(self.id(env={"PYTHONWARNINGS": "error"}), EXPECTED_ID)

    def test_from_a_folder_inside(self): self.assertEqual(self.id(self.repo / "jobs"), EXPECTED_ID)

    def test_line_ends_of_windows(self):
        subprocess.run(["git", "-c", "core.autocrlf=true", "clone", "-q", str(self.repo), str(self.tmp / "crlf")], check=True, capture_output=True)
        self.assertIn(b"\r\n", (self.tmp / "crlf/jobs/lines.py").read_bytes()); self.assertEqual(self.id(self.tmp / "crlf"), EXPECTED_ID)

    def test_changes_that_are_not_committed(self):
        (self.repo / "jobs/load.py").write_text("spark.range(1)\n"); (self.repo / "note.ipynb").unlink(); (self.repo / "new.py").write_text("spark.range(1)\n")
        r, _, _ = self.run_it(); self.assertIn("NOTE: there are changes that are not committed", r.stdout); self.assertIn(EXPECTED_ID, r.stdout)

    def test_every_python(self):
        """The same skeleton, or none"""
        newer = self.make({**FILES, "newer.py": NEWER}, "newer"); ids = set()
        for minor in range(9, 20):
            python = shutil.which(f"python3.{minor}")
            if not python: continue
            with self.subTest(python=python):
                self.assertEqual(self.id(python=python), EXPECTED_ID)
                if minor >= 12: ids.add(self.id(newer, python=python)); continue
                r, out, _ = self.run_it(newer, python=python); self.assertEqual(r.returncode, 1); self.assertIn(f"STOP: Python 3.{minor} cannot read 1 files", r.stderr); self.assertFalse(out.exists())
        self.assertLessEqual(len(ids), 1)

    def test_nothing_of_the_owner(self):
        r, out, private = self.run_it(); every = "\n".join(p.read_text(encoding="utf-8") for p in out.iterdir())
        self.assertNotRegex(every.lower(), r"acme|471\d|ünï"); self.assertNotIn(git(self.repo, "rev-parse", "HEAD").decode().strip()[:7], every)
        self.assertIn("jobs/ünïcode.sql", json.loads((private / "map.json").read_text(encoding="utf-8"))["files"].values())
        self.assertIn('.groupBy("n', every); self.assertIn("spark.sql.shuffle.partitions", every); self.assertEqual(json.loads((out / "manifest.json").read_text())["spark_version"], "3.5.1")

    def test_no_business_words(self):
        """Not even if they are words of Spark"""
        r, out, private = self.run_it(self.make(BUSINESS, "business"), more=("--spark-version", "4.0.0")); self.assertEqual(r.returncode, 0, r.stderr); every = "\n".join(p.read_text() for p in out.glob("*.skel"))
        self.assertNotRegex(every, r"(?i)\b(cost|location|user|product|role|position|percent|target|status|complete|host|error|console|rate|name|orders|sales|best|day)\b|471\d")
        self.assertNotRegex(every, r'"(source|rank)"')

    def test_queries_are_found(self):
        r, out, private = self.run_it(self.make(BUSINESS, "business"), more=("--spark-version", "4.0.0")); files = {n: (out / f"{k}.skel").read_text() for k, n in json.loads((private / "map.json").read_text())["files"].items()}
        self.assertEqual(set(files), set(BUSINESS) - {"nothing.py", "letter.txt"})
        for name, parts in {"a.py": ["sql`SELECT n", "SUM".lower() + " ( n", "> INT AND", "return sql`MERGE INTO", "(sql`INSERT INTO", '.format("parquet").mode("overwrite").option("header", "true")'], "b.py": ["fstring(sql`SELECT", "+= sql`AND n", "[sql`SELECT", " = sql`SELECT"], "only_queries.py": [": sql`SELECT"], "q.txt": ["sql`SELECT"],
            "ddl.sql": [" STRING COMMENT s", "USING DELTA PARTITIONED BY (", "DESCRIBE HISTORY n", "SHOW PARTITIONS n", 'SET "spark.sql.shuffle.partitions" = INT'], "Q.scala": ["= sql`SELECT", '"max"', '"left"'], "R.java": ["sql`SELECT n", "+ sql`FROM n"]}.items():
            for part in parts: self.assertIn(part, files[name], name)
        self.assertEqual(len(files["b.py"].splitlines()), 9)  # not the time, and not the comment

    def test_keys_are_found_but_not_shown(self):
        key = "AKIA" + "Q7" * 8; (self.repo / "k.py").write_text(f'spark.conf.set("a", "{key}")\n'); git(self.repo, "add", "."); git(self.repo, "commit", "-qm", "1"); git(self.repo, "rm", "-q", "k.py"); git(self.repo, "commit", "-qm", "2"); git(self.repo, "config", "diff.noprefix", "true")
        r, out, private = self.run_it(); self.assertIn("AWS access key | k.py, only in the history", r.stdout)
        for text in (r.stdout, r.stderr, *(p.read_text(encoding="utf-8") for d in (out, private) for p in d.iterdir())): self.assertNotIn(key, text)

    def test_repository_is_not_changed(self):
        before = {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.repo.rglob("*") if p.is_file()}; self.run_it()
        self.assertEqual(before, {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.repo.rglob("*") if p.is_file()})

    def test_only_one_argument(self):
        home = self.tmp.resolve() / "home"; home.mkdir(); env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home)}
        for _ in range(2): r = subprocess.run([sys.executable, str(PROGRAM), str(self.repo)], capture_output=True, encoding="utf-8", env=env); self.assertEqual(r.returncode, 0, r.stderr)
        results = home / "spark-skeleton-results"; self.assertEqual([p.name for p in results.iterdir()], [EXPECTED_ID]); self.assertEqual({p.name for p in (results / EXPECTED_ID).iterdir()}, {"skeleton", "private"})
        self.assertIn(str(results / EXPECTED_ID / "skeleton"), r.stdout); _, out, _ = self.run_it(); same = lambda d: {p.name: p.read_bytes() for p in d.iterdir()}; self.assertEqual(same(results / EXPECTED_ID / "skeleton"), same(out))

    def test_clear_words_when_something_is_missing(self):
        r, _, _ = self.run_it(env={"PATH": str(self.tmp)}); self.assertEqual(r.returncode, 1); self.assertTrue(r.stderr.startswith("STOP: git is not installed"), r.stderr)
        for folder in (self.tmp, self.tmp / "no such folder"): r, _, _ = self.run_it(folder); self.assertEqual(r.returncode, 1); self.assertTrue(r.stderr.startswith(f"STOP: git cannot read {folder.resolve()}: "), r.stderr)

    def test_check_knows_every_word_that_can_be_shown(self):
        """Else one line, such as option("lineSep", "\\r\\n"), would stop the whole skeleton"""
        code = "import importlib.util, pathlib, sys\ns = importlib.util.spec_from_file_location('sk', sys.argv[1]); sk = importlib.util.module_from_spec(s); s.loader.exec_module(sk); out = pathlib.Path(sys.argv[2])\n" \
            "lines = [sk.text(v, shown=k) for k in sk.KINDS.values() for v in sorted(k)] + [json for v in sorted(sk.PLAIN) for json in [sk.text(v)]] + sorted(sk.HARD | sk.COMMANDS | sk.TYPES | sk.UNITS | sk.FORMATS | sk.OPENERS | set(sk.PHRASES) | sk.PROPERTIES | sk.BARE)\n" \
            "(out / 'f1.skel').write_text('\\n'.join('L1 ' + l for l in lines)); bad = sk.check(out); print(len(lines), [lines[int(b.split(':')[1]) - 1] for b in bad])\n" \
            "(out / 'f1.skel').write_text('L1 v1.acme()\\nL2 \"acme\"\\nL3 sql`SELECT acme`\\nL4 v1\\n'); print(sk.check(out))"
        r = subprocess.run([sys.executable, "-c", code, str(PROGRAM), str(self.tmp)], capture_output=True, encoding="utf-8"); shown, wrong = r.stdout.splitlines()
        self.assertTrue(shown.endswith(" []") and int(shown.split()[0]) > 500, shown); self.assertEqual(wrong, "['f1.skel:1', 'f1.skel:2', 'f1.skel:3']")

    def test_line_ends_as_an_option(self): self.assertRegex(self.id(self.make({"a.py": 'spark.read.option("lineSep", "\\r\\n").csv(x)\ndf.select(F.trunc("d", "yy"))\n'}, "ends"), more=("--spark-version", "3.5.1")), r"\w{10}")

    def test_a_folder_that_is_there_is_kept(self):
        mine = self.tmp / "mine"; mine.mkdir(); (mine / "letter").write_text("x"); r = subprocess.run([sys.executable, str(PROGRAM), str(self.repo), str(mine), str(self.tmp / "p")], capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 1); self.assertIn("is there already", r.stderr); self.assertEqual((mine / "letter").read_text(), "x")

    def test_deeply_nested_code(self):
        """As deep as the program allows, with the stack that it asks for"""
        deep = self.make({"deep.py": "df = spark.table('x')" + ".withColumn('a', b)" * 990 + "\nif a: b\n" + "elif a: spark.range(1)\n" * 1900}, "deep"); r, _, _ = self.run_it(deep, more=("--spark-version", "3.5.1")); self.assertEqual(r.returncode, 0, r.stderr[-300:]); self.assertIn("not read: nothing", r.stdout)

    def test_no_commit(self):
        empty = self.tmp / "empty"; empty.mkdir(); git(empty, "init", "-q"); r, _, _ = self.run_it(empty); self.assertEqual(r.returncode, 1); self.assertIn("STOP", r.stderr)


class Prompt(unittest.TestCase):
    def test_prompt_has_this_program(self):
        prompt = (ROOT / "PROMPT.md").read_bytes().decode("utf-8"); program = PROGRAM.read_bytes(); hint = "run python3 make_prompt.py"
        self.assertEqual(prompt.split("\nBEGIN PROGRAM\n")[-1].split("END PROGRAM\n")[0].encode("utf-8"), program, hint); self.assertIn(f"\n`{hashlib.sha256(program).hexdigest()}`\n", prompt, hint)


if __name__ == "__main__": unittest.main()
