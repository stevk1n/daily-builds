"""Inspect peak sample levels and duration in 16-bit PCM WAV files."""
import argparse
import json
import math
import struct
import wave


def inspect(path):
    with wave.open(str(path), "rb") as source:
        if source.getsampwidth() != 2 or source.getcomptype() != "NONE":
            raise ValueError("expected uncompressed 16-bit PCM WAV")
        channels = source.getnchannels()
        rate = source.getframerate()
        frames = source.getnframes()
        peak = rails = 0
        remaining = frames
        while remaining:
            batch = min(remaining, 8192)
            raw = source.readframes(batch)
            if len(raw) != batch * channels * 2:
                raise ValueError("WAV data is truncated")
            for (sample,) in struct.iter_unpack("<h", raw):
                peak = max(peak, abs(sample))
                rails += sample in (-32768, 32767)
            remaining -= batch
    return {
        "channels": channels,
        "sample_rate_hz": rate,
        "frames": frames,
        "duration_seconds": frames / rate,
        "peak_dbfs": 20 * math.log10(peak / 32768) if peak else None,
        "full_scale_samples": rails,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="path to a 16-bit PCM WAV file")
    parser.add_argument("--json", action="store_true", help="print machine-readable output")
    args = parser.parse_args()
    try:
        result = inspect(args.file)
    except (OSError, ValueError, EOFError, wave.Error) as exc:
        parser.exit(2, f"wave peek: {exc or 'invalid or incomplete WAV header'}\n")
    if args.json:
        print(json.dumps(result, allow_nan=False))
    else:
        print(f'{result["duration_seconds"]:.3f} s | {result["channels"]} channel(s) | '
              f'{result["sample_rate_hz"]} Hz | {result["frames"]} frames')
        peak = result["peak_dbfs"]
        print("Peak: silence" if peak is None else f"Peak: {peak:.2f} dBFS")
        print(f'Full-scale samples: {result["full_scale_samples"]}')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
