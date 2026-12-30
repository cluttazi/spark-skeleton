# spark-skeleton

Skeleton of your project for bug analysis: only the calls to Apache Spark in a repository, without its names, texts, numbers or comments.

    python3 spark_skeleton.py REPO OUT PRIVATE [--spark-version X.Y.Z]

- `REPO`: a local clone of the repository to read. It is not changed, and none of its code is run.
- `OUT`: a new folder for the skeleton, which may be made public after you have looked at it.
- `PRIVATE`: a new folder for `map.json` (what each placeholder stands for) and `secrets.txt` (where keys were found). Never publish it.

It needs Python 3.9 or newer and git, has no dependencies and uses no network.

`PROMPT.md` holds the same program inside a prompt for Claude Code, which also shows you the skeleton and publishes it after your yes.
