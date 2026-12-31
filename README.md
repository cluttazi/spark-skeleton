# spark-skeleton

Makes a skeleton of your project for bug analysis: only the calls to Apache Spark and the queries, without your names, texts, numbers or comments.

## You already have Python and git?

macOS and Linux:

```
git clone --depth 1 https://github.com/cluttazi/spark-skeleton
python3 spark-skeleton/spark_skeleton.py PATH/TO/YOUR/PROJECT
```

Windows:

```
git clone --depth 1 https://github.com/cluttazi/spark-skeleton
py spark-skeleton\spark_skeleton.py PATH\TO\YOUR\PROJECT
```

That is all. See [what you get](#what-you-get).

## Starting from zero

Choose your system: [Windows](#windows) · [macOS](#macos) · [Linux](#linux)

### Windows

1. Open the Start menu, type `PowerShell` and press Enter. A window opens where you can type commands.
2. Install git and Python. Copy each line into the window and press Enter:

   ```
   winget install -e --id Git.Git
   winget install -e --id Python.Python.3.14
   ```

   No `winget`? Install them from [git-scm.com](https://git-scm.com/downloads) and [python.org](https://www.python.org/downloads/) instead.
3. **Close the window and open a new one**, otherwise it does not find the new programs. Check them:

   ```
   git --version
   py --version
   ```

   Each must answer with a number, and Python with 3.9 or higher. If `py` is not found, write `python` instead of `py` everywhere.
4. Download this tool:

   ```
   git clone --depth 1 https://github.com/cluttazi/spark-skeleton
   ```
5. Type the next line **with a space at the end**, drag the folder of your project into the window, and press Enter:

   ```
   py spark-skeleton\spark_skeleton.py 
   ```

### macOS

1. Press `Cmd` + `Space`, type `Terminal` and press Enter. A window opens where you can type commands.
2. Install git and Python. This one command brings both. Click **Install** in the window that appears, and wait until it is done:

   ```
   xcode-select --install
   ```

   If it says that they are already installed, go on.
3. Check them:

   ```
   git --version
   python3 --version
   ```

   Each must answer with a number, and Python with 3.9 or higher.
4. Download this tool:

   ```
   git clone --depth 1 https://github.com/cluttazi/spark-skeleton
   ```
5. Type the next line **with a space at the end**, drag the folder of your project into the window, and press Enter:

   ```
   python3 spark-skeleton/spark_skeleton.py 
   ```

### Linux

1. Open a terminal, on most systems with `Ctrl` + `Alt` + `T`.
2. Install git and Python. Choose the line for your system:

   ```
   sudo apt update && sudo apt install -y git python3     # Ubuntu, Debian, Mint
   sudo dnf install -y git python3                        # Fedora, Red Hat, Rocky
   sudo pacman -S --needed git python                     # Arch
   ```
3. Check them:

   ```
   git --version
   python3 --version
   ```

   Each must answer with a number, and Python with 3.9 or higher.
4. Download this tool:

   ```
   git clone --depth 1 https://github.com/cluttazi/spark-skeleton
   ```
5. Run it with the folder of your project:

   ```
   python3 spark-skeleton/spark_skeleton.py PATH/TO/YOUR/PROJECT
   ```

## What you get

At the end it prints where two folders are:

- `skeleton`: the result. Look at it before you share it.
- `private`: what each placeholder stands for, and where keys were found. **Never share it.**

Your project is only read, none of its code is run, and nothing is sent anywhere.

## If it stops

| It says | What to do |
|---|---|
| `SPARK VERSION: NOT CLEAR` | Run it again and add your version at the end: `--spark-version 3.5.1` |
| `STOP: git is not installed` | Do steps 2 and 3 for your system, in a new window |
| `STOP: git cannot read ...: not a git repository` | Give it the folder that you got with `git clone`, not a downloaded ZIP file |
| `STOP: Python 3.x cannot read ... files` | Your project uses newer Python than your computer. Install the newest one from [python.org](https://www.python.org/downloads/), open a new window and run it again |
| `NOTE: there are changes that are not committed` | It reads the last commit. Commit your changes first if they matter |
| `NOT READ: ...` | That file has an error in it and was left out. The rest is fine |

## Good to know

- It knows the calls of Spark, Spark ML and Delta Lake.
- It reads Python, SQL, Scala, Java and notebooks (Jupyter, Databricks, Zeppelin), and queries wherever they are: in a call, in a variable, or in a `.sql`, `.txt`, `.yml`, `.json`, `.toml`, `.conf` or `.properties` file.
- **No business logic comes out.** Names, values, numbers, texts and comments are hidden, also when a column has the name of a Spark word such as `cost`, `user` or `location`. What stays is the shape, such as `SELECT n1 FROM n2 WHERE n3 > INT`.
- The same commit always gives the same skeleton, on every computer.
- Each day it is tried on one popular public project and improved: see [the log](daily/LOG.md).
- With Claude Code you can paste [PROMPT.md](PROMPT.md) instead. It does the same, shows you the result, and publishes it only after your yes.
- After you change the program: `python3 make_prompt.py` copies it into `PROMPT.md`, and `python3 -m unittest discover tests` tests it.

## License

[Apache 2.0](LICENSE), like Apache Spark itself: you may use, change and share it, also at work.

The skeletons of other public projects, on the branches `skeleton/ID`, keep the license of their project: see [the log](daily/LOG.md).
