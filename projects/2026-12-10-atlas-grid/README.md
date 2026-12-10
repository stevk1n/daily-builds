# Atlas Grid

Turn a regular sprite sheet into a JSON list of named frame rectangles. Handy when a game needs sprite coordinates but you don't want to count pixels by hand.

## Run

With Python 3.9+ installed, open a terminal in this folder. No packages needed.

```sh
python atlas_grid.py 48 32 16 16 --prefix walk
```

This returns six 16×16 frames in reading order, from `walk_000` at `(0, 0)` to `walk_005` at `(32, 16)`. The arguments are sheet width, sheet height, tile width and tile height, all in pixels. Use `py` instead of `python` on Windows if that's how you normally launch Python.

Add `--margin 2` for a two-pixel outer border, `--gap 1` for one pixel between tiles, or `--origin bottom-left` to flip the coordinate origin without changing frame order. In PowerShell 7 or Bash, append `> frames.json` to save the output. In Windows PowerShell 5.1, use `| Out-File -Encoding utf8 frames.json` instead.

This tool uses the dimensions you provide; it does not open or crop images. Partial tiles are skipped. The output includes leftover pixels so you can spot a grid that doesn't quite fit, and is a generic JSON manifest, not a direct engine import format.

## Test

```sh
python -m unittest -v
```

The tests cover frame order, spacing, leftover pixels, both coordinate origins, invalid dimensions and the command-line output.
