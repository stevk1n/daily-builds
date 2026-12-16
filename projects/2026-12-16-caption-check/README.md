# Caption Check

Check subtitle timing before publishing a video. Caption Check reports overlapping or out-of-order cues, reversed timings, long lines and fast reading. It never edits the subtitles.

Run from this directory with Python 3.9+ (no dependencies):

```sh
python caption_check.py example.srt
python caption_check.py your-video.srt --max-width 38 --max-cps 17
python -m unittest -v
```

Use standard UTF-8 SRT cues with `HH:MM:SS,mmm` timestamps. Line length and reading speed count Unicode code points, including spaces; basic bold, italic and underline tags are ignored. Timing overlaps are checked against the earlier cue that ends latest, not an exhaustive list of overlapping pairs. Block numbers refer to position in the file.

Exit status: 0 for clean, 1 for findings, 2 for unreadable or malformed input.
