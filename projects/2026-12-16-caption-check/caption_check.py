"""Check an SRT file for timing problems and hard-to-read captions."""
import argparse
from pathlib import Path
import re
import sys

STAMP = r"([0-9]{2,}):([0-5][0-9]):([0-5][0-9]),([0-9]{3})"
TIMING = re.compile(STAMP + r"[ \t]+-->[ \t]+" + STAMP)
TAGS = re.compile(r"</?(?:b|i|u)>", re.I)


def ms(parts):
    h, m, s, fraction = map(int, parts)
    return ((h * 60 + m) * 60 + s) * 1000 + fraction


def check(text, max_width=42, max_cps=20):
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n \t")
    if not text:
        raise ValueError("subtitle file has no captions")
    issues = []
    latest_start = latest_end = 0
    latest_cue = 0
    previous_start = 0
    blocks = re.split(r"\n[ \t]*\n(?:[ \t]*\n)*", text)
    for number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or not re.fullmatch(r"[0-9]+", lines[0].strip()):
            raise ValueError(f"block {number}: expected cue number, time range and text")
        timestamp = TIMING.fullmatch(lines[1].strip())
        if not timestamp:
            raise ValueError(f"block {number}: invalid SRT time range")
        start, end = ms(timestamp.groups()[:4]), ms(timestamp.groups()[4:])
        if end <= start:
            issues.append((number, "end must be after start"))
            continue
        if start < previous_start:
            issues.append((number, "starts before the previous cue"))
        # Track the greatest earlier end so nested cues cannot hide an overlap.
        overlap = min(end, latest_end) - max(start, latest_start)
        if overlap > 0:
            issues.append((number, f"overlaps cue {latest_cue} by {overlap} ms"))
        if end > latest_end:
            latest_start, latest_end, latest_cue = start, end, number
        previous_start = start
        rendered = [TAGS.sub("", line).strip() for line in lines[2:]]
        if not any(rendered):
            issues.append((number, "caption has no visible text"))
        if max(map(len, rendered)) > max_width:
            issues.append((number, f"line exceeds {max_width} characters"))
        length = len(" ".join(line for line in rendered if line))
        speed = 1000 * length / (end - start)
        if speed > max_cps:
            issues.append((number, f"fast reading: {speed:.1f} chars/s (limit {max_cps})"))
    return issues


def positive(number):
    value = int(number)
    if value <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--max-width", type=positive, default=42)
    parser.add_argument("--max-cps", type=positive, default=20)
    args = parser.parse_args(argv)
    try:
        findings = check(args.file.read_text(encoding="utf-8-sig"), args.max_width, args.max_cps)
    except (OSError, ValueError) as exc:
        print(f"{args.file}: {exc}", file=sys.stderr)
        return 2
    for block, finding in findings:
        print(f"Block {block}: {finding}")
    if not findings:
        print("OK: no caption issues found.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
