"""Fit a pixel-art game canvas into a window using integer scaling."""
import argparse
import json
import re


def dimensions(value):
    match = re.fullmatch(r"([0-9]{1,9})[xX]([0-9]{1,9})", value)
    if not match or int(match[1]) == 0 or int(match[2]) == 0:
        raise argparse.ArgumentTypeError("expected positive WIDTHxHEIGHT (e.g. 320x180)")
    return int(match[1]), int(match[2])


def fit(canvas, window):
    cw, ch = canvas
    ww, wh = window
    scale = min(ww // cw, wh // ch)
    if not scale:
        return None
    width, height = cw * scale, ch * scale
    left, top = (ww - width) // 2, (wh - height) // 2
    return {
        "scale": scale,
        "viewport": {"width": width, "height": height, "x": left, "y": top},
        "borders": {"left": left, "right": ww - width - left,
                    "top": top, "bottom": wh - height - top},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("canvas", type=dimensions, help="native canvas WIDTHxHEIGHT")
    parser.add_argument("window", type=dimensions, help="available WIDTHxHEIGHT")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    result = fit(args.canvas, args.window)
    if result is None:
        parser.exit(1, "Canvas does not fit at 1x. Use a larger window or smaller canvas.\n")
    if args.json:
        print(json.dumps(result))
    else:
        v, b = result["viewport"], result["borders"]
        print(f'{result["scale"]}x -> {v["width"]}x{v["height"]} at ({v["x"]}, {v["y"]})')
        print(f'Borders: left {b["left"]}, right {b["right"]}, '
              f'top {b["top"]}, bottom {b["bottom"]} px')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
