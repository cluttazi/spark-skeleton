# Ideas for the next runs

The most useful first. A run takes the first ones that it can finish, removes what is done, and adds what it has seen. Each idea says how it was noticed.

1. **Queries in YAML, JSON and other settings files are not read**, such as those of Databricks jobs.
2. **A DataFrame without a type is found only by `select`, `where`, `agg`, `orderBy`, `write` and a `join` with `on` or `how`**, and only in a file that imports Spark. `def f(data): return data.filter("b > 5").count()` is still left out. Checked on 2026-12-30.
3. **In Scala, names of arguments are always hidden**: `update(condition = ..., set = ...)` shows `v1 = ..., v2 = ...`. In Python they are shown. Seen in delta-io/delta.
4. **Scala and Java keep too much that is not Spark**: a variable counts for the whole file, so the same name in another function brings its statements in too. Seen in the tests of delta-io/delta.
5. **A query with `{}` or `%s` in it** shows `{ }`, or the kind of the text, where a table stands. `TEMPLATE` would be clearer.
6. **R, Kotlin and C# are only counted.**
7. **Speed**: the 3,500 files of a large project should take less than 30 seconds. The search for keys is quick now, most of the rest is `jvm()`.
8. **`daily.py run` counts queries that are only in a comment of Java or Scala** as files with queries that are not in the skeleton.
