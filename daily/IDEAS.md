# Ideas for the next runs

The most useful first. A run takes the first ones that it can finish, removes what is done, and adds what it has seen. Each idea says how it was noticed.

1. **A DataFrame without a type is not recognized.** `def f(data): return data.select("a").filter("b > 5")` is left out completely, because nothing says that `data` belongs to Spark. Checked on 2026-12-30.
2. **Many methods of the Scala and Java API are missing in `WORDS`**, which was made from the Python API: `getAs`, `joinWith`, `mapGroups`, `forPath` and more are shown as `m1`. awslabs/deequ calls `getAs` 340 times.
3. **Queries in YAML, JSON and other settings files are not read**, such as those of Databricks jobs.
4. **Files larger than 3 MB are left out**, which hits notebooks with their results. Only the code cells matter there.
5. **R, Kotlin and C# are only counted.**
6. **Speed**: a project with 3,500 files takes about 80 seconds.
