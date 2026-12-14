"""Summarise frame times from a CSV, without capturing game telemetry."""
import argparse
import csv
import math
import statistics
import sys


def frame_times(stream):
    reader = csv.DictReader(stream)
    if not reader.fieldnames or reader.fieldnames.count("frame_ms") != 1:
        raise ValueError("CSV needs one frame_ms column")
    times = []
    for row in reader:
        try:
            value = float(row["frame_ms"])
        except (ValueError, TypeError) as error:
            raise ValueError(f"line {reader.line_num}: invalid frame time") from error
        if not math.isfinite(value) or not 0 < value <= 1e9:
            raise ValueError(f"line {reader.line_num}: expected a positive finite frame time up to 1e9 ms")
        times.append(value)
    if not times:
        raise ValueError("CSV contains no frames")
    return times


def analyse(times, budget):
    """Return median, nearest-rank p95, and inclusive 1-based over-budget ranges."""
    ordered = sorted(times)
    ranges = []
    start = None
    for i, ms in enumerate(times, 1):
        if ms > budget:
            if start is None:
                start = i
        elif start is not None:
            ranges.append((start, i - 1))
            start = None
    if start is not None:
        ranges.append((start, len(times)))
    return statistics.median(ordered), ordered[math.ceil(.95 * len(ordered)) - 1], ranges


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--fps", type=float, default=60, help="target FPS, default 60")
    args = parser.parse_args(argv)
    if not math.isfinite(args.fps) or not 0 < args.fps <= 10000:
        parser.error("--fps must be positive and at most 10000")
    budget = 1000 / args.fps
    if not math.isfinite(budget):
        parser.error("--fps is too close to zero")
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as stream:
            times = frame_times(stream)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not read frame times: {error}", file=sys.stderr)
        return 2
    median, p95, ranges = analyse(times, budget)
    count = sum(last - first + 1 for first, last in ranges)
    print(f"Budget: {budget:.2f} ms at {args.fps:g} FPS")
    print(f"Frames: {len(times)} | median: {median:.2f} ms | p95: {p95:.2f} ms")
    print(f"Over budget: {count}/{len(times)} ({100 * count / len(times):.1f}%)")
    print("Over-budget frame ranges (1-based):",
          ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in ranges) or "none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
