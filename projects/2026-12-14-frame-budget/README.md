# Frame Budget

See where recorded game frames exceeded a target frame time, instead of relying on average FPS alone. This offline Python tool reads your CSV and prints median and 95th-percentile frame time, the percentage over budget, and the frame ranges with slowdowns. It does not capture frames itself.

Requires Python 3.9+ and no extra packages. Run from this folder:

```sh
python frame_budget.py example.csv --fps 60
python -m unittest -v
```

Use `py` instead of `python` on Windows if needed. Supply a CSV with a `frame_ms` column containing positive frame durations in milliseconds, in capture order. Extra columns are ignored. The example flags frames 2–3 and 6 at 60 FPS. Use `--fps 120` for an 8.33 ms target.

The percentile uses nearest rank. Budget comparisons use the unrounded value; a frame exactly on budget is not counted as slow. An invalid CSV or target exits with status 2.
