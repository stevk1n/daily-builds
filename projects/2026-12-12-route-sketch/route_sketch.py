"""Find a least-cost walking route through a text tile map."""
import argparse
import heapq
from pathlib import Path

TILES = frozenset("#.SG123456789")
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))


def parse_map(source):
    rows = source.splitlines()
    if not rows or not rows[0]:
        raise ValueError("The map is empty.")
    if any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Each map row must have the same width.")
    if len(rows) * len(rows[0]) > 100_000:
        raise ValueError("Use at most 100,000 tiles.")
    markers = {}
    for r, row in enumerate(rows):
        for c, tile in enumerate(row):
            if tile not in TILES:
                raise ValueError(f"Unknown tile {tile!r} at row {r + 1}, column {c + 1}.")
            if tile in "SG":
                if tile in markers:
                    raise ValueError("Use exactly one S and one G.")
                markers[tile] = (r, c)
    if markers.keys() != {"S", "G"}:
        raise ValueError("Use exactly one S and one G.")
    return rows, markers["S"], markers["G"]


def find_route(rows, start, goal):
    # Rank by cost first and steps second; coordinates break any remaining tie.
    queue = [(0, 0, start)]
    best = {start: (0, 0)}
    previous = {}
    while queue:
        cost, steps, position = heapq.heappop(queue)
        if best[position] != (cost, steps):
            continue
        if position == goal:
            path = [goal]
            while path[-1] != start:
                path.append(previous[path[-1]])
            return cost, tuple(reversed(path))
        r, c = position
        for dr, dc in STEPS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < len(rows) and 0 <= nc < len(rows[0])):
                continue
            tile = rows[nr][nc]
            if tile == "#":
                continue
            target = (nr, nc)
            rank = (cost + (int(tile) if tile.isdigit() else 1), steps + 1)
            if target not in best or rank < best[target]:
                best[target] = rank
                previous[target] = position
                heapq.heappush(queue, (*rank, target))
    return None


def draw_route(rows, path):
    overlay = [list(row) for row in rows]
    for r, c in path[1:-1]:
        overlay[r][c] = "*"
    return "\n".join("".join(row) for row in overlay)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("map", type=Path, help="path to a text tile map")
    args = cli.parse_args(argv)
    try:
        # Bound the read even if the supplied file isn't a map.
        with args.map.open(encoding="utf-8") as handle:
            source = handle.read(120_001)
        if len(source) > 120_000:
            raise ValueError("Map file exceeds 120,000 characters.")
        rows, start, goal = parse_map(source)
    except (OSError, ValueError) as exc:
        cli.exit(2, f"Map error: {exc}\n")
    route = find_route(rows, start, goal)
    if route is None:
        print("No walking route from S to G.")
        return 1
    cost, path = route
    print(f"Cost: {cost} | Steps: {len(path) - 1}")
    print(draw_route(rows, path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
