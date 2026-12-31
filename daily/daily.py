#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The daily run: one popular public project that uses Spark, its skeleton, and what it teaches us about our program.

    python3 daily/daily.py next                       the most popular project that was not done yet
    python3 daily/daily.py run OWNER/REPO             clones it, makes the skeleton with every Python here, and shows what to improve
    python3 daily/daily.py check [--update]           the projects done before must still give the same skeletons (--update: after FORMAT was raised)
    python3 daily/daily.py publish OWNER/REPO "TEXT"  the branch skeleton/ID and a line in daily/LOG.md; TEXT says what was improved
    python3 daily/daily.py skip OWNER/REPO "WHY"      never propose it again

Nothing here may cost money: no GitHub Actions, no workflow file, no paid service. The tests run only on the machine of the daily run.
Projects are only read, and none of their code is run. Everything about them stays in ~/spark-skeleton-daily, except the skeleton, the name, the commit and the license.
"""
import ast, collections, concurrent.futures, datetime, importlib.util, json, os, re, shutil, subprocess, sys, time, warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROGRAM, DONE, LOG, WORK = ROOT / "spark_skeleton.py", ROOT / "daily/projects.json", ROOT / "daily/LOG.md", Path.home() / "spark-skeleton-daily"
TOPICS = ("pyspark", "apache-spark", "spark-streaming", "spark-sql", "delta-lake", "sparksql", "structured-streaming")
LANGUAGES = {"Python", "Scala", "Java", "Jupyter Notebook"}
LICENSES = {"Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense", "CC0-1.0"}  # what they allow is enough to show a skeleton
LARGEST = 400_000  # KB
AGAIN = 6  # so many earlier projects are checked in each run
SUSPECTS = set("select join agg orderBy filter where distinct union drop limit sort collect count show write read format load save option mode partitionBy table sql".split())


def program():
    spec = importlib.util.spec_from_file_location("spark_skeleton", PROGRAM); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def done(): return json.loads(DONE.read_text(encoding="utf-8")) if DONE.exists() else []


def save(projects): DONE.write_bytes((json.dumps(projects, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))


def choose(found, projects):
    """The projects that may be used, the most popular first"""
    old = {p["project"].lower() for p in projects}
    return sorted({f["full_name"]: f for f in found if f["full_name"].lower() not in old and not f["fork"] and f["size"] <= LARGEST and (f.get("license") or {}).get("spdx_id") in LICENSES and f.get("language") in LANGUAGES
        and f["full_name"].lower() != "apache/spark" and not f["full_name"].lower().startswith("cluttazi/")}.values(), key=lambda f: (-f["stargazers_count"], f["full_name"]))


def next_():
    found = []
    for topic in TOPICS:
        for attempt in range(3):
            r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", f"q=topic:{topic} stars:>50", "-f", "sort=stars", "-f", "per_page=100"], capture_output=True, encoding="utf-8")
            if r.returncode == 0: found += json.loads(r.stdout)["items"]; break
            time.sleep(20)
        else: print(f"NOT ASKED: {topic}: {r.stderr.strip()[:200]}")
    good = choose(found, done())
    if not good: raise SystemExit("STOP: no project is left. Add topics to TOPICS")
    print("NEXT", good[0]["full_name"]); [print(f"   {f['stargazers_count']:>6} stars, {f['license']['spdx_id']}, {f['size'] // 1000} MB: {f['full_name']}") for f in good[:6]]


def clone(project, commit=None):
    """The last commit of a project, or the one that was used before"""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/(?!\.\.?$)[\w.-]+", project): raise SystemExit("STOP: this is not OWNER/REPO")
    at = WORK / project.replace("/", "__") / "repo"

    def git(*a):
        r = subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "-c", "core.symlinks=false", *a], capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"})
        if r.returncode: raise SystemExit(f"STOP: {project} cannot be read: {r.stderr.strip()[-300:]}")
        return r.stdout.strip()
    if not (at / ".git").exists(): at.mkdir(parents=True, exist_ok=True); git("init", "-q", str(at)); git("-C", str(at), "remote", "add", "origin", f"https://github.com/{project}")
    if commit and subprocess.run(["git", "-C", str(at), "cat-file", "-e", commit + "^{commit}"], capture_output=True).returncode == 0: git("-C", str(at), "update-ref", "--no-deref", "HEAD", commit); return at, commit
    git("-C", str(at), "fetch", "-q", "--depth", "1", "origin", commit or "HEAD"); git("-C", str(at), "update-ref", "--no-deref", "HEAD", "FETCH_HEAD"); return at, git("-C", str(at), "rev-parse", "HEAD")


def make(repo, where, python=sys.executable):
    """Runs our program once. {id, seconds, said, out, private}, without an ID if it stopped"""
    out, private = where / "skeleton", where / "private"; [shutil.rmtree(d, ignore_errors=True) for d in (out, private)]; t = time.time()
    try: r = subprocess.run([python, str(PROGRAM), str(repo), str(out), str(private)], capture_output=True, encoding="utf-8", errors="replace", timeout=1500)
    except subprocess.TimeoutExpired: return {"id": None, "seconds": 1500, "said": "STOP: it took longer than 25 minutes", "out": out, "private": private}
    m = re.search(r"^SKELETON (\w+):", r.stdout, re.M); return {"id": m[1] if m and r.returncode == 0 else None, "seconds": round(time.time() - t), "said": r.stdout + r.stderr, "out": out, "private": private}


def pythons(): return [p for p in (shutil.which(f"python3.{n}") for n in range(9, 30)) if p] or [sys.executable]


def run(project):
    at, commit = clone(project); here = at.parent; ps = pythons()
    with concurrent.futures.ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2) - 1))) as pool: results = dict(zip(ps, pool.map(lambda p: make(at, here / Path(p).name, p), ps)))
    print(f"PROJECT {project}, commit {commit}"); [print(f"   {Path(p).name}: {r['id'] or 'NO SKELETON'}, {r['seconds']} s" + ("" if r["id"] else ": " + r["said"].strip().splitlines()[-1][:300])) for p, r in results.items()]
    ids = {r["id"] for r in results.values() if r["id"]}; print("SAME WITH EVERY PYTHON" if len(ids) == 1 else "NO SKELETON" if not ids else f"DIFFERENT: correct this first: {sorted(ids)}")
    good = [r for r in results.values() if r["id"]]
    if not good: return
    kept = json.loads((good[-1]["out"] / "manifest.json").read_text())["counts"].get("statements kept", 0); lessons(at, good[-1])
    if kept < 100: print(f"\nONLY {kept} STATEMENTS USE SPARK HERE: learn what you can, skip it, and take the next project")


def lessons(at, r):
    """What the skeleton of a project says about our program"""
    sk = program(); said = [l for l in r["said"].splitlines() if not l.startswith("   ")]; print("\n".join(said)); known = json.loads((r["private"] / "map.json").read_text(encoding="utf-8")); skeleton = {n: (r["out"] / f"{f}.skel").read_text(encoding="utf-8") for f, n in known["files"].items()}; every = "\n".join(skeleton.values())
    show = lambda title, c, n=40: print(f"\n{title}\n   " + (", ".join(f"{k} {v}" for k, v in c.most_common(n)) or "none"))
    show("READABLE TEXTS: is one of them a name or a value of the project? Then it must be hidden", collections.Counter(m for m in re.findall(r'"([^"\n]*)"', every) if re.search("[A-Za-z]{2}", m) and not re.fullmatch(r"((n\d+(~\d+)?|\*|)\.?)+", m)), 80)
    show("READABLE WORDS IN QUERIES that can be names too", collections.Counter(w for q in re.findall(r"sql`(.*)`", every) for w in re.findall(r"\b[A-Z][A-Z_]+\b", re.sub('"[^"]*"', "", q)) if w not in sk.HARD), 60)
    show("READABLE ATTRIBUTES that are not called", collections.Counter(w for w in re.findall(r"\.([A-Za-z_]\w*)(?![\w(])", re.sub('"[^"]*"', "", every)) if not re.fullmatch(r"[a-z]\d+", w)), 40)
    uses = collections.Counter(re.findall(r"\bm\d+(?:~\d+)?\b", every)); show("UNKNOWN METHODS: does one of them belong to Spark, Delta or pandas? Then it is missing in WORDS", collections.Counter({known["placeholders"][m]["is"]: n for m, n in uses.items() if "is" in known["placeholders"].get(m, {})}), 80)
    ends, queries, missed, examples = collections.Counter(), collections.Counter(), collections.Counter(), []
    for name, source in sk.committed(at)[0]:
        end = Path(name).suffix or "none"
        if end in (".scala", ".java"): source = sk.CODE.sub(lambda m: "" if m.lastgroup == "comment" else m.group(), source)  # a query in a comment is not missing
        if name not in skeleton:
            if re.search(r"\bspark\b", source, re.I): ends[end] += 1
            if len(source) < 300_000 and any(sk.QUERY.match(source, m.start()) for m in list(sk.MAYBE.finditer(source))[:50]): queries[end] += 1
        if end != ".py" or not re.search(r"spark", source, re.I): continue
        kept = {int(n) for n in re.findall(r"^L(\d+) ", skeleton.get(name, ""), re.M)}
        try:
            with warnings.catch_warnings(): warnings.simplefilter("ignore"); tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError): continue
        for n in ast.walk(tree):
            if isinstance(n, (ast.Expr, ast.Assign, ast.Return, ast.AugAssign, ast.AnnAssign)) and n.lineno not in kept:
                calls = {x.func.attr for x in ast.walk(n) if isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute)} & SUSPECTS
                if calls: missed.update(calls); examples.append(f"{name}:{n.lineno}")
    show("FILES THAT SPEAK OF SPARK and are not in the skeleton, by their ending", ends, 20); show("FILES WITH QUERIES that are not in the skeleton, by their ending", queries, 20)
    show("STATEMENTS THAT WERE LEFT OUT and have a method that Spark has too: look at some, do they use Spark?", missed, 20); print("   " + ", ".join(examples[:: max(1, len(examples) // 15)][:15])); print(f"\nThe skeleton: {r['out']}\nPrivate:      {r['private']}")


def check(update=False):
    projects = done(); sk = program(); usable = [p for p in projects if p.get("id")]; day = datetime.date.today().toordinal()
    chosen = usable if update else usable[-AGAIN // 2:] + [usable[(day * AGAIN + i) % len(usable)] for i in range(AGAIN // 2)] if usable else []; chosen = list({p["project"]: p for p in chosen}.values()); wrong = 0

    def one(p): at, _ = clone(p["project"], p["commit"]); return make(at, at.parent / "check")
    with concurrent.futures.ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2) - 1))) as pool: results = list(pool.map(one, chosen))
    for p, r in zip(chosen, results):
        same = r["id"] == p["id"]; ok = same or p["format"] != sk.FORMAT and r["id"]; wrong += not ok; print(f"{'SAME' if same else 'NEW, FORMAT was raised' if ok else 'CHANGED'}: {p['project']} {p['id']}" + ("" if same else f" -> {r['id'] or r['said'].strip().splitlines()[-1][:200]}"))
        if update and ok: p.update(id=r["id"], format=sk.FORMAT)
    if update: save(projects)
    if wrong: raise SystemExit(f"STOP: {wrong} projects give another skeleton than before. If that is what you want, raise FORMAT and run check --update. Else correct it")
    print(f"CHECKED {len(chosen)} of {len(usable)} projects")


def source(at, project, commit, license):
    """What the license of the project asks for: {name: bytes} of its own license and notice files, and a text that says where the skeleton comes from and that it was changed"""
    git = lambda *a: subprocess.run(["git", "-C", str(at), *a], check=True, capture_output=True).stdout
    files = {n: git("show", f"HEAD:{n}") for n in git("ls-tree", "-z", "--name-only", "HEAD").decode("utf-8", "replace").split("\0") if re.fullmatch(r"(licen[sc]e|notice|copying|copyright)([.-][\w.-]+)?", n, re.I) and git("cat-file", "-t", f"HEAD:{n}").strip() == b"blob"}
    if not files: raise SystemExit("STOP: there is no license file in the project, so its skeleton cannot be published")
    return {**files, "SOURCE.md": f"# Where this skeleton comes from\n\nIt was made from https://github.com/{project} at commit {commit}, which has the license {license}. The files next to this one are from there.\n\nIt was changed: names, texts, numbers and comments were replaced by placeholders, and code that does not touch Spark was left out. The license of that project applies to this skeleton. Its authors have nothing to do with this work.\n".encode("utf-8")}


def publish(project, text):
    at, commit = clone(project); r = make(at, at.parent / "publish"); sk = program()
    if not r["id"]: raise SystemExit("STOP: no skeleton: " + r["said"].strip()[-300:])
    info = json.loads(subprocess.run(["gh", "api", f"search/repositories?q=repo:{project}"], capture_output=True, encoding="utf-8", check=True).stdout)["items"][0]; license = (info.get("license") or {}).get("spdx_id")
    if license not in LICENSES or info["private"]: raise SystemExit("STOP: its license does not allow this")
    git = lambda *a, at=ROOT: subprocess.run(["git", "-C", str(at), *a], check=True, capture_output=True, encoding="utf-8").stdout.strip(); branch, tree = f"skeleton/{r['id']}", WORK / "branch"
    if git("ls-remote", "--heads", "origin", branch): print(f"{branch} is there already")
    else:
        git("worktree", "prune"); shutil.rmtree(tree, ignore_errors=True); git("worktree", "prune"); git("fetch", "-q", "origin", "main"); git("worktree", "add", "-q", "--detach", str(tree), "origin/main"); to = tree / "skeletons" / r["id"]
        try:
            shutil.copytree(r["out"], to); (to / "license").mkdir(); [(to / "license" / n).write_bytes(b) for n, b in source(at, project, commit, license).items()]; git("add", "skeletons", at=tree); names = git("diff", "--cached", "--name-only", at=tree).splitlines()
            if not names or not all(re.fullmatch(rf"skeletons/{r['id']}/(README\.md|manifest\.json|f\d+\.skel|license/[\w.-]+)", n) for n in names): raise SystemExit("STOP: there are other files in the skeleton")
            git("commit", "-q", "-m", f"Skeleton {r['id']}", at=tree); git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", at=tree)
        finally: git("worktree", "remove", "--force", str(tree))
    n = json.loads((r["out"] / "manifest.json").read_text())["counts"]; today = str(datetime.date.today()); kept, every = n.get("statements kept", 0), n.get("statements", 0); clean = re.sub(r"[|\n]", " ", text).strip()
    save([p for p in done() if p["project"].lower() != project.lower()] + [{"project": project, "license": license, "stars": info["stargazers_count"], "commit": commit, "date": today, "format": sk.FORMAT, "id": r["id"], "files": len(list(r["out"].glob("*.skel"))), "statements": every, "kept": kept, "seconds": r["seconds"]}])
    with LOG.open("ab") as f: f.write(f"| {today} | [{project}](https://github.com/{project}/tree/{commit}) | {license} | {kept} of {every} | [{r['id']}](https://github.com/cluttazi/spark-skeleton/tree/{branch}/skeletons/{r['id']}) | {clean} |\n".encode("utf-8"))
    print(f"PUBLISHED {branch}. Now commit daily/ on main and push it")


def skip(project, why): save([p for p in done() if p["project"].lower() != project.lower()] + [{"project": project, "id": None, "date": str(datetime.date.today()), "why": why}]); print("SKIPPED", project)


def main():
    a = sys.argv[1:]; what = a[0] if a else ""
    if what == "next" and len(a) == 1: next_()
    elif what == "run" and len(a) == 2: run(a[1])
    elif what == "check" and a[1:] in ([], ["--update"]): check(bool(a[1:]))
    elif what == "publish" and len(a) == 3: publish(a[1], a[2])
    elif what == "skip" and len(a) == 3: skip(a[1], a[2])
    else: raise SystemExit(__doc__)


if __name__ == "__main__": main()
