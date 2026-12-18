# Pixel Fit

Find the largest whole-number scale that fits a pixel-art canvas into a window. Pixel Fit prints the scaled viewport, its top-left offset, and any leftover borders. It calculates dimensions only; it doesn't resize images or change your display.

From this folder, with Python 3.9+ and no extra packages:

```sh
python pixel_fit.py 320x180 1366x768
python pixel_fit.py 320x180 1920x1080 --json
python -m unittest -v
```

The first example fits at 4x: a 1280×720 viewport starting at (43, 24). Odd leftover pixels go on the right or bottom. When applying these measurements, use the actual drawable area in pixels and select nearest-neighbour filtering in your game engine.

Exit codes: 0 for a result, 1 when the canvas doesn't fit at 1x, 2 for invalid arguments.
