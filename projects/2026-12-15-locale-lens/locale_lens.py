"""Compare two flat JSON game string tables."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import string
import sys


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def read_table(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        if not isinstance(data, dict) or any(not isinstance(v, str) for v in data.values()):
            raise ValueError("expected a flat JSON object with string values")
        return data
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def fields(value):
    found = Counter()
    for _, field, spec, conversion in string.Formatter().parse(value):
        if field is not None:
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", field) or spec or conversion:
                raise ValueError("use named fields like {player} and escape literal braces")
            found[field] += 1
    return found


def compare(source, target):
    issues = []
    for key in sorted(source.keys() | target.keys()):
        in_source, in_target = key in source, key in target
        if not in_source:
            issues.append((key, "extra translation"))
        elif not in_target:
            issues.append((key, "missing translation"))
        elif source[key].strip() and not target[key].strip():
            issues.append((key, "blank translation"))

        parsed = {}
        for side, table in (("source", source), ("target", target)):
            if key in table:
                try:
                    parsed[side] = fields(table[key])
                except ValueError as exc:
                    issues.append((key, f"invalid {side} placeholders: {exc}"))
        if len(parsed) == 2 and parsed["source"] != parsed["target"]:
            expected = dict(sorted(parsed["source"].items()))
            actual = dict(sorted(parsed["target"].items()))
            issues.append((key, f"placeholder mismatch: expected {expected}, got {actual}"))
    return issues


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args(argv)
    try:
        source, target = read_table(args.source), read_table(args.target)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    issues = compare(source, target)
    for key, message in issues:
        print(f"{key!r}: {message}")
    if not issues:
        print(f"OK: {len(source)} strings checked.")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
