"""Generate JSON frame rectangles from a regular sprite sheet."""
import argparse
import json

MAX_FRAMES = 20_000
MAX_DIMENSION = 65_536


def make_atlas(width, height, cell_width, cell_height, *, margin=0, gap=0,
               origin="top-left", prefix="sprite"):
    """Build frame rectangles in top-to-bottom, left-to-right order."""
    dims = (width, height, cell_width, cell_height)
    if any(type(n) is not int or not 1 <= n <= MAX_DIMENSION for n in dims):
        raise ValueError(f"Dimensions must be integers from 1 to {MAX_DIMENSION}.")
    if any(type(n) is not int or not 0 <= n <= MAX_DIMENSION for n in (margin, gap)):
        raise ValueError(f"Margin and gap must be integers from 0 to {MAX_DIMENSION}.")
    if origin not in ("top-left", "bottom-left"):
        raise ValueError("Origin must be top-left or bottom-left.")
    usable_width, usable_height = width - 2 * margin, height - 2 * margin
    if usable_width < cell_width or usable_height < cell_height:
        raise ValueError("No complete tile fits inside the sheet margins.")
    cols = (usable_width + gap) // (cell_width + gap)
    rows = (usable_height + gap) // (cell_height + gap)
    if cols * rows > MAX_FRAMES:
        raise ValueError(f"Too many frames; the limit is {MAX_FRAMES}.")
    frames = []
    for row in range(rows):
        top = margin + row * (cell_height + gap)
        y = top if origin == "top-left" else height - top - cell_height
        for col in range(cols):
            frames.append({
                "name": f"{prefix}_{row * cols + col:03d}",
                "x": margin + col * (cell_width + gap),
                "y": y, "width": cell_width, "height": cell_height,
            })
    return {
        "sheet": {"width": width, "height": height},
        "origin": origin, "columns": cols, "rows": rows,
        "unused_right": usable_width - (cols * cell_width + (cols - 1) * gap),
        "unused_bottom": usable_height - (rows * cell_height + (rows - 1) * gap),
        "frames": frames,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("width", type=int, help="sheet width in pixels")
    parser.add_argument("height", type=int, help="sheet height in pixels")
    parser.add_argument("cell_width", type=int, help="tile width in pixels")
    parser.add_argument("cell_height", type=int, help="tile height in pixels")
    parser.add_argument("--margin", type=int, default=0, help="outer border on each edge")
    parser.add_argument("--gap", type=int, default=0, help="spacing between tiles")
    parser.add_argument("--origin", choices=("top-left", "bottom-left"), default="top-left")
    parser.add_argument("--prefix", default="sprite")
    try:
        print(json.dumps(make_atlas(**vars(parser.parse_args())), indent=2))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
