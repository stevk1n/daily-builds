"""Query Quest: three offline SQL exercises against a tiny game database."""
import argparse
from collections import Counter
import sqlite3
from time import monotonic

SCHEMA = """CREATE TABLE builds(id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE runs(id INTEGER PRIMARY KEY, build_id INTEGER, player TEXT,
                  seconds INTEGER, cleared INTEGER);
INSERT INTO builds VALUES (1, 'Cave Sprint'), (2, 'Orbit Dash'), (3, 'Sky Vault');
INSERT INTO runs VALUES
  (1, 1, 'Ari', 42, 1), (2, 1, 'Bo', 39, 0),
  (3, 2, 'Cai', 35, 1), (4, 2, 'Ari', 48, 1), (5, 2, 'Bo', 54, 0);
"""
TASKS = {
    1: ("Return player and seconds for cleared runs under 45 seconds. Fastest first.",
        (("Cai", 35), ("Ari", 42)), True),
    2: ("Return build title and player for every cleared run. Any order.",
        (("Cave Sprint", "Ari"), ("Orbit Dash", "Cai"), ("Orbit Dash", "Ari")), False),
    3: ("Return each build title and its total run count, including unplayed builds. Any order.",
        (("Cave Sprint", 2), ("Orbit Dash", 3), ("Sky Vault", 0)), False),
}
FUNCTIONS = {"abs", "avg", "coalesce", "count", "ifnull", "length", "like",
             "lower", "max", "min", "round", "sum", "total", "upper"}


def query(sql):
    if len(sql) > 10_000:
        raise ValueError("Query is longer than 10,000 characters.")
    db = sqlite3.connect(":memory:")
    try:
        db.executescript(SCHEMA)
        db.execute("PRAGMA query_only = ON")

        def authorise(action, table, column, database, _origin):
            if action == sqlite3.SQLITE_SELECT:
                return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_READ and table in ("builds", "runs"):
                # SQLite supplies no database name for table-only reads such as COUNT(*).
                if database == "main" or (database is None and column == ""):
                    return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_FUNCTION and column in FUNCTIONS:
                return sqlite3.SQLITE_OK
            return sqlite3.SQLITE_DENY

        deadline = monotonic() + 0.25
        db.set_authorizer(authorise)
        db.set_progress_handler(lambda: int(monotonic() >= deadline), 500)
        cursor = db.execute(sql)
        if cursor.description is None:
            raise ValueError("Enter a SELECT query.")
        rows = cursor.fetchmany(101)
        if len(rows) > 100:
            raise ValueError("Query returned more than 100 rows.")
        return tuple(rows)
    finally:
        db.close()


def check(level, sql):
    _, expected, ordered = TASKS[level]
    rows = query(sql)
    if ordered:
        return rows == expected, rows
    return Counter(rows) == Counter(expected), rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", type=int, choices=TASKS, nargs="?", help="exercise to attempt")
    parser.add_argument("sql", nargs="?", help="quoted query; omit to type interactively")
    args = parser.parse_args(argv)
    if args.level is None:
        print("Tables: builds(id, title), runs(id, build_id, player, seconds, cleared)")
        print("cleared: 1 = yes, 0 = no")
        for number, (prompt, _, _) in TASKS.items():
            print(f"{number}. {prompt}")
        return 0
    try:
        sql = args.sql
        if sql is None:
            print(TASKS[args.level][0])
            sql = input("SQL> ")
        correct, rows = check(args.level, sql)
    except (sqlite3.Error, ValueError, EOFError) as exc:
        print(f"Could not check query: {str(exc) or 'no input'}")
        return 2
    for row in rows:
        print(" | ".join("NULL" if value is None else str(value) for value in row))
    print("Correct!" if correct else "Not quite. Check the requested columns and rows.")
    return 0 if correct else 1


if __name__ == "__main__":
    raise SystemExit(main())
