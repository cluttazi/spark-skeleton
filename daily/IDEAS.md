# Ideas for the next runs

The most useful first. A run takes the first ones that it can finish, removes what is done, and adds what it has seen. Each idea says how it was noticed.

1. **In Scala and Java, classes of the same package are not known**, because nobody imports them: a class of the owner that is called like a class of Spark is shown if all of `sql.types` was imported. Seen in delta-io/delta.
2. **In Python an object that is only handed over is not known**: `row = make(x).first()` and `stage.transform(x, y)` are missing if nothing in the file says that they belong to Spark. Seen in the tests of microsoft/SynapseML.
3. **A session of Databricks Connect is not known**: `DatabricksSession.builder` is shown as `m1.m2`. Seen in unitycatalog/unitycatalog.
4. **A block between the brackets of a call is one long statement**: `run({ val a = ...; val b = ... })` becomes one line. One line for each statement would be easier to read. Seen in microsoft/SynapseML and unitycatalog/unitycatalog.
5. **Methods of the catalog of Spark are hidden if the owner writes them again**: `catalog.loadTable(x)` is `m1(`, although `TableCatalog` has it. Seen in unitycatalog/unitycatalog.
6. **Lists of several queries in one text of a settings file are not read.**
7. **R, Kotlin and C# are only counted.**
8. **Speed**: the 3,500 files of a large project should take less than 30 seconds. Most of the time is spent in `jvm()`.
