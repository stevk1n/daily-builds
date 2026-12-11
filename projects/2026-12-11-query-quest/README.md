# Query Quest

A tiny offline SQLite practice game set in a fictional game studio. Write real queries and get feedback based on the rows returned, not whether your SQL matches a particular answer.

## Run it

Open a terminal in this folder. Use Python 3.10+; no extra packages, account, or server needed.

```sh
python query_quest.py
python query_quest.py 1
python -m unittest -v
```

On Windows, if `python` isn't recognised, try `py` in its place. The first command lists the tables and exercises. The second opens exercise 1 and prompts for a one-line query. Start with `SELECT * FROM runs;` to explore the data, then add filters and sorting to solve the exercise. Try exercises 2 and 3 for joins and counts.

You can also pass your query on the command line:

```sh
python query_quest.py 1 "SELECT player, seconds FROM runs WHERE cleared = 1 AND seconds < 45 ORDER BY seconds"
```

Exit codes: 0 for a correct answer (or the exercise list), 1 for an incorrect answer, 2 for an invalid or unsupported query. Each attempt starts with the same tiny in-memory database. The CLI supports read-only queries using the practice tables and common SQLite functions.
