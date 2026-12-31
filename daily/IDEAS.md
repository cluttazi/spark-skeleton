# Ideas for the next runs

The most useful first. A run takes the first ones that it can finish, removes what is done, and adds what it has seen. Each idea says how it was noticed.

1. **In Python a method of an imported module is shown if Spark has the same word**: `helpers.decode(x)` shows `m1.decode(`. In Scala and Java it is hidden now. Take care with `from jobs import df` and with modules that only pass on the functions of Spark. Seen in the tests.
2. **In Python a variable still counts for the whole file**, as it did in Scala and Java: the same name in another function brings its statements in too. Seen in the tests of microsoft/SynapseML.
3. **In Scala and Java, classes of the same package are not known**, because nobody imports them: a class of the owner that is called like a class of Spark is shown if all of `sql.types` was imported. Seen in delta-io/delta.
4. **A block between the brackets of a call is one long statement**: `run({ val a = ...; val b = ... })` becomes one line. One line for each statement would be easier to read. Seen in microsoft/SynapseML.
5. **Queries in settings files are found only if the whole text is a query.** Lists of several queries in one text, `.conf`, `.properties` and `.toml` are not read.
6. **R, Kotlin and C# are only counted.**
7. **Speed**: the 3,500 files of a large project should take less than 30 seconds. Most of the time is spent in `jvm()`.
