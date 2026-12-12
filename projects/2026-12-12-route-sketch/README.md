# Route Sketch

Sketch a tile map in a text editor and check the cheapest walking route before building the level. A longer detour can win if terrain along the shortcut is costly.

## Run

Requires Python 3.10+ and no extra packages. Open a terminal in this folder:

```sh
python route_sketch.py example.txt
python -m unittest -v
```

On Windows, try `py` if `python` isn't recognised. The example marks the five-step detour with `*` instead of crossing the two expensive tiles.

## Draw a map

Use one `S` (start) and one `G` (goal). Every row must be the same width. `#` is a wall, `.` costs one to enter, and digits `1` to `9` cost that amount. The goal costs one to enter and the starting tile is free. Only orthogonal moves are allowed. When total cost ties, the finder takes the route with fewer steps.

Exit codes: 0 for a route, 1 if the goal is unreachable, 2 for an invalid or unreadable map. The tool doesn't edit your input file.
