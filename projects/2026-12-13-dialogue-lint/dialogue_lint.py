"""Check a branching dialogue graph without running the game."""
import argparse
import json
import sys
from pathlib import Path


def reachable(start, edges):
    seen = set()
    pending = list(start)
    while pending:
        node = pending.pop()
        if node not in seen:
            seen.add(node)
            pending.extend(edges[node])
    return seen


def lint(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")
    nodes = data.get("nodes")
    start = data.get("start")
    if not isinstance(nodes, dict) or not nodes or "" in nodes:
        raise ValueError("'nodes' must contain at least one non-empty scene ID.")
    if not isinstance(start, str) or start not in nodes:
        raise ValueError("'start' must name an existing scene.")
    edges = {node: set() for node in nodes}
    reverse = {node: set() for node in nodes}
    endings = set()
    issues = []
    for node, targets in nodes.items():
        if not isinstance(targets, list) or any(
            not isinstance(target, str) or not target for target in targets
        ):
            raise ValueError(f"Scene {node!r} needs a list of non-empty scene IDs.")
        if not targets:
            endings.add(node)
        for target in sorted(set(targets)):
            if target not in nodes:
                issues.append(f"Missing scene: {node!r} points to {target!r}")
            else:
                edges[node].add(target)
                reverse[target].add(node)
    from_start = reachable([start], edges)
    to_ending = reachable(endings, reverse)
    issues.extend(f"Unreachable scene: {node!r}" for node in nodes.keys() - from_start)
    issues.extend(f"No path to an ending: {node!r}" for node in from_start - to_ending)
    return sorted(issues)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")
        result[key] = value
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)
        issues = lint(data)
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    if issues:
        print("\n".join(issues))
        return 1
    print(f"OK: {len(data['nodes'])} scenes. All are reachable and can reach an ending.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
