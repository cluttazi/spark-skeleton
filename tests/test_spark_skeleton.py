"""The same commit must give the same skeleton everywhere, and nothing of its owner may be in it.

    python3 -m unittest discover tests
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAM = ROOT / "spark_skeleton.py"
# If one of these changes, skeletons made before can no longer be compared with new ones: raise FORMAT in the program, then change it here
EXPECTED_ID = "6de207878f"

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
            "ddl.sql": [" STRING COMMENT s", "USING DELTA PARTITIONED BY (", "DESCRIBE HISTORY n", "SHOW PARTITIONS n", 'SET "spark.sql.shuffle.partitions" = INT'], "Q.scala": ["= sql`SELECT", '"max"', '"left"'], "R.java": ["sql`SELECT n", " FROM n", " WHERE n"]}.items():
            for part in parts: self.assertIn(part, files[name], name)
        self.assertRegex(files["R.java"], r'= sql`SELECT n\d+(~\d+)? FROM n\d+(~\d+)? WHERE n\d+(~\d+)? = "n\d+(~\d+)?"`\n')  # one query, although it was written in two pieces
        self.assertEqual(len(files["b.py"].splitlines()), 9)  # not the time, and not the comment

    def test_keys_are_found_but_not_shown(self):
        key = "AKIA" + "Q7" * 8; (self.repo / "k.py").write_text(f'spark.conf.set("a", "{key}")\n'); git(self.repo, "add", "."); git(self.repo, "commit", "-qm", "1"); git(self.repo, "rm", "-q", "k.py"); git(self.repo, "commit", "-qm", "2"); git(self.repo, "config", "diff.noprefix", "true")
        r, out, private = self.run_it(); self.assertIn("AWS access key | k.py, only in the history", r.stdout)
        for text in (r.stdout, r.stderr, *(p.read_text(encoding="utf-8") for d in (out, private) for p in d.iterdir())): self.assertNotIn(key, text)

    def test_every_kind_of_key_is_found(self):
        """Also with the quick look that comes first. The keys are put together here, so that nobody takes them for real ones"""
        x = "Q7w8" * 20; keys = ["-----BEGIN RSA PRIV" + "ATE KEY-----", "AKIA" + "Q7" * 8, "ASIA" + "Q7" * 8, "ghp_" + x[:36], "github_pat_" + x[:50], "dapi" + "a1" * 16, "xoxb-" + x[:20], "AIza" + x[:35], "accountkey=" + x[:60] + "==", 'fs.azure.account.key.a.b", "' + x + '"', "?sig=" + x[:40], "sk-" + x[:30], "eyJ" + x[:20] + ".eyJ" + x[:20] + "." + x[:20], "ftp://me:" + x[:9] + "@h", "JDBC:a:b;PASSWORD=" + x[:9]]
        keys += [f'{n} = "{x[:9]}"' for n in ("password", "PASSWD", "pwd", "secret", "secret_key", "SecretKey", "api_key", "apikey", "access_key", "auth_token", "client_secret", "sfPassword")]
        repo = self.make({f"k{i:02}.txt": k + "\n" for i, k in enumerate(keys)} | {"a.py": "spark.range(1)\n"}, "keys"); r, _, _ = self.run_it(repo); self.assertEqual(r.returncode, 0, r.stderr); self.assertEqual(sorted(set(re.findall(r"\| k(\d+)\.txt:1$", r.stdout, re.M))), [f"{i:02}" for i in range(len(keys))])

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


class Api(unittest.TestCase):
    """What is Spark's own is shown, and what only looks like it is not. Every example is invented"""
    setUp, make, run_it = Skeleton.setUp, Skeleton.make, Skeleton.run_it

    def skeleton(self, files):
        """{file: its skeleton}"""
        r, out, private = self.run_it(self.make(files, "api"), more=("--spark-version", "4.0.0")); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); return {n: (out / f"{k}.skel").read_text(encoding="utf-8") for k, n in json.loads((private / "map.json").read_text(encoding="utf-8"))["files"].items()}

    def parts(self, text, *parts): [self.assertIn(p, text) for p in parts]

    def test_delta_in_python(self):
        s = self.skeleton({"a.py": '''from delta.tables import DeltaTable
t = DeltaTable.forPath(spark, "/acme/x")
t.alias("o").merge(new.alias("w"), "o.acmeid = w.acmeid").whenMatchedUpdate(condition="w.acmeday > o.acmeday", set={"acmeprice": "w.acmeprice * 4711"}).whenNotMatchedInsertAll().execute()
t.delete("acmeday < 'acmeold'")
t.update("acmeid = 4712", {"acmeprice": "acmeprice + 1"})
DeltaTable.forName(spark, "acmet").optimize().where("acmeday = 'acme'").executeZOrderBy("acmeid")
df.write.format("delta").option("replaceWhere", "acmeday >= 'acmestart'").save(p)
'''})["a.py"]
        self.parts(s, "DeltaTable.forPath(spark, ", "sql`n", ".whenMatchedUpdate(condition=sql`n", ".whenNotMatchedInsertAll().execute()", "delete(sql`n", " + 1`", ".optimize().where(sql`n", '.executeZOrderBy("n', '.option("replaceWhere", sql`n')
        self.assertNotRegex(s, r"(?i)acme|471\d|\bm\d")

    def test_a_path_is_no_condition(self):
        s = self.skeleton({"a.py": 'df = spark.table("t")\ndf.merge(o, "acmekey").delete("acme/x")\n'})["a.py"]; self.assertNotIn("sql`", s); self.assertNotIn("acme", s)

    def test_delta_in_scala(self):
        s = self.skeleton({"A.scala": '''import io.delta.tables._
import org.apache.spark.sql.functions._
object AcmeA {
  val acmet = DeltaTable.forName(spark, "acmes.acmet")
  acmet.as("o").merge(acmenew.as("w"), "o.acmeid = w.acmeid").whenMatched("w.acmeday > 4711").updateAll().whenNotMatched().insertExpr(Map("acmea" -> "w.acmea + 1")).execute()
  acmet.toDF.show()
  if (acmet == null || acmex >= 1) acmet.vacuum(4712)
  val acmey = spark.read.schema(StructType.fromDDL("acmea INT, acmeb STRING")).load(p).as[AcmeRow].groupByKey(_.acmea).mapGroups { (k, i) => i.head.getAs[String]("acmeb") }
}
'''})["A.scala"]
        self.parts(s, "import io.delta.tables.star", "DeltaTable . forName ( spark , ", ", sql`n", ". whenMatched ( sql`n", ". updateAll ( )", ". execute ( )", ". toDF . show ( )", " == null || ", " >= 1", ". vacuum ( INT )", "fromDDL ( sql`n", " INT , n", ". mapGroups", '. getAs [ String ] ( "n', '" -> sql`n')
        self.assertNotRegex(s, r"(?i)acme|471\d|\bm\d+ [(]")

    def test_what_the_owner_wrote_is_not_the_api(self):
        """A function or class of the owner is hidden, also when Spark has one with this name"""
        s = self.skeleton({"A.scala": '''import org.apache.spark.sql.functions._
import com.acme.Metadata
case class Trigger(a: Int)
object Jobs {
  def position(d: DataFrame): DataFrame = d.filter(rank(d) > 1)
  def rank(d: DataFrame) = d.count()
  val x = position(spark.table("t")).as[Trigger].withColumn("c", upper(col("d")))
  val y = withMetadata(spark, Metadata(1)) + this.location(spark)
}
''', "B.java": '''class Reports {
  Dataset<Row> product(SparkSession s) { return s.table("t"); }
  Dataset<Row> x = product(spark).select(upper(col("a")));
}
''', "a.py": '''from pyspark.sql import DataFrame
class Jobs:
    def location(self, df: DataFrame): return df.count()
    def run(self, df: DataFrame): return self.location(df.select("a")).show()
'''}); every = "\n".join(s.values())
        self.assertNotRegex(every, r"(?i)\b(position|rank|trigger|metadata|withMetadata|product|location)\b"); self.parts(every, "upper ( col ( ", ".count()", ". table ( ", ".show()")

    def test_words_of_the_skeleton_itself(self):
        """file, language, item and others are written by us. As a name of the owner they are hidden"""
        s = self.skeleton({"A.scala": 'object A {\n  val file = spark.table("t")\n  val language = file.count()\n  val kept = file.join(statements, "k")\n  val other = file.select(slice(col("a"), 1, 1))\n}\n'})["A.scala"]; self.parts(s, "slice ( col ("); self.assertNotRegex(s.split("\n", 1)[1], r"\b(file|language|kept|statements|other)\b")

    def test_machine_learning(self):
        s = self.skeleton({"a.py": '''from pyspark.ml import Pipeline
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.regression import GBTRegressor
a = VectorAssembler(inputCols=["acmex", "acmey"], outputCol="acmef")
m = Pipeline(stages=[a, GBTRegressor(featuresCol="acmef", labelCol="acmel", maxIter=4711)]).fit(df)
m.transform(df).show()
''', "M.scala": '''import org.apache.spark.ml.feature.StringIndexer
object M { val i = new StringIndexer().setInputCol("acmea").setHandleInvalid("skip").fit(spark.table("acmet")) }
''', "N.scala": 'object N { val p = new Pipeline(spark.table("acmet")) }\n'})
        self.parts(s["a.py"], "import Pipeline", "VectorAssembler(inputCols=[", "GBTRegressor(featuresCol=", "maxIter=INT)", ".fit("); self.parts(s["M.scala"], "ml.feature.StringIndexer", "new StringIndexer ( ) . setInputCol ( ", ". fit ( spark")
        self.assertNotIn("Pipeline", s["N.scala"]); self.assertNotRegex("".join(s.values()), "acme|471")

    def test_settings_of_delta(self):
        s = self.skeleton({"a.py": '''s = SparkSession.builder.config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension").config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog").config("spark.sql.catalog.acmecat", "com.acme.AcmeCatalog").getOrCreate()
spark.conf.set("spark.databricks.delta.schema.autoMerge.enabled", "true")
spark.conf.set("spark.databricks.delta.acmeprice.enabled", "true")
spark.conf.set("spark.acmeapp.schema.enabled", "true")
spark.sql("ALTER TABLE acmet SET TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true', 'delta.acmeprop' = 'acmev')")
'''})["a.py"]
        self.parts(s, '"spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension"', '"spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog"', '"spark.sql.catalog.OTHER", "n', '"spark.databricks.delta.schema.autoMerge.enabled"', '"spark.databricks.delta.OTHER.OTHER"', '"spark.OTHER.OTHER.OTHER"', '"delta.enableChangeDataFeed" = "true"')
        self.assertNotIn("acme", s)

    def test_commands_of_delta(self):
        s = self.skeleton({"a.sql": "VACUUM '/acme/x' RETAIN 4711 HOURS DRY RUN;\nDESC HISTORY acmet;\nRESTORE TABLE acmet TO VERSION AS OF 4712;\nCREATE TABLE acmea SHALLOW CLONE acmeb;\nREORG TABLE acmet APPLY (PURGE);\nSELECT history, retain, restore, clone FROM generate;\n",
            "a.py": 'spark.sql("CONVERT TO DELTA parquet.`/acme/x` NO STATISTICS PARTITIONED BY (acmep INT)")\nspark.sql("GENERATE symlink_format_manifest FOR TABLE acmet")\n'}); q = s["a.sql"].splitlines()[1:]
        self.assertRegex(q[0], r"sql`VACUUM s\d+\[.*\] RETAIN INT HOURS DRY RUN`"); self.assertRegex(q[1], r"`DESC HISTORY n\d+`"); self.assertRegex(q[2], r"`RESTORE TABLE n\d+ TO VERSION AS OF INT`"); self.assertRegex(q[3], r"`CREATE TABLE n\d+ SHALLOW CLONE n\d+`"); self.assertRegex(q[4], r"`REORG TABLE n\d+ APPLY \( PURGE \)`")
        self.assertRegex(q[5], r"`SELECT n\d+ , n\d+ , n\d+ , n\d+ FROM n\d+`"); self.assertRegex(s["a.py"], r"sql`CONVERT TO DELTA parquet \. `n\d+` NO STATISTICS PARTITIONED BY \( n\d+ INT \)`"); self.assertRegex(s["a.py"], r"sql`GENERATE n\d+ FOR TABLE n\d+`"); self.assertNotRegex("".join(s.values()), "acme|471")

    def test_names_inside_of_a_setting(self):
        """The name of a catalog and of a variable of the system belong to the owner, also when it is a word of Spark"""
        s = self.skeleton({"a.py": 'spark.conf.set("spark.sql.catalog.product.type", "hadoop")\nspark.conf.set("spark.sql.catalog.local", "x")\nspark.conf.set("spark.executorEnv.user", "x")\nspark.conf.set("spark.yarn.appMasterEnv.product", "x")\n'})["a.py"]
        self.parts(s, '"spark.sql.catalog.OTHER.type"', '"spark.sql.catalog.OTHER"'); self.assertNotRegex(s, r"\b(product|local|user)\b")

    def test_classes_with_ordinary_names(self):
        """Table or Rating in Scala may be classes of the owner in another file"""
        s = self.skeleton({"A.scala": 'object A { val x = spark.table("t").as[Table].map(r => Statistics(r)) }\n', "B.scala": 'import org.apache.spark.sql.catalog.Table\nobject B { val x: Dataset[Table] = spark.catalog.listTables() }\n'}); self.assertNotRegex(s["A.scala"], "Table|Statistics"); self.assertIn("Dataset [ Table ]", s["B.scala"])

    def test_a_table_that_is_a_path(self):
        s = self.skeleton({"a.sql": "SELECT acmea FROM delta.`/acme/x` JOIN parquet.`acmey` JOIN delta.acmet;\nSELECT delta.`acmea` FROM delta;\n"})["a.sql"]
        self.assertRegex(s, r"FROM delta \. `n\d+` JOIN parquet \. `n\d+` JOIN n\d+ \. n\d+"); self.assertEqual(s.count("delta"), 1)

    def test_data_without_a_type(self):
        s = self.skeleton({"a.py": '''from pyspark.sql import functions as F
def acmeone(data): return data.select("acmea").filter("acmeb > 4711")
def acmetwo(a, b):
    c = a.join(b, on="acmek", how="left")
    return c.distinct()
def acmepath(p): return os.path.join(p, "acmef")
''', "b.py": '"""no spark here"""\ndef f(q): return q.select("acmea").where("acmeb")\n'})
        self.parts(s["a.py"], '.select("n', ".filter(sql`n", '.join(v', 'how="left")', ".distinct()"); self.assertNotRegex(s["a.py"], "acme|471|path"); self.assertEqual(s["a.py"].count("return"), 2)

    def test_a_name_counts_only_where_it_was_given(self):
        """In Scala and Java the same name in another function is another thing"""
        s = self.skeleton({"A.scala": '''import org.apache.spark.sql._
class Jobs(base: DataFrame) {
  def one(data: DataFrame, name: String): DataFrame = {
    val found = data.filter("acmea > 1")
    println(name)
    found.show()
    val n = found.count()
    acmelog(n)
    found
  }
  def two(data: Map[String, String]): Unit = {
    val found = data.get("acmeb")
    acmesend(found)
    base.show()
  }
  def three(path: String)
      : DataFrame = {
    val far = one(spark.read.load(path), path)
    far.collect().foreach { r =>
      println(r)
    }
    far
  }
  def four(data: String): Int = data.length
}
''', "B.java": '''import org.apache.spark.sql.*;
class Reports {
  private Dataset<Row> base;
  Dataset<Row> load(String path)
  {
    Dataset<Row> data = spark.read().load(path);
    return data;
  }
  void send(String data) {
    acmesend(data);
    Dataset<Row> all = load(data);
    all.show();
    base.show();
  }
}
'''}); lines = lambda n: [int(l.split()[0][1:]) for l in s[n].splitlines()[1:]]
        self.assertEqual(lines("A.scala"), [1, 2, 3, 4, 6, 7, 9, 14, 16, 18, 19, 22]); self.assertEqual(lines("B.java"), [1, 3, 4, 6, 7, 11, 12, 13])

    def test_a_class_that_was_imported_from_spark(self):
        """It is Spark's own at any place, also if no DataFrame is near. The same name from somewhere else is not"""
        body = '''object A {
  val shape = StructType(Seq(StructField("acmea", LongType)))
  def two(x: StructType): Int = 1
  val few = Seq(1).toDF("acmeb")
  def three(r: Row, n: Int) = {
    r.getAs[String]("acmec")
    acmelog(n)
  }
}
'''
        s = self.skeleton({"A.scala": "import org.apache.spark.sql.Row\nimport org.apache.spark.sql.types._\n" + body, "B.scala": "import org.apache.spark.util.Utils\nimport acme.{Row, StructType, StructField, LongType}\n" + body.replace(".toDF", ".toAcme").replace("getAs", "acmeget")}); lines = lambda n: [int(l.split()[0][1:]) for l in s[n].splitlines()[1:]]
        self.assertEqual(lines("A.scala"), [1, 2, 4, 5, 6, 7, 8]); self.assertEqual(lines("B.scala"), [1]); self.assertNotIn("acme", "".join(s.values()))

    def test_machine_learning_in_scala(self):
        """fit and transform belong to Spark. What only sets a value of a class does not"""
        s = self.skeleton({"A.scala": '''import org.apache.spark.ml.param._
class A {
  val acmea = new Param[String](this, "acmea", "text")
  def acmeset(v: String): this.type = set(acmea, v)
  def three(x: Acme) {
    val m = x.fit(few)
    m.transform(few).show()
  }
}
'''})["A.scala"]
        self.assertEqual([int(l.split()[0][1:]) for l in s.splitlines()[1:]], [1, 6, 7]); self.assertNotIn("acme", s)

    def test_an_argument_of_the_owner(self):
        """copy(rows = 1) sets a field of the owner. And sparkContext is Spark's, wherever it comes from"""
        s = self.skeleton({"A.scala": 'import org.apache.spark.sql.types._\nobject A {\n  val a = acmea.copy(rows = 1, data = spark.table("acmeb"))\n  val b = sparkContext.getLocalProperty("acmec")\n  val c = Seq(StructField("acmed", LongType, nullable = true), Metadata(description = spark))\n}\n'})["A.scala"]
        self.assertNotRegex(s, r"acme|\b(rows|data|description)\b"); self.assertIn("nullable = true", s); self.assertRegex(s, r"L4 val v\d+ = sparkContext \. getLocalProperty \(")

    def test_a_method_of_another_class(self):
        """Also if Spark has the same word, and the class stands in another file"""
        s = self.skeleton({"A.scala": 'import org.apache.spark.sql.functions._\nobject A {\n  val a = Acme.decode(spark, 1).input(2)\n  val b = Window.partitionBy("acmea")\n  a.show()\n}\n'})["A.scala"]
        self.parts(s, "Window . partitionBy (", ". show ("); self.assertNotRegex(s, "decode|acme")

    def test_classes_of_spark_in_scala(self):
        s = self.skeleton({"A.scala": 'import org.apache.spark.ml.param.{IntParam, ParamMap}\nimport org.apache.spark.ml.util.{DefaultParamsReadable, DefaultParamsWritable}\nimport org.apache.spark.sql.catalyst.InternalRow\nimport org.apache.spark.unsafe.types.UTF8String\nimport org.apache.spark.sql.sources.DataSourceRegister\n', "B.scala": 'import acme.{InternalRow, IntParam}\nobject A { spark.range(1).map(x => InternalRow(new IntParam(x))).show() }\n'})
        self.assertNotIn("OTHER", s["A.scala"]); self.assertIn("DefaultParamsReadable", s["A.scala"]); self.assertNotRegex(s["B.scala"], "InternalRow|IntParam")

    def test_names_of_arguments_in_scala(self):
        s = self.skeleton({"A.scala": 'import io.delta.tables._\nobject A {\n  val t = DeltaTable.forName(spark, "x")\n  t.update(condition = expr("acmea = 1"), set = Map("acmeb" -> lit(1)))\n  t.toDF.sample(fraction = 0.5, acmeseed = 4711)\n  acmerun(t, condition = 1, name = 2)\n}\n'})["A.scala"]
        self.parts(s, ". update ( condition = expr (", ", set = Map (", "sample ( fraction = FLOAT , v"); self.assertEqual(s.count("condition"), 1); self.assertNotRegex(s, r"acme|\bname\b")

    def test_a_table_that_is_filled_in_later(self):
        s = self.skeleton({"a.py": 'spark.sql("SELECT acmea FROM {} JOIN {acmet} ON a = b".format(x, acmet=y))\nspark.sql("SELECT acmea FROM %s.acmet WHERE b = %(acmev)s" % x)\nspark.sql("SELECT * FROM delta.`{}`".format(p))\n'})["a.py"]
        self.parts(s, "FROM TEMPLATE JOIN TEMPLATE ON", "FROM TEMPLATE . n", "= TEMPLATE`", "FROM delta . `TEMPLATE`"); self.assertNotIn("acme", s)

    def test_a_filter_without_a_type(self):
        s = self.skeleton({"a.py": 'import pyspark\ndef f(data): return data.filter("acmeb > 5").count()\ndef g(data): return data.limit(5).collect()\ndef h(x): return x.filter(acmek=1)\n'})["a.py"]; self.parts(s, ".filter(sql`n", ".limit(INT).collect()"); self.assertEqual(s.count("return"), 2)

    def test_queries_in_settings(self):
        s = self.skeleton({"job.yml": "tasks:\n  - name: acmejob\n    description: Select the acme rows from the table\n    sql: |\n      SELECT acmea\n      FROM acmet\n\n      WHERE acmeb = 'acmev'\n    next: \"INSERT INTO acmet SELECT * FROM acmes\"\n  - DELETE FROM acmet WHERE acmea > 4711\n",
            "job.json": '{\n "description": "Create table acmex",\n "q": "SELECT acmea\\nFROM acmet WHERE acmeb = \\"acmev\\""\n}\n', "other.json": '{"a": "select one"}', "errors.json": '{"q": "ALTER TABLE SET acmea is only for tables with acmeb.", "r": "DROP TABLE <acmename> IF acmed"}', "broken.json": '{"q": "SELECT acmea FROM acmet", '})
        self.assertEqual(set(s), {"job.yml", "job.json", "broken.json"}); self.assertRegex(s["job.yml"], r"^language SQL\nL5 sql`SELECT n\d+ FROM n\d+ WHERE n\d+ = \"n\d+\"`\nL9 sql`INSERT INTO n\d+ SELECT \* FROM n\d+`\nL10 sql`DELETE FROM n\d+ WHERE n\d+ > INT`\n$")
        self.assertRegex(s["job.json"], r"^language SQL\nL3 sql`SELECT n\d+ FROM n\d+ WHERE [^\n]*`\n$"); self.assertNotRegex("".join(s.values()), "acme|4711")

    def test_a_notebook_of_zeppelin(self):
        s = self.skeleton({"n.zpln": json.dumps({"paragraphs": [{"text": "%spark.pyspark\ndf = spark.table('acmet')"}, {"text": "%sql\nSELECT acmea FROM acmet"}, {"text": "%md\nacme spark"}, {"text": "%spark\nval d = spark.table(\"acmet\").count()"}, {"text": "val e = spark.range(4711)"}, {"config": {}}]})})["n.zpln"]
        self.parts(s, "language PY", "language SQL", "language scala", 'spark . table ( "n', "spark . range ( INT )"); self.assertNotRegex(s, "acme|4711")

    def test_a_column_of_something_imported(self):
        """_.id is a column, also when _ was imported"""
        s = self.skeleton({"a.py": "from ibis import _\nfrom pyspark.sql import functions as F, types as T\ndf = spark.table('t').filter(_.id > 1).select(_.values, F.col('a').cast(T.StringType))\nx = [(1,)]\ny = spark.createDataFrame([(1,)])\n"})["a.py"]; self.assertNotRegex(s, r"\bid\b|values"); self.parts(s, "types.StringType", "createDataFrame([(1,)])")

    def test_errors_of_spark(self):
        s = self.skeleton({"a.py": "from pyspark.errors import ParseException, PySparkValueError\n"})["a.py"]; self.parts(s, "import ParseException, PySparkValueError")

    def test_a_name_in_python_counts_only_where_it_was_given(self):
        """The same name in another function is another thing, except what is handed over"""
        s = self.skeleton({"a.py": '''from pyspark.sql import functions as F
import acmelib
def one():
    data = spark.table("acmea")
    return data
def two(data):
    data.append(1)
    return acmelib.go(data)
def three(rows, other):
    other.append(1)
    rows.show()
three(one(), [1])
top = one()
def four():
    top.show()
    acmex = [top for top in (1, 2)]
    return [acmelog(x) for x in acmex]
def five():
    global acmeg
    acmeg = spark.range(3)
def six():
    acmeg.show()
'''})["a.py"]
        self.assertEqual([int(l.split()[0][1:]) for l in s.splitlines()[1:]], [1, 3, 4, 5, 9, 11, 12, 13, 14, 15, 18, 20, 21, 22]); self.assertNotIn("acme", s)

    def test_machine_learning_in_python(self):
        """fit and transform belong to Spark ML in a file that imports Spark, and self.some_df is a DataFrame"""
        s = self.skeleton({"a.py": 'import pyspark\nclass A:\n    def go(self, x):\n        m = x.fit(self.acmerows())\n        m.transform(self.acmerows()).collect()\n        assert self.acme_df.schema\n        y.fit(1, 2)\n        y.acme = 1\n', "b.py": '# spark\nimport acme\nx.fit(acme.rows())\n'})
        self.assertEqual(set(s), {"a.py"}); self.assertEqual([int(l.split()[0][1:]) for l in s["a.py"].splitlines()[1:]], [1, 2, 3, 4, 5, 6]); self.assertNotIn("acme", s["a.py"])

    def test_a_method_that_returns_a_table(self):
        s = self.skeleton({"a.py": 'class A:\n    def acmemake(self):\n        return spark.table("acmet")\n    def go(self):\n        t = self.acmemake()\n        t.count()\n        acmelog(self.acmeother())\n'})["a.py"]
        self.assertEqual([int(l.split()[0][1:]) for l in s.splitlines()[1:]], [1, 2, 3, 4, 5, 6]); self.assertNotIn("acme", s)

    def test_a_table_that_is_built_in_one_expression(self):
        s = self.skeleton({"a.py": 'd = {acmek: spark.table(acmev) for acmek, acmev in acmes.items()}\n'})["a.py"]; self.parts(s, "spark.table("); self.assertNotIn("acme", s)

    def test_a_session_of_an_object(self):
        """self.spark is the session, and df is a DataFrame, wherever they come from"""
        s = self.skeleton({"a.py": 'import pyspark\nclass A:\n    def go(self, day):\n        self.spark.read.load("acmep").count()\n        x = self.spark.table("acmet")\n        x.show()\n        df = acmeget(day)\n        df.count()\n    def two(self, acme_df): return acme_df.count()\n',
            "b.py": 'import pandas as pd  # spark\ndf = pd.read_csv("acmep")\ndf = acmeget(1)\nprint(df.count())\n'})
        self.parts(s["a.py"], ".spark.read.load(", ".spark.table(", "L6     v", "L8     v", "L9   def u", ".count()"); self.assertNotIn("acme", "".join(s.values())); self.assertNotIn("count", s.get("b.py", ""))

    def test_a_method_of_the_owner_in_python(self):
        """A method of a module or a class of the owner is hidden, also if Spark has the same word"""
        s = self.skeleton({"a.py": '''from pyspark.sql import functions as F
import acmelib.tools as tools
from acmelib import base, Acme
class Mine(Acme): pass
tools.filter(F.lit(1), 2)
tools.decode(F.lit(1))
base.decode(F.lit(1))
Acme.load(F.lit(1))
Mine.load(F.lit(1))
base.select(F.col("a")).show()
'''})["a.py"]; self.assertNotRegex(s, "decode|load|filter|acme|Mine"); self.assertIn(".select(", s); self.assertIn(".show()", s)

    def test_a_library_of_databricks_that_is_not_spark(self):
        s = self.skeleton({"a.py": 'from databricks.sdk import WorkspaceClient\nw = WorkspaceClient()\nacmesend(w.get(1))  # spark\n', "b.py": 'from databricks.sdk.runtime import spark\nspark.range(1).show()\n', "c.py": 'from databricks.connect import DatabricksSession\nacmes = DatabricksSession.builder.getOrCreate()\nacmes.table("acmet").show()\n'})
        self.assertEqual(set(s), {"b.py", "c.py"}); self.assertEqual(len(s["c.py"].splitlines()), 4)

    def test_what_only_looks_like_spark_in_java(self):
        """persist belongs to other libraries too, and private[spark] is not a session"""
        s = self.skeleton({"A.java": 'package acme.spark;\nclass A {\n  void a(Session session, Object o) {\n    session.persist(o);\n    acmelog(session);\n    session.close();\n  }\n}\n',
            "B.scala": 'package org.apache.spark.sql.acme\nobject B {\n  private[spark] val acmea = 4711\n  protected[spark] def acmeb(x: Int): Int = x + acmea\n  private[spark] val c = spark.range(1)\n  def d(x: Acme) { x.withColumn("acmec", lit(1)) }\n}\n'})
        self.assertEqual(set(s), {"B.scala"}); self.assertEqual([int(l.split()[0][1:]) for l in s["B.scala"].splitlines()[1:]], [5, 6, 6]); self.assertNotRegex(s["B.scala"], "acme|4711")

    def test_a_message_of_an_error(self):
        """It speaks of a query and is none"""
        s = self.skeleton({"A.scala": 'object A {\n  val a = spark.range(1)\n  throw new IllegalArgumentException("ALTER TABLE SET acmea is not supported for acmeb")\n  acmefail(new AcmeError(s"DROP TABLE IF EXISTS acmec needs $x"), spark)\n  spark.sql("DROP TABLE acmed")\n}\n'})["A.scala"]
        self.assertEqual(s.count("sql`"), 1); self.assertNotRegex(s, "acme|ALTER|EXISTS")

    def test_queries_in_properties(self):
        s = self.skeleton({"a.properties": "# SELECT acmea FROM acmeb\nacmek(a,b).q=SELECT acmea FROM acmet WHERE acmeb = 4711\nx=1\n", "b.toml": '[acme]\nq = """\nSELECT acmea\nFROM acmet"""\ntitle = "Select acme from the list"\n', "c.conf": 'jobs { q = "DELETE FROM acmet" }\nq : "INSERT INTO acmet SELECT * FROM acmes"\n', "d.yml": "rights:\n  - CREATE TABLE\n  - CREATE SCHEMA\n"})
        self.assertEqual(set(s), {"a.properties", "b.toml", "c.conf"}); self.assertRegex(s["a.properties"], r"^language SQL\nL2 sql`SELECT n\d+ FROM n\d+ WHERE n\d+ = INT`\n$"); self.assertRegex(s["b.toml"], r"^language SQL\nL3 sql`SELECT n\d+ FROM n\d+`\n$"); self.assertRegex(s["c.conf"], r"^language SQL\nL2 sql`INSERT INTO n\d+ SELECT \* FROM n\d+`\n$")

    def test_a_query_in_pieces_in_java(self):
        """The pieces are one query, and an escaped line end is a line end"""
        s = self.skeleton({"A.java": 'class A {\n  void a() {\n    spark.sql("SELECT acmea,\\n" + "acmeb\\tFROM acmet " +\n      "WHERE acmec = \\"acmed\\" " + acmex);\n    spark.table("acmee" + "acmef" + 1);\n  }\n}\n', "B.scala": 'object B {\n  spark.sql("SELECT 1 " + s"FROM acme_$x " + """WHERE acmeb > 2""")\n}\n'})
        self.assertRegex(s["A.java"], r"sql \( sql`SELECT n\d+ , n\d+ FROM n\d+ WHERE n\d+ = \"n\d+\"` \+ v\d+ \)"); self.assertRegex(s["B.scala"], r"sql \( sql`SELECT 1 FROM [^`]* WHERE n\d+ > INT` \)"); self.assertNotIn("acme", "".join(s.values()))

    def test_a_query_with_a_margin(self):
        s = self.skeleton({"B.scala": 'object B {\n  spark.sql("""SELECT acmea,\n    |  1 | 2\n    |FROM acmet""".stripMargin)\n}\n'})["B.scala"]
        self.assertRegex(s, r"sql`SELECT n\d+ , 1 \| INT FROM n\d+`"); self.assertNotIn("acme", s)

    def test_the_body_of_a_function(self):
        """What stands between $$ and $$ is a program of the owner: not even its shape is shown"""
        s = self.skeleton({"a.sql": "CREATE FUNCTION acmef(x INT) RETURNS INT LANGUAGE PYTHON AS $$\n  if x > 4711:\n    return acmeg(x) * (x - 1)\n$$;\nCREATE FUNCTION acmeh() RETURNS INT AS $acme$ return 1; $acme$;\nSELECT acmea FROM acmet;\n"})["a.sql"]
        self.assertNotRegex(s, r"acme|if|return|[*>-]|\$"); self.assertIn("RETURNS INT", s); self.assertRegex(s, r"SELECT n\d+ FROM n\d+")

    def test_a_folder_as_a_target(self):
        s = self.skeleton({"a.sql": "INSERT OVERWRITE DIRECTORY '/acme/x' USING parquet SELECT acmea FROM acmet;\nINSERT OVERWRITE LOCAL DIRECTORY '/acme/x' SELECT 1 FROM directory;\nMERGE INTO acmet USING json ON a = b WHEN MATCHED THEN DELETE;\nOPTIMIZE '/acme/y' ZORDER BY (acmec);\nSELECT * FROM a JOIN b USING (csv);\n"})["a.sql"]
        self.parts(s, "INSERT OVERWRITE DIRECTORY ", " USING PARQUET SELECT", "sql`OPTIMIZE s", "INSERT OVERWRITE LOCAL DIRECTORY "); self.assertNotRegex(s, "acme|JSON|json|csv|CSV"); self.assertEqual(s.count("DIRECTORY"), 2)

    def test_the_catalog_of_spark(self):
        s = self.skeleton({"A.scala": 'import org.apache.spark.sql.connector.catalog.{StagingTableCatalog, SupportsNamespaces, TableCatalog, TableChange, DelegatingCatalogExtension}\nimport org.apache.spark.sql.catalyst.TableIdentifier\nimport org.apache.spark.sql.catalyst.analysis.{NoSuchTableException, UnresolvedRelation}\nimport org.apache.spark.sql.catalyst.parser.ParserInterface\nimport org.apache.spark.sql.internal.SQLConf\n', "B.scala": 'import acme.{TableCatalog, SQLConf}\nobject B { spark.range(1).map(x => SQLConf(new TableCatalog(x))) }\n'})
        self.assertNotIn("OTHER", s["A.scala"]); self.assertNotRegex(s["B.scala"], "TableCatalog|SQLConf")

    def test_a_large_notebook(self):
        """Only the code counts, and not its results"""
        s = self.skeleton({"a.ipynb": json.dumps({"cells": [{"cell_type": "code", "source": "df = spark.table('acmet')", "outputs": [{"data": {"image/png": "A" * 3_500_000}}]}]})}); self.assertIn('spark.table("n', s["a.ipynb"])


class Prompt(unittest.TestCase):
    def test_prompt_has_this_program(self):
        prompt = (ROOT / "PROMPT.md").read_bytes().decode("utf-8"); program = PROGRAM.read_bytes(); hint = "run python3 make_prompt.py"
        self.assertEqual(prompt.split("\nBEGIN PROGRAM\n")[-1].split("END PROGRAM\n")[0].encode("utf-8"), program, hint); self.assertIn(f"\n`{hashlib.sha256(program).hexdigest()}`\n", prompt, hint)


if __name__ == "__main__": unittest.main()
