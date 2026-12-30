# spark-skeleton

Skeleton of your project for bug analysis: only the calls to Apache Spark, without your names, texts, numbers or comments.

## Run it

You need Python 3.9 or newer and git. There is nothing to install.

```
git clone https://github.com/cluttazi/spark-skeleton
python3 spark-skeleton/spark_skeleton.py PATH/TO/YOUR/PROJECT
```

At the end it prints two folders:

- `skeleton`: the result. Look at it before you share it.
- `private`: what each placeholder stands for, and where keys were found. **Never share it.**

If it says `SPARK VERSION: NOT CLEAR`, add your version: `--spark-version 3.5.1`

## Good to know

- Your project is only read, none of its code is run, and nothing is sent anywhere.
- It reads the last commit, so commit your changes first.
- The same commit always gives the same skeleton, on every computer. If your Python is too old for that, it stops and says which one you need.
- It reads Python, SQL, Scala, Java and notebooks.
- With Claude Code you can paste `PROMPT.md` instead. It does the same, shows you the result, and publishes it only after your yes.

## Change it

```
python3 make_prompt.py                 # copies the program into PROMPT.md
python3 -m unittest discover tests
```
