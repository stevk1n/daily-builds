# Save Diff

Compare two JSON saves after a test session. It shows what changed, what was added, and what disappeared, without modifying either file.

From this folder, with Python 3.9+ and no extra packages:

```sh
python save_diff.py before.json after.json
python -m unittest -v
```

The example reports an added `/bag/1` and a change to `/coins` from 45 to 37. Paths use JSON Pointer (empty means the whole document). Lists are compared by position, so inserting near the start can show many differences. This reads both files into memory and is meant for small snapshots. It uses Python floats for numbers with decimals or exponents; it is not an exact-decimal comparator. Do not share output from saves that contain secrets.

Exit codes: `0` identical, `1` differences found, `2` invalid input or read error. The example intentionally exits with `1`.
