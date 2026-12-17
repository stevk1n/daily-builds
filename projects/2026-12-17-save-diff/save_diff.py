"""Compare two JSON snapshots without modifying either."""
import argparse
import json
import math
import sys
from pathlib import Path


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key: {key!r}")
        result[key] = value
    return result


def finite(token):
    raise ValueError(f"invalid JSON number: {token}")


def json_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"number outside floating-point range: {token}")
    return value


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      object_pairs_hook=pairs, parse_constant=finite, parse_float=json_float)


def pointer(path, key):
    return path + "/" + str(key).replace("~", "~0").replace("/", "~1")


def changes(before, after, path=""):
    if type(before) is type(after) is dict:
        for key in sorted(before.keys() | after.keys()):
            child = pointer(path, key)
            if key not in before:
                yield {"type": "added", "path": child, "after": after[key]}
            elif key not in after:
                yield {"type": "removed", "path": child, "before": before[key]}
            else:
                yield from changes(before[key], after[key], child)
    elif type(before) is type(after) is list:
        for index, (left, right) in enumerate(zip(before, after)):
            yield from changes(left, right, pointer(path, index))
        for index in range(len(after), len(before)):
            yield {"type": "removed", "path": pointer(path, index), "before": before[index]}
        for index in range(len(before), len(after)):
            yield {"type": "added", "path": pointer(path, index), "after": after[index]}
    elif type(before) is not type(after) or before != after:
        yield {"type": "changed", "path": path, "before": before, "after": after}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    args = parser.parse_args(argv)
    try:
        diff = list(changes(load(args.before), load(args.after)))
        output = json.dumps(diff, indent=2, allow_nan=False)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"save diff: {exc}", file=sys.stderr)
        return 2
    print(output)
    return int(bool(diff))


if __name__ == "__main__":
    sys.exit(main())
